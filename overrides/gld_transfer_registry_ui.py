from pathlib import Path
import re, subprocess, sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")
marker = "async function openModule(index){"
if "async function openTransferRegistry()" not in source:
    if source.count(marker) != 1:
        raise SystemExit("GLD Transfer registry UI insertion anchor missing or ambiguous.")
    fn = r"""async function openTransferRegistry(){
 const root=$('moduleView');root.classList.remove('hidden');
 root.innerHTML='<div class="card"><div class="toolbar"><div><h2 style="margin:0">Registre GLD Transfer</h2><p class="status">Prestataires de paiement, licences, parcours de contribution et contrôles — aucun paiement réel.</p></div><button id="gldTRBack" type="button" style="width:auto">Retour</button></div><div class="toolbar"><button id="gldTRProviders" type="button" style="width:auto">Prestataires</button><button id="gldTRCorridors" type="button" style="width:auto">Parcours de contribution</button><button id="gldTRAudits" type="button" style="width:auto">Journal d’audit</button></div><div id="gldTRPanel" class="status">Chargement…</div></div>';
 $('gldTRBack').onclick=function(){const url=new URL(window.location.href);url.searchParams.delete('module');history.replaceState({},'',url);closeModule();};root.scrollIntoView({behavior:'smooth',block:'start'});
 const panel=$('gldTRPanel');let providers=[],corridors=[];
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 async function req(url,opts){const r=await api(url,opts||{}),d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||('Erreur '+r.status));return d;}
 function formData(f){const p=Object.fromEntries(new FormData(f).entries());Object.keys(p).forEach(k=>{if(p[k]==='')delete p[k];});return p;}
 function feedback(el,msg,ok){el.className=ok?'success':'error';el.textContent=msg;}
 async function loadProviders(){const d=await req('/api/v1/admin/transfer-registry/providers');providers=Array.isArray(d.data)?d.data:[];return providers;}
 async function loadCorridors(){const d=await req('/api/v1/admin/transfer-registry/corridors');corridors=Array.isArray(d.data)?d.data:[];return corridors;}
 async function showProviders(){
  panel.innerHTML='<div class="admin-form"><h3>Ajouter un prestataire</h3><form id="gldTRProviderForm"><div class="form-grid">'+
  '<div class="field"><label>Dénomination légale</label><input name="legal_name" maxlength="180" required></div><div class="field"><label>Marque</label><input name="brand_name" maxlength="180"></div>'+
  '<div class="field"><label>Pays d’incorporation (ISO, ex. MW)</label><input name="incorporation_country" maxlength="2" pattern="[A-Z]{2}" required></div><div class="field"><label>Numéro d’immatriculation</label><input name="registration_number" maxlength="120"></div>'+
  '<div class="field"><label>Régulateur</label><input name="regulator" maxlength="180" required></div><div class="field"><label>Type de licence</label><input name="license_type" maxlength="120" required></div>'+
  '<div class="field"><label>Numéro de licence</label><input name="license_number" maxlength="140" required></div><div class="field"><label>Pays de licence (ISO)</label><input name="license_country" maxlength="2" pattern="[A-Z]{2}" required></div>'+
  '<div class="field"><label>Date d’émission</label><input name="license_issued_at" type="date"></div><div class="field"><label>Expiration de la licence</label><input name="license_expires_at" type="date"></div>'+
  '<div class="field"><label>Preuve officielle (URL)</label><input name="official_evidence_url" type="url" maxlength="2048"></div><div class="field"><label>Rôle du prestataire</label><select name="provider_role" required><option value="bank">Banque</option><option value="psp">Prestataire de paiement</option><option value="mto">Opérateur de paiement agréé</option><option value="agent">Agent</option><option value="acquirer">Acquéreur</option><option value="other">Autre</option></select></div>'+
  '<div class="field"><label>Services (séparés par virgules)</label><input name="service_types_text" placeholder="gld_contribution"></div><div class="field" style="grid-column:1/-1"><label>Notes de diligence</label><textarea name="diligence_notes" maxlength="5000"></textarea></div></div><div class="form-actions"><button type="submit">Enregistrer le prestataire</button></div><p id="gldTRProviderFeedback" class="form-feedback" aria-live="polite"></p></form></div><div class="admin-form"><h3>Prestataires enregistrés</h3><div id="gldTRProviderList">Chargement…</div></div>';
  const f=$('gldTRProviderForm');f.onsubmit=async e=>{e.preventDefault();const fb=$('gldTRProviderFeedback');try{const p=formData(f);p.incorporation_country=p.incorporation_country.toUpperCase();p.license_country=p.license_country.toUpperCase();p.service_types=(p.service_types_text||'').split(',').map(x=>x.trim()).filter(Boolean);delete p.service_types_text;await req('/api/v1/admin/transfer-registry/providers',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)});feedback(fb,'Prestataire enregistré en brouillon. Il n’est pas autorisé.',true);f.reset();await renderProviderList();}catch(e){feedback(fb,e.message,false);}};
  await renderProviderList();
 }
 async function renderProviderList(){
  const host=$('gldTRProviderList');if(!host)return;await loadProviders();
  host.innerHTML=providers.length?'<div style="overflow-x:auto"><table><thead><tr><th>Prestataire</th><th>Licence</th><th>Statut</th><th>Actions</th></tr></thead><tbody>'+providers.map(p=>'<tr><td><b>'+esc(p.legal_name)+'</b><br><small>'+esc(p.brand_name||'')+' · '+esc(p.license_country)+'</small></td><td>'+esc(p.regulator)+'<br>'+esc(p.license_number)+'<br><small>Expire : '+esc(p.license_expires_at||'—')+'</small></td><td>'+esc(p.status)+' / '+esc(p.license_status)+'</td><td><div class="row-actions">'+(p.status!=='verified'?'<button type="button" data-tr-verify="'+p.id+'">Vérifier</button>':'')+(p.status!=='suspended'?'<button type="button" data-tr-suspend="'+p.id+'" style="background:#b54708">Suspendre</button>':'')+'</div></td></tr>').join('')+'</tbody></table></div>':'<p class="status">Aucun prestataire enregistré.</p>';
  host.querySelectorAll('[data-tr-verify]').forEach(b=>b.onclick=async()=>{const id=b.dataset.trVerify,ref=prompt('Référence du contrat signé :');if(!ref)return;const expiry=prompt('Date d’expiration du contrat (AAAA-MM-JJ) :');if(!expiry)return;const review=prompt('Prochaine date de revue (AAAA-MM-JJ) :');if(!review)return;const notes=prompt('Notes de vérification et référence de preuve officielle :');if(!notes)return;try{await req('/api/v1/admin/transfer-registry/providers/'+id+'/verify',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({license_status:'active',contract_status:'signed',contract_reference:ref,contract_signed_at:new Date().toISOString().slice(0,10),contract_expires_at:expiry,next_review_at:review,verification_notes:notes})});await renderProviderList();alert('Prestataire vérifié. Les parcours de contribution restent soumis à validation séparée.');}catch(e){alert(e.message);}});
  host.querySelectorAll('[data-tr-suspend]').forEach(b=>b.onclick=async()=>{const reason=prompt('Motif obligatoire de suspension :');if(!reason)return;try{await req('/api/v1/admin/transfer-registry/providers/'+b.dataset.trSuspend+'/suspend',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({reason})});await renderProviderList();alert('Prestataire et parcours concernés suspendus.');}catch(e){alert(e.message);}});
 }
 async function showCorridors(){
  await loadProviders();
  panel.innerHTML='<div class="admin-form"><h3>Enregistrer un parcours de contribution</h3><form id="gldTRCorridorForm"><div class="form-grid">'+
  '<div class="field"><label>Prestataire vérifié</label><select name="provider_id" required><option value="">Choisir</option>'+providers.filter(p=>p.status==='verified').map(p=>'<option value="'+p.id+'">'+esc(p.legal_name)+'</option>').join('')+'</select></div>'+
  '<div class="field"><label>Type de parcours</label><select name="service_type"><option value="gld_contribution">Contribution financière à GLD</option></select></div>'+
  '<div class="field"><label>Pays d’origine du versement (ISO)</label><input name="sending_country" maxlength="2" pattern="[A-Z]{2}" required></div><div class="field"><label>Pays de réception par GLD (ISO)</label><input name="receiving_country" maxlength="2" pattern="[A-Z]{2}" required></div>'+
  '<div class="field"><label>Devise versée (ISO)</label><input name="sending_currency" maxlength="3" pattern="[A-Z]{3}" required></div><div class="field"><label>Devise reçue par GLD (ISO)</label><input name="receiving_currency" maxlength="3" pattern="[A-Z]{3}" required></div>'+
  '<div class="field"><label>Montant minimum (facultatif)</label><input name="minimum_amount" type="number" min="0" step="0.0001"></div><div class="field"><label>Montant maximum (facultatif)</label><input name="maximum_amount" type="number" min="0" step="0.0001"></div>'+
  '<div class="field"><label>Période de limite</label><input name="limit_period" maxlength="80"></div><div class="field"><label>Source du taux de change</label><input name="rate_source" maxlength="180"></div>'+
  '<div class="field"><label>Référence du contrat</label><input name="contract_reference" maxlength="180"></div><div class="field"><label>Règles officielles (URL)</label><input name="official_rules_url" type="url" maxlength="2048"></div>'+
  '<div class="field" style="grid-column:1/-1"><label>Barème des frais (JSON facultatif)</label><textarea name="fee_schedule_text" placeholder="{&quot;currency&quot;:&quot;MWK&quot;,&quot;fixed&quot;:0}"></textarea></div>'+
  '<div class="field" style="grid-column:1/-1"><label>Notes</label><textarea name="review_notes" maxlength="3000"></textarea></div></div><div class="form-actions"><button type="submit">Enregistrer le parcours bloqué</button></div><p id="gldTRCorridorFeedback" class="form-feedback" aria-live="polite"></p></form></div><div class="admin-form"><h3>Parcours de contribution enregistrés</h3><div id="gldTRCorridorList">Chargement…</div></div>';
  const f=$('gldTRCorridorForm');f.onsubmit=async e=>{e.preventDefault();const fb=$('gldTRCorridorFeedback');try{const p=formData(f);p.provider_id=Number(p.provider_id);['sending_country','receiving_country','sending_currency','receiving_currency'].forEach(k=>p[k]=p[k].toUpperCase());if(p.minimum_amount)p.minimum_amount=Number(p.minimum_amount);if(p.maximum_amount)p.maximum_amount=Number(p.maximum_amount);if(p.fee_schedule_text){p.fee_schedule=JSON.parse(p.fee_schedule_text);delete p.fee_schedule_text;}else delete p.fee_schedule_text;await req('/api/v1/admin/transfer-registry/corridors',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)});feedback(fb,'Parcours de contribution enregistré et bloqué par défaut.',true);f.reset();await renderCorridorList();}catch(e){feedback(fb,e.message,false);}};
  await renderCorridorList();
 }
 async function renderCorridorList(){
  const host=$('gldTRCorridorList');if(!host)return;await loadCorridors();
  host.innerHTML=corridors.length?'<div style="overflow-x:auto"><table><thead><tr><th>Parcours</th><th>Service</th><th>Prestataire</th><th>Statut</th><th>Actions</th></tr></thead><tbody>'+corridors.map(c=>'<tr><td>'+esc(c.sending_country)+' → '+esc(c.receiving_country)+'<br>'+esc(c.sending_currency)+' → '+esc(c.receiving_currency)+'</td><td>'+esc(c.service_type)+'</td><td>'+esc(c.provider_legal_name||'')+'<br><small>'+esc(c.provider_status||'')+'</small></td><td>'+esc(c.status)+'</td><td><div class="row-actions">'+(c.status==='blocked'?'<button data-tr-approve="'+c.id+'" type="button">Approuver sandbox</button>':'')+(c.status==='approved_for_sandbox'?'<button data-tr-test="'+c.id+'" type="button">Résultat sandbox</button>':'')+(!['suspended','closed'].includes(c.status)?'<button data-tr-csuspend="'+c.id+'" type="button" style="background:#b54708">Suspendre</button>':'')+'</div></td></tr>').join('')+'</tbody></table></div>':'<p class="status">Aucun parcours de contribution enregistré.</p>';
  host.querySelectorAll('[data-tr-approve]').forEach(b=>b.onclick=async()=>{const legal=prompt('Référence de l’avis juridique local :');if(!legal)return;const url=prompt('URL des règles officielles applicables :');if(!url)return;const notes=prompt('Notes de validation (autorisations dans le pays d’origine et le pays de réception GLD, frais, remboursements, plaintes, sécurité) :');if(!notes)return;try{await req('/api/v1/admin/transfer-registry/corridors/'+b.dataset.trApprove+'/approve-sandbox',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({both_sides_authorized:true,fees_disclosed:true,refunds_defined:true,complaints_defined:true,security_reviewed:true,legal_opinion_reference:legal,official_rules_url:url,review_notes:notes})});await renderCorridorList();alert('Parcours approuvé uniquement pour les tests sandbox.');}catch(e){alert(e.message);}});
  host.querySelectorAll('[data-tr-test]').forEach(b=>b.onclick=async()=>{const ref=prompt('Référence du test sandbox :');if(!ref)return;const result=confirm('Le test a-t-il réussi ? OK = réussi, Annuler = échec.');const notes=prompt('Notes et résultats du test :');if(!notes)return;try{await req('/api/v1/admin/transfer-registry/corridors/'+b.dataset.trTest+'/sandbox-test',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({test_reference:ref,result:result?'passed':'failed',notes})});await renderCorridorList();}catch(e){alert(e.message);}});
  host.querySelectorAll('[data-tr-csuspend]').forEach(b=>b.onclick=async()=>{const reason=prompt('Motif de suspension :');if(!reason)return;try{await req('/api/v1/admin/transfer-registry/corridors/'+b.dataset.trCsuspend+'/suspend',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({reason})});await renderCorridorList();}catch(e){alert(e.message);}});
 }
 async function showAudits(){panel.innerHTML='<div class="admin-form"><h3>Journal d’audit (100 dernières opérations)</h3><div id="gldTRAuditList">Chargement…</div></div>';const d=await req('/api/v1/admin/transfer-registry/audits');const rows=d.data||[];$('gldTRAuditList').innerHTML=rows.length?'<div style="overflow-x:auto"><table><thead><tr><th>Date</th><th>Acteur</th><th>Objet</th><th>Événement</th><th>Transition</th><th>Détails</th></tr></thead><tbody>'+rows.map(a=>'<tr><td>'+esc(a.created_at)+'</td><td>'+esc(a.actor_user_id)+'</td><td>'+esc(a.subject_type)+' #'+esc(a.subject_id)+'</td><td>'+esc(a.event_key)+'</td><td>'+esc(a.previous_status||'—')+' → '+esc(a.new_status||'—')+'</td><td>'+esc(a.safe_metadata||'')+'</td></tr>').join('')+'</tbody></table></div>':'<p class="status">Aucun événement d’audit.</p>';}
 $('gldTRProviders').onclick=()=>showProviders().catch(e=>panel.innerHTML='<p class="error">'+esc(e.message)+'</p>');
 $('gldTRCorridors').onclick=()=>showCorridors().catch(e=>panel.innerHTML='<p class="error">'+esc(e.message)+'</p>');
 $('gldTRAudits').onclick=()=>showAudits().catch(e=>panel.innerHTML='<p class="error">'+esc(e.message)+'</p>');
 await showProviders();
}
"""
    source = source.replace(marker, fn + "\n" + marker, 1)

