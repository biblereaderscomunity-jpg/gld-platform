from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD list-first workspace: dashboard source missing.")

source = view.read_text(encoding="utf-8")
marker = "GLD_LIST_FIRST_WORKSPACE_V2"
if marker in source:
    print("GLD list-first workspace already installed.")
    raise SystemExit(0)

# Work only inside selectModuleTab, after all earlier dashboard overlays ran.
tab_start = source.find("async function selectModuleTab(i){")
if tab_start < 0:
    raise SystemExit("GLD list-first: selectModuleTab function not found.")
render_start = source.find("host.replaceChildren();", tab_start)
load_end_token = "await loadModuleList(label,path,host,m.key);"
load_end = source.find(load_end_token, render_start)
tab_end = source.find("selectModuleTab(0);", render_start)
if render_start < 0 or load_end < 0 or (tab_end >= 0 and load_end > tab_end):
    excerpt = source[tab_start:tab_start + 5000]
    print("GLD list-first: selectModuleTab source excerpt:\\n" + excerpt)
    raise SystemExit("GLD list-first: list/form renderer block not found; source left unchanged.")

load_end += len(load_end_token)
new = """host.replaceChildren();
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
   createButton.addEventListener('click',async()=>{
     if(!formInitialized){
       try{
         renderCreateForm(path,formHost);
         formHost.hidden=false;
         createButton.textContent='Fermer le formulaire';
         createButton.setAttribute('aria-expanded','true');
         formHost.scrollIntoView({behavior:'smooth',block:'nearest'});
         formInitialized=true;
         try{await installCountrySelect(path,formHost);}
         catch(countryError){console.warn('GLD country selector unavailable; create form remains usable',countryError);}
         if(path==='/api/v1/admin/testimonies'){
           const pseudonym=formHost.querySelector('[name="use_pseudonym"]');
           if(pseudonym)pseudonym.checked=true;
         }
       }catch(formError){
         formHost.hidden=false;
         formHost.innerHTML='<div class="gld-action-feedback" data-kind="error">Le formulaire de cette rubrique n’a pas pu être initialisé. Rechargez la rubrique puis réessayez. <span class="gld-form-error-detail"></span></div>';
         const detail=formHost.querySelector('.gld-form-error-detail');
         if(detail)detail.textContent=String(formError&&formError.message||formError||'Erreur inconnue');
         createButton.textContent='Fermer le formulaire';
         createButton.setAttribute('aria-expanded','true');
         formHost.scrollIntoView({behavior:'smooth',block:'nearest'});
         console.error('GLD create form initialization failed',path,formError);
       }
       return;
     }
     formHost.hidden=!formHost.hidden;
     createButton.textContent=formHost.hidden?'Nouvelle fiche':'Fermer le formulaire';
     createButton.setAttribute('aria-expanded',String(!formHost.hidden));
     if(!formHost.hidden)formHost.scrollIntoView({behavior:'smooth',block:'nearest'});
   });
   await loadModuleList(label,path,listHost,m.key);"""
source = source[:render_start] + new + source[load_end:]

# Keep post-save refreshes inside the dedicated list container.
source = source.replace(
    "const listHost=form.closest('.card').querySelector('#moduleLists');",
    "const listHost=form.closest('.card').querySelector('.gld-record-list')||form.closest('.card').querySelector('#moduleLists');"
)

style = """
<style id="gld-list-first-workspace">
/* GLD_LIST_FIRST_WORKSPACE_V2 */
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

scripts = re.findall(r"<script[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one inline dashboard script, found {len(scripts)}.")
check = Path("/tmp/gld-list-first-dashboard.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD list-first workspace V2 installed; dashboard JavaScript syntax OK.")
