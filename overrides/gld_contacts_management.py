from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
controller = root / "app/Http/Controllers/Api/V1/Admin/ContactRequestController.php"
view = root / "resources/views/dashboard.blade.php"
js = view.read_text(encoding="utf-8")

php = controller.read_text(encoding="utf-8")
old = """            ->when($request->filled('request_type'), fn ($q) => $q->where('request_type', $request->input('request_type')))
            ->when($request->filled('country_id'), fn ($q) => $q->where('country_id', $request->integer('country_id')))"""
new = """            ->when($request->filled('request_type'), fn ($q) => $q->where('request_type', $request->input('request_type')))
            ->when($request->filled('country_id'), fn ($q) => $q->where('country_id', $request->integer('country_id')))
            ->when($request->filled('search'), function ($q) use ($request) {
                $term = '%' . mb_strtolower(trim((string) $request->input('search'))) . '%';
                $q->where(function ($matches) use ($term) {
                    foreach (['full_name', 'email', 'phone', 'subject', 'message', 'request_type', 'country_name'] as $column) {
                        $matches->orWhereRaw("LOWER(COALESCE({$column}, '')) LIKE ?", [$term]);
                    }
                });
            })"""
if new not in php:
    if old not in php:
        raise SystemExit("GLD Contacts: exact index filter anchor missing.")
    php = php.replace(old, new, 1)
needle = """    public function index(Request $request)
    {
        return $this->scoped(ContactRequest::query(), $request)"""
replacement = """    public function index(Request $request)
    {
        $request->validate(['search' => ['sometimes', 'string', 'max:120']]);

        return $this->scoped(ContactRequest::query(), $request)"""
if replacement not in php:
    if needle not in php:
        raise SystemExit("GLD Contacts: index method anchor missing.")
    php = php.replace(needle, replacement, 1)
controller.write_text(php, encoding="utf-8")

