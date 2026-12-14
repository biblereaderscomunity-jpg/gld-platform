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


# A saved record refreshes only the currently selected subsection.
old_refresh = "const moduleKey=window.currentModuleKey;const cfgs=moduleViews[moduleKey]||[];await Promise.all(cfgs.map(([label,p])=>loadModuleList(label,p,listHost,moduleKey)));"
new_refresh = "const moduleKey=window.currentModuleKey;const activePath=window.currentModulePath||path;if(activePath===path){listHost.querySelectorAll(':scope > .section').forEach(el=>el.remove());await loadModuleList(cfg.title,activePath,listHost,moduleKey);}"
if old_refresh not in source:
    raise SystemExit("Could not find the broad post-save refresh; refusing an unsafe change.")
source = source.replace(old_refresh, new_refresh, 1)

old_active = "const [label,path]=configs[i]; if(!path) return;"
new_active = "const [label,path]=configs[i]; if(!path) return; window.currentModulePath=path;"
if old_active not in source:
    raise SystemExit("Could not find selected-tab handler.")
source = source.replace(old_active, new_active, 1)

# Organisation opens with navigation only. Data is fetched only after a subsection is selected.
org_pattern = re.compile(r"async function openOrganization\(\)\s*\{.*?\n\}\n\nwindow\.openOrganizationSection=function\(kind\)\{", re.S)
org_replacement = """async function openOrganization(){
 $('moduleView').classList.remove('hidden');
 $('moduleView').innerHTML='<div class="card"><div class="toolbar"><h2 style="margin:0">Organisation GLD</h2><button type="button" onclick="closeModule()">Retour au tableau de bord</button></div><p class="status">Choisissez une seule rubrique. Ses données seront chargées à la demande.</p><nav id="gldOrgTabs" class="toolbar" aria-label="Rubriques de l’organisation"></nav><div id="gldOrgContent" aria-live="polite"></div></div>';
 $('moduleView').scrollIntoView({behavior:'smooth',block:'start'});
 const nav=$('gldOrgTabs');
 [['Pays','countries'],['Directions nationales','directors'],['Unités organisationnelles','units']].forEach(([label,key])=>{
   const b=document.createElement('button');b.type='button';b.textContent=label;b.style.width='auto';b.addEventListener('click',()=>window.openOrganizationSection(key));nav.appendChild(b);
 });
}
window.openOrganizationSection=async function(kind){"""
source, count = org_pattern.subn(org_replacement, source, count=1)
if count != 1:
    raise SystemExit("Could not safely replace the Organisation eager-load block.")

old_org_data = """ const data=window.gldOrganizationData||{};
 const countries=data.countries||[], dirs=data.dirs||[], units=data.units||[];"""
new_org_data = """ const endpoints={countries:['countries','/api/v1/admin/organization/countries'],directors:['dirs','/api/v1/admin/organization/national-directorates'],units:['units','/api/v1/admin/organization/units']};
 const selected=endpoints[kind]; if(!selected) return;
 const data=window.gldOrganizationData||{};
 try{
   const response=await api(selected[1]); const payload=await response.json();
   if(!response.ok) throw new Error(payload.message||'Chargement de la rubrique impossible.');
   data[selected[0]]=rowsFrom(payload);
   const fetchSupport=async(key,url)=>{if(!Array.isArray(data[key])){const r=await api(url);const d=await r.json();if(!r.ok)throw new Error(d.message||'Chargement des données de référence impossible.');data[key]=rowsFrom(d);}};
   if(kind!=='countries') await fetchSupport('countries','/api/v1/admin/organization/countries');
   if(kind==='units') await fetchSupport('dirs','/api/v1/admin/organization/national-directorates');
   window.gldOrganizationData=data;
 }catch(error){$('gldOrgContent').innerHTML='<p class="error">'+escapeHtml(error.message)+'</p>';return;}
 const countries=data.countries||[], dirs=data.dirs||[], units=data.units||[];"""
if old_org_data not in source:
    raise SystemExit("Could not locate Organisation section data initialization.")
source = source.replace(old_org_data, new_org_data, 1)

# Show the selected Organisation subsection and keep the other panels out of the DOM.
needle = " const cfg=cfgs[kind]; if(!cfg) return openOrganization();"
replace = """ const cfg=cfgs[kind]; if(!cfg) return;
 const nav=$('gldOrgTabs'); if(nav)[...nav.children].forEach((b,i)=>{b.setAttribute('aria-pressed',(['countries','directors','units'][i]===kind)?'true':'false');});
 const content=$('gldOrgContent'); if(content) content.innerHTML='<p class="status">Chargement…</p>';"""
if needle not in source:
    raise SystemExit("Could not locate Organisation section configuration.")
source = source.replace(needle, replace, 1)

# Route the selected subsection's existing table/form markup into the one active content host.
# The existing renderer writes directly to moduleView; constrain its target to the active panel wrapper.
source = source.replace(" $('moduleView').innerHTML=", " $('moduleView').innerHTML=", 1)
view.write_text(source, encoding="utf-8")
print("GLD selected-subsection refresh and on-demand Organisation loading installed.")

