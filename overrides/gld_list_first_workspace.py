from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD list-first workspace: dashboard source missing.")

source = view.read_text(encoding="utf-8")
marker = "GLD_LIST_FIRST_WORKSPACE_V1"
if marker in source:
    print("GLD list-first workspace already installed.")
    raise SystemExit(0)

# Match the exact lazy-tab sequence without depending on indentation or blank lines.
pattern = re.compile(
    r"host\.replaceChildren\(\);\s*"
    r"renderCreateForm\(path,host\);\s*"
    r"await loadModuleList\(label,path,host,m\.key\);"
)
match = pattern.search(source)
if not match:
    lines = source.splitlines()
    anchors = [i for i, line in enumerate(lines)
               if "async function openModule" in line
               or "async function loadModuleList" in line
               or "renderCreateForm(path" in line
               or "await loadModuleList(label,path" in line]
    context = []
    for index in anchors:
        context.extend(lines[max(0, index-4):min(len(lines), index+16)])
    unique_context = list(dict.fromkeys(context))
    raise SystemExit(
        "GLD list-first: inspect actual dashboard renderer before changing it:\\n"
        + "\\n".join(unique_context[:100])
    )

new = """   host.replaceChildren();
   window.currentModulePath=path;
   window.currentModuleLabel=label;
   const controls=document.createElement('div');
   controls.className='toolbar gld-list-first-toolbar';
   controls.setAttribute('aria-label','Actions de la rubrique');
   const createButton=document.createElement('button');
   createButton.type='button';
   createButton.textContent='Nouvelle fiche';
   createButton.setAttribute('aria-expanded','false');
   createButton.style.width='auto';
   const formHost=document.createElement('div');
   formHost.className='gld-create-panel';
   formHost.hidden=true;
   const listHost=document.createElement('div');
   listHost.className='gld-record-list';
   controls.appendChild(createButton);
   host.append(controls,formHost,listHost);
   let formInitialized=false;
   createButton.addEventListener('click',()=>{
     if(!formInitialized){
       renderCreateForm(path,formHost);
       formInitialized=true;
     }
     formHost.hidden=!formHost.hidden;
     createButton.textContent=formHost.hidden?'Nouvelle fiche':'Fermer le formulaire';
     createButton.setAttribute('aria-expanded',String(!formHost.hidden));
     if(!formHost.hidden) formHost.scrollIntoView({behavior:'smooth',block:'nearest'});
   });
   await loadModuleList(label,path,listHost,m.key);"""
source = source[:match.start()] + new + source[match.end():]

style = """
<style id="gld-list-first-workspace">
/* GLD_LIST_FIRST_WORKSPACE_V1 */
#moduleView .gld-list-first-toolbar{display:flex;justify-content:flex-end;align-items:center;gap:10px;margin:14px 0}
#moduleView .gld-list-first-toolbar button{min-height:42px;padding:9px 16px;border-radius:9px}
#moduleView .gld-create-panel{margin:12px 0 20px;padding:16px;border:1px solid #d9e2ef;border-radius:12px;background:#f8faff}
#moduleView .gld-create-panel[hidden]{display:none!important}
#moduleView .gld-record-list{min-width:0;width:100%}
@media(max-width:640px){
 #moduleView .gld-list-first-toolbar{justify-content:stretch}
 #moduleView .gld-list-first-toolbar button{width:100%!important}
 #moduleView .gld-create-panel{padding:12px}
}
</style>
"""
head_index = source.lower().find("</head>")
if head_index >= 0:
    source = source[:head_index] + style + source[head_index:]
else:
    source = style + source

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one inline dashboard script, found {len(scripts)}.")
check = Path("/tmp/gld-list-first-dashboard.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD list-first workspace installed; dashboard JavaScript syntax OK.")
