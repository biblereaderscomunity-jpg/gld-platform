from pathlib import Path
import re, subprocess, sys

root=Path(sys.argv[1])
view=root/"resources/views/dashboard.blade.php"
s=view.read_text(encoding="utf-8")
anchor="async function openModule(index){"
if s.count(anchor)!=1:
    raise SystemExit("GLD modules prerequisite missing or ambiguous.")
if "async function openInternationalReportsManagement()" in s:
    raise SystemExit("GLD reports/settings overlay already installed.")

ui=r"""
async function openInternationalReportsManagement(){
 const root=$('moduleView');root.classList.remove('hidden');
 root.innerHTML='<div class="card"><div class="toolbar"><h2>Rapports et statistiques internationaux</h2><button id="gldRepBack" type="button" style="width:auto">Retour</button></div><p class="status">Synthèse des données accessibles à votre compte. Les montants sont séparés par devise.</p><div id="gldRepMeta" class="status">Chargement…</div><div id="gldRepKpis" class="grid"></div><h3>Missions par statut</h3><div id="gldRepMissions"></div><h3>Projets par statut</h3><div id="gldRepProjects"></div><h3>Finances approuvées par devise</h3><div id="gldRepFinance"></div><button id="gldRepCsv" type="button" style="width:auto">Exporter CSV</button></div>';
 root.insertAdjacentHTML('afterbegin',`<style>
#gldRepKpis{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px;margin:18px 0}
#gldRepKpis>.card{min-width:0;border:1px solid #e3e9f2;border-top:4px solid #1e5aa8;border-radius:13px;padding:16px;background:#fff;box-shadow:0 2px 8px rgba(16,43,85,.05)}
#gldRepKpis>.card:nth-child(3n+2){border-top-color:#16845b}#gldRepKpis>.card:nth-child(3n){border-top-color:#e9b949}
#gldRepKpis .label{color:#667085;font-size:.88rem;line-height:1.35}#gldRepKpis .value{color:#102b55;font-size:1.8rem;font-weight:800;overflow-wrap:anywhere}
#gldRepMissions,#gldRepProjects,#gldRepFinance{margin:10px 0 24px;min-width:0}
#gldRepMissions .table-wrap,#gldRepProjects .table-wrap,#gldRepFinance .table-wrap{overflow-x:auto;border:1px solid #e3e9f2;border-radius:12px;background:#fff}
#gldRepMissions table,#gldRepProjects table,#gldRepFinance table{width:100%;border-collapse:collapse;min-width:320px}
#gldRepMissions th,#gldRepProjects th,#gldRepFinance th{background:#102b55;color:#fff;text-align:left;padding:11px}
#gldRepMissions td,#gldRepProjects td,#gldRepFinance td{padding:11px;border-top:1px solid #e3e9f2}
#gldRepCsv{background:#16845b;color:#fff;border:0;border-radius:9px;padding:12px 18px;font-weight:750}
#gldRepMeta{padding:12px 14px;background:#f4f6fa;border-radius:9px;overflow-wrap:anywhere}
#gldSetList .table-wrap,#gldSetAudit .table-wrap{overflow-x:auto;border:1px solid #e3e9f2;border-radius:12px;background:#fff}
#gldSetList table,#gldSetAudit table{width:100%;border-collapse:collapse;min-width:480px}
#gldSetList th,#gldSetAudit th{background:#102b55;color:#fff;text-align:left;padding:11px}
#gldSetList td,#gldSetAudit td{padding:11px;border-top:1px solid #e3e9f2;vertical-align:top}
#gldSetList tr:nth-child(even),#gldSetAudit tr:nth-child(even){background:#f8faff}
#gldSetEditor{margin:18px 0}#gldSetEditor .admin-form{border:1px solid #e3e9f2;border-left:4px solid #e9b949;border-radius:12px;padding:18px;background:#fff}
#gldSetEditor input,#gldSetEditor select,#gldSetEditor textarea{max-width:100%;width:100%;padding:11px;border:1px solid #cfd7e3;border-radius:8px}
#gldAuditPage{font-size:.9rem;color:#667085}
@media(max-width:640px){#gldRepKpis{grid-template-columns:repeat(2,minmax(0,1fr))}#gldRepKpis>.card{padding:12px}#gldRepKpis .value{font-size:1.45rem}}
</style>`);
 $('gldRepBack').onclick=closeModule;root.scrollIntoView({behavior:'smooth',block:'start'});
 const esc=escapeHtml;
 function tbl(rows,cols){if(!rows||!rows.length)return '<p class="status">Aucune donnée.</p>';return '<div class="table-wrap"><table><thead><tr>'+cols.map(c=>'<th>'+esc(c[0])+'</th>').join('')+'</tr></thead><tbody>'+rows.map(x=>'<tr>'+cols.map(c=>'<td>'+esc(x[c[1]]??'—')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';}
 try{
  const r=await api('/api/v1/admin/international-reports'),d=await r.json();if(!r.ok)throw new Error(d.message||('Erreur '+r.status));
  const o=d.organization||{},t=d.training||{},c=d.communication||{},y=d.youth||{};
  $('gldRepMeta').textContent='Rapport généré : '+(d.generated_at||'—')+'.';
  const metrics=[['Pays',o.countries],['Directions nationales',o.national_directorates],['Unités organisationnelles',o.organizational_units],['Cours',t.courses],['Apprenants',t.learners],['Certificats',t.certificates],['Demandes de contact',c.contact_requests],['Actualités publiées',c.published_news],['Galeries publiées',c.published_gallery],['Activités jeunesse',y.activities],['Activités terminées',y.completed]];
  $('gldRepKpis').innerHTML=metrics.map(x=>'<div class="card"><div class="label">'+esc(x[0])+'</div><div class="value">'+esc(x[1]??0)+'</div></div>').join('');
  $('gldRepMissions').innerHTML=tbl(d.missions_by_status||[],[['Statut','status'],['Total','total']]);
  $('gldRepProjects').innerHTML=tbl(d.projects_by_status||[],[['Statut','status'],['Total','total']]);
  $('gldRepFinance').innerHTML=tbl(d.finance_by_currency||[],[['Devise','currency'],['Opérations','transaction_count'],['Montant net','amount']]);
  $('gldRepCsv').onclick=function(){const rows=[['section','label','value','currency']];metrics.forEach(x=>rows.push(['indicateur',x[0],x[1]??0,'']));(d.missions_by_status||[]).forEach(x=>rows.push(['missions',x.status,x.total,'']));(d.projects_by_status||[]).forEach(x=>rows.push(['projets',x.status,x.total,'']));(d.finance_by_currency||[]).forEach(x=>rows.push(['finance',x.transaction_count,x.amount,x.currency]));const csv=rows.map(a=>a.map(v=>'"'+String(v??'').replace(/"/g,'""')+'"').join(';')).join('\r\n');const u=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download='gld-rapport-international.csv';a.click();URL.revokeObjectURL(u);};
 }catch(e){$('gldRepMeta').className='error';$('gldRepMeta').textContent=esc(e.message);}
}
async function openSystemSettingsManagement(){
 const root=$('moduleView');root.classList.remove('hidden');
 root.innerHTML='<div class="card"><div class="toolbar"><h2>Paramètres généraux et sécurité</h2><button id="gldSetBack" type="button" style="width:auto">Retour</button></div><p class="status">Les valeurs actuelles ne sont pas exposées par le serveur. Les modifications sont contrôlées et inscrites au journal d’audit.</p><div id="gldSetList" class="status">Chargement…</div><h3>Journal d’audit</h3><div id="gldSetAudit" class="status">Chargement…</div><div class="toolbar"><button id="gldAuditPrev" type="button" style="width:auto" disabled>Précédent</button><span id="gldAuditPage"></span><button id="gldAuditNext" type="button" style="width:auto" disabled>Suivant</button></div></div>';
 root.insertAdjacentHTML('afterbegin',`<style>
#gldRepKpis{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px;margin:18px 0}
#gldRepKpis>.card{min-width:0;border:1px solid #e3e9f2;border-top:4px solid #1e5aa8;border-radius:13px;padding:16px;background:#fff;box-shadow:0 2px 8px rgba(16,43,85,.05)}
#gldRepKpis>.card:nth-child(3n+2){border-top-color:#16845b}#gldRepKpis>.card:nth-child(3n){border-top-color:#e9b949}
#gldRepKpis .label{color:#667085;font-size:.88rem;line-height:1.35}#gldRepKpis .value{color:#102b55;font-size:1.8rem;font-weight:800;overflow-wrap:anywhere}
#gldRepMissions,#gldRepProjects,#gldRepFinance{margin:10px 0 24px;min-width:0}
#gldRepMissions .table-wrap,#gldRepProjects .table-wrap,#gldRepFinance .table-wrap{overflow-x:auto;border:1px solid #e3e9f2;border-radius:12px;background:#fff}
#gldRepMissions table,#gldRepProjects table,#gldRepFinance table{width:100%;border-collapse:collapse;min-width:320px}
#gldRepMissions th,#gldRepProjects th,#gldRepFinance th{background:#102b55;color:#fff;text-align:left;padding:11px}
#gldRepMissions td,#gldRepProjects td,#gldRepFinance td{padding:11px;border-top:1px solid #e3e9f2}
#gldRepCsv{background:#16845b;color:#fff;border:0;border-radius:9px;padding:12px 18px;font-weight:750}
#gldRepMeta{padding:12px 14px;background:#f4f6fa;border-radius:9px;overflow-wrap:anywhere}
#gldSetList .table-wrap,#gldSetAudit .table-wrap{overflow-x:auto;border:1px solid #e3e9f2;border-radius:12px;background:#fff}
#gldSetList table,#gldSetAudit table{width:100%;border-collapse:collapse;min-width:480px}
#gldSetList th,#gldSetAudit th{background:#102b55;color:#fff;text-align:left;padding:11px}
#gldSetList td,#gldSetAudit td{padding:11px;border-top:1px solid #e3e9f2;vertical-align:top}
#gldSetList tr:nth-child(even),#gldSetAudit tr:nth-child(even){background:#f8faff}
#gldSetEditor{margin:18px 0}#gldSetEditor .admin-form{border:1px solid #e3e9f2;border-left:4px solid #e9b949;border-radius:12px;padding:18px;background:#fff}
#gldSetEditor input,#gldSetEditor select,#gldSetEditor textarea{max-width:100%;width:100%;padding:11px;border:1px solid #cfd7e3;border-radius:8px}
#gldAuditPage{font-size:.9rem;color:#667085}
@media(max-width:640px){#gldRepKpis{grid-template-columns:repeat(2,minmax(0,1fr))}#gldRepKpis>.card{padding:12px}#gldRepKpis .value{font-size:1.45rem}}
</style>`);
 $('gldSetBack').onclick=closeModule;root.scrollIntoView({behavior:'smooth',block:'start'});
 const esc=escapeHtml;
 const names={'site.name':'Nom du site','site.tagline':'Slogan','site.default_locale':'Langue par défaut','site.available_locales':'Langues disponibles (JSON)','site.public_contact_email':'E-mail public','site.maintenance_mode':'Mode maintenance','security.session_timeout_minutes':'Expiration de session (minutes)','security.require_mfa_for_admins':'MFA obligatoire pour administrateurs','notifications.email_enabled':'Notifications e-mail','storage.public_max_upload_mb':'Taille maximale des fichiers publics (Mo)'};
 const types={'site.available_locales':'json','site.maintenance_mode':'boolean','security.session_timeout_minutes':'integer','security.require_mfa_for_admins':'boolean','notifications.email_enabled':'boolean','storage.public_max_upload_mb':'integer'};
 let p=1,last=1;
 async function get(url){const r=await api(url),d=await r.json();if(!r.ok)throw new Error(d.message||('Erreur '+r.status));return d;}
 async function loadSettings(){const host=$('gldSetList');try{const d=await get('/api/v1/admin/system-settings'),rows=rowsFrom(d);host.innerHTML='<div class="table-wrap"><table><thead><tr><th>Paramètre</th><th>État</th><th>Action</th></tr></thead><tbody>'+Object.keys(names).map(k=>{const x=rows.find(v=>v.setting_key===k)||{};return '<tr><td><b>'+esc(names[k])+'</b><br><small>'+esc(k)+'</small></td><td>'+(x.has_value?'Configuré':'Non configuré')+'</td><td><button type="button" data-setting="'+esc(k)+'" style="width:auto">Modifier</button></td></tr>';}).join('')+'</tbody></table></div><div id="gldSetEditor"></div>';host.querySelectorAll('[data-setting]').forEach(b=>b.onclick=()=>edit(b.dataset.setting,rows));}catch(e){host.innerHTML='<p class="error">'+esc(e.message)+'</p>';}}
 function edit(key,rows){const host=$('gldSetEditor'),x=rows.find(v=>v.setting_key===key)||{},type=types[key]||'string';let field=type==='boolean'?'<select name="value" required><option value="" selected disabled>Choisir l’état souhaité</option><option value="true">Activé</option><option value="false">Désactivé</option></select>':type==='integer'?'<input name="value" type="number" min="1" required>':type==='json'?'<textarea name="value" required placeholder="[&quot;fr&quot;,&quot;en&quot;]"></textarea>':'<input name="value" type="'+(key==='site.public_contact_email'?'email':'text')+'" maxlength="5000" required>';
 host.innerHTML='<div class="admin-form"><h3>'+esc(names[key])+'</h3><p class="status">'+(x.has_value?'Valeur configurée.':'Pas encore configuré.')+' Saisissez la nouvelle valeur complète ; la valeur actuelle reste masquée.</p><form id="gldSetForm"><div class="field"><label>Nouvelle valeur</label>'+field+'</div><div class="form-actions"><button type="submit">Enregistrer</button><button id="gldSetCancel" type="button" style="background:#667085">Annuler</button></div><div class="form-feedback" aria-live="polite"></div></form></div>';
 $('gldSetCancel').onclick=()=>host.innerHTML='';$('gldSetForm').onsubmit=async e=>{e.preventDefault();const f=e.currentTarget,fb=f.querySelector('.form-feedback');let value=f.elements.value.value;if(type==='boolean')value=value==='true';if(type==='integer')value=Number(value);if(type==='json'){try{value=JSON.parse(value);}catch(_){fb.textContent='JSON invalide.';fb.className='form-feedback error';return;}}fb.textContent='Enregistrement…';fb.className='form-feedback status';try{const r=await api('/api/v1/admin/system-settings/'+encodeURIComponent(key),{method:'PUT',body:JSON.stringify({value:value,value_type:type})}),d=await r.json();if(!r.ok)throw new Error(d.message||('Erreur '+r.status));fb.textContent='Paramètre enregistré et journalisé.';fb.className='form-feedback success';await loadSettings();await loadAudit(1);}catch(err){fb.textContent=err.message;fb.className='form-feedback error';}};}
 async function loadAudit(n){const host=$('gldSetAudit');host.textContent='Chargement…';try{const d=await get('/api/v1/admin/system-audit-events?page='+n),rows=rowsFrom(d);p=Number(d.current_page||n);last=Number(d.last_page||1);host.innerHTML=rows.length?'<div class="table-wrap"><table><thead><tr><th>Date</th><th>Utilisateur</th><th>Événement</th><th>Objet</th></tr></thead><tbody>'+rows.map(x=>'<tr><td>'+esc(x.created_at||'—')+'</td><td>'+esc(x.actor_user_id||'—')+'</td><td>'+esc(x.event_key||'—')+'</td><td>'+esc(x.subject_type||'—')+' '+esc(x.subject_id||'')+'</td></tr>').join('')+'</tbody></table></div>':'<p class="status">Aucun événement.</p>';$('gldAuditPage').textContent='Page '+p+' / '+last;$('gldAuditPrev').disabled=p<=1;$('gldAuditNext').disabled=p>=last;}catch(e){host.innerHTML='<p class="error">'+esc(e.message)+'</p>';}}
 $('gldAuditPrev').onclick=()=>loadAudit(Math.max(1,p-1));$('gldAuditNext').onclick=()=>loadAudit(Math.min(last,p+1));await Promise.all([loadSettings(),loadAudit(1)]);
}
"""
s=s.replace(anchor,ui+"\n"+anchor,1)
dispatch=" if((m.key||'').toLowerCase()==='applications') return openApplicationsManagement();"
if s.count(dispatch)!=1: raise SystemExit("GLD applications dispatch missing.")
s=s.replace(dispatch,dispatch+"\n if((m.key||'').toLowerCase()==='international_reports') return openInternationalReportsManagement();\n if((m.key||'').toLowerCase()==='settings') return openSystemSettingsManagement();",1)
scripts=re.findall(r"<script\b[^>]*>(.*?)</script>",s,re.S|re.I)
if len(scripts)!=1: raise SystemExit("Expected one inline dashboard script.")
tmp=Path("/tmp/gld-reports-settings.js");tmp.write_text(scripts[0],encoding="utf-8")
subprocess.run(["node","--check",str(tmp)],check=True)
view.write_text(s,encoding="utf-8")
print("GLD reports and settings interfaces installed; JavaScript syntax OK.")