ui = r"""async function openContactsManagement(){
 const root=$('moduleView');root.classList.remove('hidden');
 root.innerHTML='<style>.gld-contact-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:16px 0}.gld-contact-stat{background:#fff;border:1px solid #e3e9f2;border-top:4px solid #1e5aa8;border-radius:12px;padding:14px;min-width:0}.gld-contact-stat:nth-child(2){border-top-color:#16845b}.gld-contact-stat:nth-child(3){border-top-color:#e9b949}.gld-contact-stat:nth-child(4){border-top-color:#6941a5}.gld-contact-stat b{display:block;font-size:1.45rem;color:#102b55}.gld-contact-layout{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(280px,.8fr);gap:14px;align-items:start}.gld-contact-layout>div,.gld-contact-layout>aside{min-width:0}.gld-contact-layout aside{position:sticky;top:12px}@media(max-width:980px){.gld-contact-stats{grid-template-columns:repeat(2,minmax(0,1fr))}.gld-contact-layout{grid-template-columns:1fr}.gld-contact-layout aside{position:static}}@media(max-width:520px){.gld-contact-stats{grid-template-columns:1fr 1fr;gap:8px}.gld-contact-stat{padding:10px}}</style><div class="card"><div class="toolbar"><div><h2 style="margin:0">Gestion des contacts et des demandes reçues</h2><p class="status">Réception, recherche, suivi et historique sécurisé des échanges GLD.</p></div><button type="button" id="gldContactsBack" style="width:auto">Retour au tableau de bord</button></div><div id="gldContactStats" class="gld-contact-stats" aria-live="polite"><div class="gld-contact-stat">Total des demandes<b>—</b></div><div class="gld-contact-stat">Nouvelles<b>—</b></div><div class="gld-contact-stat">En cours<b>—</b></div><div class="gld-contact-stat">Répondues<b>—</b></div></div><div class="admin-form"><div class="form-grid"><div class="field"><label>Recherche</label><input id="gldContactSearch" type="search" maxlength="120" placeholder="Nom, e-mail, téléphone, objet ou message"></div><div class="field"><label>Statut</label><select id="gldContactStatus"><option value="">Tous les statuts</option>'+[['new','Nouvelle'],['in_review','En cours'],['awaiting_reply','En attente de réponse'],['responded','Réponse envoyée'],['closed','Clôturée'],['rejected','Rejetée']].map(function(v){return '<option value="'+v[0]+'">'+v[1]+'</option>';}).join('')+'</select></div><div class="field"><label>Type de demande</label><input id="gldContactType" maxlength="40" placeholder="Type"></div><div class="field"><label>ID du responsable</label><input id="gldContactAssignee" type="number" min="1" step="1"></div><div class="field"><label>ID du pays</label><input id="gldContactCountry" type="number" min="1" step="1"></div></div><div class="form-actions"><button type="button" id="gldContactFilter">Rechercher / filtrer</button><button type="button" class="secondary-cancel" id="gldContactReset">Réinitialiser</button><button type="button" id="gldContactExport" style="background:#16845b">Exporter la page CSV</button></div></div><div id="gldContactSummary" class="status" aria-live="polite"></div><div class="gld-contact-layout"><div><div id="gldContactList" class="section"><p class="status">Chargement…</p></div><div class="toolbar"><button type="button" id="gldContactPrev" style="width:auto" disabled>Page précédente</button><span id="gldContactPage" class="status">Page 1</span><button type="button" id="gldContactNext" style="width:auto" disabled>Page suivante</button></div></div><aside><div id="gldContactDetail"></div></aside></div></div>';
 $('gldContactsBack').addEventListener('click',closeModule);
 const list=$('gldContactList'),detail=$('gldContactDetail');
 let page=1,lastPage=1;
 let lastRows=[];
 const labels={new:'Nouvelle',in_review:'En examen',awaiting_reply:'En attente de réponse',responded:'Réponse envoyée',closed:'Clôturée',rejected:'Rejetée'};
 const priorities={low:'Basse',normal:'Normale',high:'Haute',urgent:'Urgente'};
 function err(d,s){return d.message||Object.values(d.errors||{}).flat().join(' ')||('Erreur '+s);}
 async function load(p){
  list.innerHTML='<p class="status">Chargement…</p>';
  const params=new URLSearchParams();
  [['search','gldContactSearch'],['status','gldContactStatus'],['request_type','gldContactType'],['assigned_to','gldContactAssignee'],['country_id','gldContactCountry']].forEach(function(pair){const v=$(pair[1]).value.trim();if(v)params.set(pair[0],v);});
  params.set('page',String(p));
  try{
   const r=await api('/api/v1/admin/contact-requests?'+params.toString()),d=await r.json();
   if(!r.ok)throw new Error(err(d,r.status));
   const rows=Array.isArray(d.data)?d.data:[];lastRows=rows;
   page=Number(d.current_page||p);lastPage=Number(d.last_page||1);
   $('gldContactSummary').textContent=Number(d.total||0)+' demande(s) trouvée(s) · '+rows.length+' sur cette page.';
   const countStatus=function(status){return rows.filter(function(x){return x.status===status;}).length;};
   $('gldContactStats').innerHTML=[['Total des demandes',Number(d.total||0)],['Nouvelles (page)',countStatus('new')],['En cours (page)',countStatus('in_review')+countStatus('awaiting_reply')],['Répondues (page)',countStatus('responded')]].map(function(x){return '<div class="gld-contact-stat"><span>'+escapeHtml(x[0])+'</span><b>'+escapeHtml(x[1])+'</b><small>Total filtré ou nombre visible sur cette page</small></div>';}).join('');
   $('gldContactPage').textContent='Page '+page+' sur '+lastPage;
   $('gldContactPrev').disabled=page<=1;$('gldContactNext').disabled=page>=lastPage;
   list.innerHTML=rows.length?'<div class="table-wrap"><table><thead><tr><th>Demandeur</th><th>Objet</th><th>Type</th><th>Statut</th><th>Priorité</th><th>Responsable</th><th>Reçue le</th><th>Action</th></tr></thead><tbody>'+rows.map(function(x){return '<tr><td><strong>'+escapeHtml(x.full_name||'')+'</strong><br><small>'+escapeHtml(x.email||x.phone||'—')+'</small></td><td>'+escapeHtml(x.subject||'')+'</td><td>'+escapeHtml(x.request_type||'')+'</td><td>'+escapeHtml(labels[x.status]||x.status||'—')+'</td><td>'+escapeHtml(priorities[x.priority]||x.priority||'—')+'</td><td>'+escapeHtml(x.assigned_to??'Non attribuée')+'</td><td>'+escapeHtml(x.created_at||'')+'</td><td><button type="button" data-contact-open="'+Number(x.id)+'">Consulter</button></td></tr>';}).join('')+'</tbody></table></div>':'<p class="status">Aucune demande correspondant aux filtres.</p>';
   list.querySelectorAll('[data-contact-open]').forEach(function(b){b.addEventListener('click',function(){show(Number(b.dataset.contactOpen));});});
  }catch(e){list.innerHTML='<p class="error">'+escapeHtml(e.message)+'</p>';$('gldContactSummary').textContent='La liste n’a pas pu être chargée.';}
 }
 async function show(id){
  detail.innerHTML='<div class="admin-form"><p class="status">Chargement de la demande…</p></div>';
  try{
   const r=await api('/api/v1/admin/contact-requests/'+id),x=await r.json();if(!r.ok)throw new Error(err(x,r.status));
   const messages=x.messages||[];
   detail.innerHTML='<section class="admin-form"><div class="toolbar"><h3>Demande #'+Number(x.id)+' — '+escapeHtml(x.subject||'')+'</h3><button type="button" class="secondary-cancel" id="gldContactClose">Fermer le détail</button></div><div class="form-grid"><div><strong>Demandeur</strong><p>'+escapeHtml(x.full_name||'')+'</p></div><div><strong>Coordonnées</strong><p>'+escapeHtml(x.email||'—')+'<br>'+escapeHtml(x.phone||'—')+'</p></div><div><strong>Pays</strong><p>'+escapeHtml(x.country_name||x.country?.name||'—')+'</p></div><div><strong>Langue</strong><p>'+escapeHtml(x.preferred_language||'—')+'</p></div><div><strong>Consentement</strong><p>'+(x.privacy_consent?'Confirmé':'Non confirmé')+'</p></div><div><strong>Reçue le</strong><p>'+escapeHtml(x.created_at||'—')+'</p></div><div><strong>Première réponse</strong><p>'+escapeHtml(x.first_response_at||'—')+'</p></div><div><strong>Clôturée le</strong><p>'+escapeHtml(x.closed_at||'—')+'</p></div></div><h4>Message initial</h4><p>'+escapeHtml(x.message||'')+'</p>'+(x.skills?'<p><strong>Compétences :</strong> '+escapeHtml(x.skills)+'</p>':'')+(x.proposed_contribution?'<p><strong>Contribution proposée :</strong> '+escapeHtml(x.proposed_contribution)+'</p>':'')+(x.availability?'<p><strong>Disponibilité :</strong> '+escapeHtml(x.availability)+'</p>':'')+'<h4>Suivi administratif</h4><form id="gldContactUpdate"><div class="form-grid"><div class="field"><label>Statut</label><select name="status">'+['new','in_review','awaiting_reply','responded','closed','rejected'].map(function(v){return '<option value="'+v+'" '+(x.status===v?'selected':'')+'>'+labels[v]+'</option>';}).join('')+'</select></div><div class="field"><label>Priorité</label><select name="priority">'+['low','normal','high','urgent'].map(function(v){return '<option value="'+v+'" '+(x.priority===v?'selected':'')+'>'+priorities[v]+'</option>';}).join('')+'</select></div><div class="field"><label>ID du responsable</label><input name="assigned_to" type="number" min="1" step="1" value="'+(x.assigned_to??'')+'"></div><div class="field"><label>ID du pays</label><input name="country_id" type="number" min="1" step="1" value="'+(x.country_id??'')+'"></div><div class="field" style="grid-column:1/-1"><label>Notes internes (administration uniquement)</label><textarea name="internal_notes" maxlength="10000">'+escapeHtml(x.internal_notes||'')+'</textarea></div></div><div class="form-actions"><button type="submit">Enregistrer le suivi</button></div><div class="form-feedback" aria-live="polite"></div></form><h4>Historique complet des échanges</h4><div class="message-thread">'+(messages.map(function(m){return '<article class="card"><p><strong>'+escapeHtml(m.author_type==='staff'?'Équipe GLD':'Demandeur')+'</strong> · '+escapeHtml(m.sent_at||m.created_at||'')+'</p><p>'+escapeHtml(m.message||'')+'</p></article>';}).join('')||'<p class="status">Aucun échange supplémentaire.</p>')+'</div>'+(['closed','rejected'].includes(x.status)?'<p class="status">Cette conversation est clôturée ou rejetée. Aucun nouveau message ne sera envoyé depuis ce formulaire.</p>':'<form id="gldContactReply"><div class="field"><label>Répondre dans la conversation</label><textarea name="message" required maxlength="10000"></textarea></div><div class="form-actions"><button type="submit">Enregistrer la réponse</button></div><div class="form-feedback" aria-live="polite"></div></form>')+'</section>';
   $('gldContactClose').addEventListener('click',function(){detail.innerHTML='';});
   $('gldContactUpdate').addEventListener('submit',async function(ev){ev.preventDefault();const f=ev.currentTarget,p={status:f.elements.status.value,priority:f.elements.priority.value,internal_notes:f.elements.internal_notes.value,assigned_to:f.elements.assigned_to.value?Number(f.elements.assigned_to.value):null,country_id:f.elements.country_id.value?Number(f.elements.country_id.value):null},fb=f.querySelector('.form-feedback');try{const rr=await api('/api/v1/admin/contact-requests/'+id,{method:'PATCH',body:JSON.stringify(p)}),dd=await rr.json();if(!rr.ok)throw new Error(err(dd,rr.status));fb.className='form-feedback success';fb.textContent='Suivi enregistré.';await load(page);await show(id);}catch(e){fb.className='form-feedback error';fb.textContent=e.message;}});
   const reply=$('gldContactReply');if(reply)reply.addEventListener('submit',async function(ev){ev.preventDefault();const f=ev.currentTarget,fb=f.querySelector('.form-feedback');try{const rr=await api('/api/v1/admin/contact-requests/'+id+'/messages',{method:'POST',body:JSON.stringify({message:f.elements.message.value})}),dd=await rr.json();if(!rr.ok)throw new Error(err(dd,rr.status));await load(page);await show(id);}catch(e){fb.className='form-feedback error';fb.textContent=e.message;}});
   detail.scrollIntoView({behavior:'smooth',block:'start'});
  }catch(e){detail.innerHTML='<div class="admin-form"><p class="error">'+escapeHtml(e.message)+'</p></div>';}
 }
 $('gldContactExport').addEventListener('click',function(){const columns=[['Date','created_at'],['Nom','full_name'],['E-mail','email'],['Téléphone','phone'],['Objet','subject'],['Type','request_type'],['Statut','status'],['Priorité','priority'],['Responsable','assigned_to']];const rows=[columns.map(function(c){return c[0];}),...lastRows.map(function(item){return columns.map(function(c){return item[c[1]]??'';});})];const csv=rows.map(function(row){return row.map(function(value){return '"'+String(value??'').replace(/"/g,'""')+'"';}).join(';');}).join('\\r\\n');const url=URL.createObjectURL(new Blob(['\\ufeff'+csv],{type:'text/csv;charset=utf-8'}));const link=document.createElement('a');link.href=url;link.download='gld-demandes-contacts-page-'+page+'.csv';link.click();URL.revokeObjectURL(url);});
 $('gldContactFilter').addEventListener('click',function(){load(1);});
 $('gldContactSearch').addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();load(1);}});
 $('gldContactReset').addEventListener('click',function(){$('gldContactSearch').value='';$('gldContactStatus').value='';$('gldContactType').value='';$('gldContactAssignee').value='';$('gldContactCountry').value='';detail.innerHTML='';load(1);});
 $('gldContactPrev').addEventListener('click',function(){load(Math.max(1,page-1));});
 $('gldContactNext').addEventListener('click',function(){load(Math.min(lastPage,page+1));});
 await load(1);
}"""
pattern = re.compile(r"async function openContactsManagement\s*\(\)\s*\{.*?\n\}\s*(?=async function openModule\s*\()", re.S)
js, count = pattern.subn(ui + "\n\n", js, count=1)
if count != 1:
    raise SystemExit("GLD Contacts: dedicated dashboard function not found exactly once.")
scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", js, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"GLD Contacts: expected one inline dashboard script, found {len(scripts)}.")
tmp = Path("/tmp/gld-contacts-inline.js")
tmp.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(tmp)], check=True)
view.write_text(js, encoding="utf-8")
print("GLD Contacts: search, filters, pagination and protected conversation history installed.")