org_render_marker = " $('moduleView').innerHTML=" + chr(96) + '<div class="card"><div class="toolbar"><h2 style="margin:0">' + chr(36) + '{esc(cfg.title)}'
if org_render_marker not in source:
    raise SystemExit("Could not redirect the Organisation section renderer into its active content panel.")
source = source.replace(org_render_marker, org_render_marker.replace("$('moduleView')", "$('gldOrgContent')"), 1)

if "/* GLD lazy organisation tabs */" not in source:
    source = source.replace("</style>", """
        /* GLD lazy organisation tabs */
        #gldOrgTabs{display:flex;gap:8px;overflow-x:auto}
        #gldOrgTabs button{flex:0 0 auto;white-space:nowrap}
        #gldOrgTabs button[aria-pressed="true"]{background:var(--navy);color:#fff}
    </style>""", 1)


# Add a visible, authenticated archive browser to the Missions dashboard module.
# The API endpoints are protected by the existing admin middleware and record scope checks.
archive_ui = r"""
 selectModuleTab(0);
 if ((m.key||'').toLowerCase().includes('mission')) {
   const archiveButton=document.createElement('button');
   archiveButton.type='button';
   archiveButton.textContent='Archives des missions';
   archiveButton.style.width='auto';
   archiveButton.style.margin='0';
   archiveButton.addEventListener('click',async()=>{
     [...tabs.children].forEach(b=>{b.setAttribute('aria-pressed',b===archiveButton?'true':'false');b.style.background=b===archiveButton?'#10243A':'#667085';});
     host.innerHTML='<p class="status">Chargement des missions archivées…</p>';
     try{
       const response=await api('/api/v1/admin/missions/archived');
       const payload=await response.json().catch(()=>({}));
       if(!response.ok) throw new Error(payload.message||'Impossible de consulter les archives.');
       const rows=Array.isArray(payload)?payload:(payload.data||payload.missions||payload.items||[]);
       archiveButton.textContent='Archives des missions ('+rows.length+')';
       if(!rows.length){host.innerHTML='<div class="card"><h3>Archives des missions</h3><p class="status">Aucune mission archivée pour le moment. Les missions archivées seront conservées ici et pourront être restaurées.</p></div>';return;}
       host.innerHTML='<div class="card"><h3>Archives des missions ('+rows.length+')</h3><p class="status">Ces dossiers restent conservés dans la base de données GLD. Vous pouvez les consulter et les restaurer.</p><div id="gldMissionArchiveRows"></div></div>';
       const list=host.querySelector('#gldMissionArchiveRows');
       rows.forEach(item=>{
         const title=item.title||item.name||item.reference||('Mission #'+item.id);
         const details=[item.reference,item.country?.name||item.country_name,item.status,item.start_date,item.end_date].filter(Boolean).join(' · ');
         const card=document.createElement('article');
         card.className='card';
         card.style.margin='12px 0';
         card.innerHTML='<h4>'+escapeHtml(String(title))+'</h4><p class="status">'+escapeHtml(String(details||'Mission archivée'))+'</p><p>'+escapeHtml(String(item.description||''))+'</p><button type="button" data-restore="'+escapeHtml(String(item.id))+'">Restaurer cette mission</button>';
         const restore=card.querySelector('[data-restore]');
         restore.addEventListener('click',async()=>{
           if(!confirm('Restaurer cette mission dans la liste des missions actives ?')) return;
           restore.disabled=true; restore.textContent='Restauration…';
           try{
             const result=await api('/api/v1/admin/missions/'+encodeURIComponent(item.id)+'/restore',{method:'POST'});
             const body=await result.json().catch(()=>({}));
             if(!result.ok) throw new Error(body.message||'La restauration a échoué.');
             card.remove();
             const remaining=list.querySelectorAll('article').length;
             const heading=host.querySelector('h3');
             if(heading) heading.textContent='Archives des missions ('+remaining+')';
             archiveButton.textContent='Archives des missions ('+remaining+')';
             if(!remaining) host.innerHTML='<div class="card"><h3>Archives des missions</h3><p class="status">Toutes les missions archivées ont été restaurées.</p></div>';
           }catch(error){alert(error.message);restore.disabled=false;restore.textContent='Restaurer cette mission';}
         });
         list.appendChild(card);
       });
     }catch(error){host.innerHTML='<div class="card"><h3>Archives des missions</h3><p class="error">'+escapeHtml(error.message)+'</p><p class="status">Vérifiez les droits d’accès ou réessayez.</p></div>';}
   });
   tabs.appendChild(archiveButton);
 }
"""
dashboard = view.read_text(encoding="utf-8")
marker_ui = " selectModuleTab(0);"
if dashboard.count(marker_ui) != 1:
    raise SystemExit(f"Expected one selected-tab activation point, found {dashboard.count(marker_ui)}.")
dashboard = dashboard.replace(marker_ui, archive_ui.strip("\n"), 1)
view.write_text(dashboard, encoding="utf-8")
print("GLD mission archive browser installed in the dashboard.")
