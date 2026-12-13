from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

pattern = re.compile(r"async function openModule\(index\)\s*\{.*?\n\}\nfunction closeModule\(\)", re.S)
replacement = r"""async function openModule(index){
 const m=window.gldModules?.[index]; if(!m) return;
 if((m.key||'').toLowerCase()==='organization') return openOrganization();
 if((m.key||'').toLowerCase()==='users') return openUsersManagement();
 if((m.key||'').toLowerCase()==='contacts') return openContactsManagement();
 $('moduleView').classList.remove('hidden');
 const configs=moduleViews[m.key]||[];
 $('moduleView').innerHTML=`<div class="card"><div class="toolbar"><h2 style="margin:0">${escapeHtml(m.label)}</h2><button type="button" onclick="closeModule()">Retour au tableau de bord</button></div><p class="status">Seule la rubrique choisie est chargée. Les modifications restent soumises aux circuits de validation GLD.</p><nav id="gldModuleTabs" class="toolbar" aria-label="Rubriques du module"></nav><div id="moduleLists" aria-live="polite"></div></div>`;
 $('moduleView').scrollIntoView({behavior:'smooth',block:'start'});
 const tabs=$('gldModuleTabs'), host=$('moduleLists'); window.currentModuleKey=m.key||'';
 if(!configs.length){host.innerHTML='<p class="status">Aucune vue de consultation configurée pour ce module.</p>';return;}
 configs.forEach(([label,path],i)=>{
   const button=document.createElement('button');
   button.type='button'; button.textContent=label; button.style.width='auto'; button.style.margin='0';
   button.setAttribute('aria-pressed',i===0?'true':'false');
   button.addEventListener('click',()=>selectModuleTab(i));
   tabs.appendChild(button);
 });
 async function selectModuleTab(i){
   const [label,path]=configs[i]; if(!path) return;
   [...tabs.children].forEach((b,n)=>{b.setAttribute('aria-pressed',n===i?'true':'false');b.style.background=n===i?'#10243A':'#667085';});
   host.replaceChildren();
   renderCreateForm(path,host);
   await loadModuleList(label,path,host,m.key);
 }
 selectModuleTab(0);
}
function closeModule()"""
source, count = pattern.subn(replacement, source, count=1)
if count != 1:
    raise SystemExit("Unable to locate the exact openModule/closeModule block; no dashboard changes applied.")

# Keep the module navigation compact and clearly indicate the selected subsection.
if "/* GLD lazy module tabs */" not in source:
    source = source.replace("</style>", """
        /* GLD lazy module tabs */
        #gldModuleTabs{justify-content:flex-start;gap:8px;overflow-x:auto;padding:4px 0}
        #gldModuleTabs button{white-space:nowrap;flex:0 0 auto}
        #gldModuleTabs button[aria-pressed="true"]{background:var(--navy);color:#fff}
        #gldModuleTabs button[aria-pressed="false"]{background:#eef2f6;color:var(--navy);border:1px solid var(--border)}
    </style>""", 1)

view.write_text(source, encoding="utf-8")
print("GLD lazy module tabs installed: only the selected subsection is requested and rendered.")