# Show a dedicated entry point only when the authenticated admin API confirms access.
if "gldTransferRegistryAccessProbe" not in source:
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
    if len(scripts) != 1:
        raise SystemExit(f"Expected one dashboard inline script, found {len(scripts)}.")
    js = scripts[0]
    probe = r"""
window.addEventListener('load', async function gldTransferRegistryAccessProbe(){
 try{
  const response=await api('/api/v1/admin/transfer-registry/providers');
  if(!response.ok)return;
  const button=document.createElement('button');
  button.type='button';button.id='gldTransferRegistryEntry';button.textContent='Registre Transfer';
  button.style.cssText='position:fixed;right:18px;bottom:18px;z-index:9998;width:auto;padding:12px 16px;border:0;border-radius:10px;background:#102b55;color:#fff;font-weight:800;box-shadow:0 4px 18px #102b5540;cursor:pointer';
  button.addEventListener('click',function(){const url=new URL(window.location.href);url.searchParams.set('module','transfer-registry');history.pushState({gldTransferRegistry:true},'',url);openTransferRegistry().catch(e=>alert(e.message));});
  document.body.appendChild(button);
  window.addEventListener('popstate',function(){if(new URL(window.location.href).searchParams.get('module')==='transfer-registry'){openTransferRegistry().catch(e=>console.error('GLD Transfer:',e));}else{closeModule();}});
  if(new URL(window.location.href).searchParams.get('module')==='transfer-registry')openTransferRegistry().catch(e=>console.error('GLD Transfer:',e));
 }catch(e){}
});
"""
    js = js + "\n" + probe
    # Replace only the first/only inline script body.
    source = re.sub(r"(<script\b[^>]*>).*?(</script>)", lambda m:m.group(1)+js+m.group(2), source, count=1, flags=re.S|re.I)

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected exactly one inline dashboard script after patch, found {len(scripts)}.")
tmp = Path("/tmp/gld-transfer-registry-dashboard.js")
tmp.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(tmp)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD Transfer admin registry UI installed; JavaScript syntax OK.")
