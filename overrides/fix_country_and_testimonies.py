from pathlib import Path
import re, sys

root = Path(sys.argv[1])
dashboard = root / "resources/views/dashboard.blade.php"
source = dashboard.read_text(encoding="utf-8")

# Add the testimony module only when its existing controller and route are present.
routes = (root / "routes/api.php").read_text(encoding="utf-8")
if "TestimonyController" not in routes or "testimonies" not in routes:
    raise SystemExit("Testimony module not activated: its existing API route is absent; refusing to expose a dead menu item.")

# The current lazy-module overlay renders one subsection at a time.
old = "const configs=moduleViews[m.key]||[];"
new = "const configs=(m.key==='testimonies'?[['Témoignages','/api/v1/admin/testimonies']]:(moduleViews[m.key]||[]));"
if old in source and new not in source:
    source = source.replace(old, new, 1)
elif new not in source:
    raise SystemExit("Testimony navigation insertion point not found.")

# Load the canonical country catalogue and turn free-text country fields into a select.
helper = r"""
function gldCountryKey(value){
 return String(value||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
}
async function installCountrySelect(path,host){
 const candidates=[...host.querySelectorAll('input,textarea,select')].filter(el=>/country|pays/i.test((el.name||'')+' '+(el.id||'')));
 if(!candidates.length)return;
 try{
  const response=await api('/api/v1/admin/organization/countries');
  const payload=await response.json();
  if(!response.ok)throw new Error(payload.message||'Liste des pays indisponible.');
  const countries=rowsFrom(payload).filter(c=>c&&((c.name||c.country_name||c.label))&&c.id!=null);
  const isCreateForm=!!host.querySelector('.create-record-form');
  const countrySelects=[];
  if(!countries.length)throw new Error('Le catalogue officiel ne contient aucun pays exploitable.');
  const aliases={'rdc':'CD','dr congo':'CD','congo kinshasa':'CD','republique democratique du congo':'CD','democratic republic of the congo':'CD','congo the democratic republic of the':'CD'};
  for(const field of candidates){
   const key=(field.name||field.id||'').toLowerCase();
   const useId=key.includes('country_id');
   const current=String(field.value||'').trim();
   const currentKey=gldCountryKey(current);
   const desiredCode=aliases[currentKey]||'';
   const select=document.createElement('select');
   select.name=field.name;select.id=field.id;select.required=field.required;
   select.className=field.className;select.setAttribute('aria-label',field.getAttribute('aria-label')||'Pays');
   const placeholder=document.createElement('option');placeholder.value='';placeholder.textContent='Sélectionner un pays';select.appendChild(placeholder);
   let selected=false;
   for(const country of countries){
    const name=String(country.name||country.country_name||country.label);
    const code=String(country.iso_code||country.iso2||country.code||'').toUpperCase();
    const value=useId?String(country.id):(key.includes('code')?code:name);
    if(!value)continue;
    const option=document.createElement('option');option.value=value;option.textContent=name;
    const match=!isCreateForm&&currentKey&&([gldCountryKey(name),gldCountryKey(code),gldCountryKey(country.id)].includes(currentKey)||!!desiredCode&&code===desiredCode);
    if(match&&!selected){option.selected=true;selected=true;}
    select.appendChild(option);
   }
   if(select.options.length>1){field.replaceWith(select);countrySelects.push({key,select});}
  }
  const idSelect=countrySelects.find(x=>x.key.includes('country_id'));
  const nameSelect=countrySelects.find(x=>x.key.includes('country_name')||x.key==='country');
  if(idSelect&&nameSelect){
   const sync=(from,to)=>{const chosen=from.select.value;if(!chosen)return;const item=countries.find(c=>String(c.id)===chosen||gldCountryKey(c.name||c.country_name||c.label)===gldCountryKey(chosen));if(!item)return;to.select.value=to.key.includes('country_id')?String(item.id):String(item.name||item.country_name||item.label);};
   idSelect.select.addEventListener('change',()=>sync(idSelect,nameSelect));
   nameSelect.select.addEventListener('change',()=>sync(nameSelect,idSelect));
  }
 }catch(error){console.warn('GLD country catalogue:',error.message);}
}
"""
if "async function installCountrySelect(path,host)" not in source:
    anchor = "async function openModule(index){"
    if anchor not in source: raise SystemExit("openModule insertion point not found.")
    source = source.replace(anchor, helper + "\n" + anchor, 1)

call = "renderCreateForm(path,host);"
if "renderCreateForm(path,host); await installCountrySelect(path,host);" not in source:
    if call not in source: raise SystemExit("Create-form country selector insertion point not found.")
    source = source.replace(call, "renderCreateForm(path,host); await installCountrySelect(path,host); if(path==='/api/v1/admin/testimonies'){const pseudonym=host.querySelector('[name=\"use_pseudonym\"]');if(pseudonym)pseudonym.checked=true;}", 1)

# Add learner creation to the existing Training module; the API validates territorial scope.
if "'/api/v1/admin/training/learners':{" not in source:
    learner_anchor = " '/api/v1/admin/training/courses':"
    learner_entry = " '/api/v1/admin/training/learners':{title:'Inscrire un apprenant',fields:[['full_name','Nom complet','text',true],['email','Adresse e-mail','email'],['phone','Téléphone','tel'],['country_id','Pays','number'],['organizational_unit_id','Unité organisationnelle (ID)','number'],['preferred_language','Langue préférée (code)','text'],['private_notes','Notes privées (accès réservé)','textarea']]},\n"
    if learner_anchor not in source: raise SystemExit("Training learner form anchor missing.")
    source = source.replace(learner_anchor, learner_entry + learner_anchor, 1)
# Add the protected testimony draft form.
if "'/api/v1/admin/testimonies':{" not in source:
    create_anchor = " '/api/v1/admin/youth-activities':"
    create_entry = " '/api/v1/admin/testimonies':{title:'Créer un témoignage (brouillon privé)',fields:[['title','Titre du témoignage','text',true],['summary','Résumé','textarea'],['story','Récit du témoignage','textarea',true],['language','Langue (code, ex. fr)','text',true],['category','Catégorie','text'],['country_id','Pays','number'],['person_display_name','Nom à afficher (facultatif)','text'],['use_pseudonym','Publier sous pseudonyme','checkbox'],['is_minor','La personne est mineure','checkbox']]},\n"
    if create_anchor not in source: raise SystemExit("Testimony form anchor missing.")
    source = source.replace(create_anchor, create_entry + create_anchor, 1)
# Add workflow actions only once.
if "path==='/api/v1/admin/testimonies'&&status==='draft'" not in source:
    actions_anchor = " if(path==='/api/v1/admin/finance/transactions'&&status==='approved'&&['contribution','expense'].includes(record.transaction_type)&&!record.reversal_of_id&&!record.reversal)add('Créer une contre-écriture','reverse');"
    actions = " if(path==='/api/v1/admin/testimonies'&&status==='draft')add('Soumettre','submit');\n if(path==='/api/v1/admin/testimonies'&&status==='submitted')add('Examiner','review');\n if(path==='/api/v1/admin/testimonies'&&record.consent_status!=='approved'&&status!=='withdrawn')add('Enregistrer le consentement','consent');\n if(path==='/api/v1/admin/testimonies'&&status==='approved'&&record.consent_status==='approved')add('Publier','publish');\n if(path==='/api/v1/admin/testimonies'&&status==='published')add('Retirer','withdraw');"
    if actions_anchor not in source: raise SystemExit("Testimony action anchor missing.")
    source = source.replace(actions_anchor, actions_anchor + "\n" + actions, 1)

helper = r'''
function refreshSelectedModule(host){
 const path=window.currentModulePath||'/api/v1/admin/testimonies';
 const label=window.currentModuleLabel||'Témoignages';
 host.querySelectorAll(':scope > .section').forEach(el=>el.remove());
 return loadModuleList(label,path,host,window.currentModuleKey||'testimonies');
}
function openTestimonyConsentForm(button,id){
 const panel=button.closest('.section');const host=button.closest('#moduleLists')||panel;panel.querySelector('.gld-testimony-consent')?.remove();
 const box=document.createElement('div');box.className='admin-form gld-testimony-consent';
 box.innerHTML='<h4>Consentement — témoignage #'+Number(id)+'</h4><p class="status">Indiquez les chemins internes des justificatifs déjà déposés dans le stockage sécurisé GLD. Pour un mineur, le justificatif du représentant légal est obligatoire. Cette étape ne publie pas le témoignage.</p><form><div class="form-grid"><div class="field"><label>Chemin du consentement de la personne</label><input name="consent_document_path" required maxlength="1024" placeholder="Chemin du document sécurisé"></div><div class="field"><label>Chemin du consentement parental (si mineur)</label><input name="guardian_consent_path" maxlength="1024" placeholder="Chemin du document parental"></div></div><div class="form-actions"><button type="submit">Enregistrer le consentement</button><button type="button" class="secondary-cancel">Annuler</button></div><div class="form-feedback" aria-live="polite"></div></form>';
 panel.appendChild(box);box.querySelector('.secondary-cancel').onclick=()=>box.remove();
 box.querySelector('form').onsubmit=async e=>{e.preventDefault();const form=e.currentTarget;const payload=Object.fromEntries(new FormData(form).entries());const fb=form.querySelector('.form-feedback');fb.className='form-feedback status';fb.textContent='Enregistrement…';try{const r=await api('/api/v1/admin/testimonies/'+id+'/consent',{method:'POST',body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Échec de l’enregistrement.');fb.className='form-feedback success';fb.textContent='Consentement enregistré pour vérification. Le témoignage reste privé.';await refreshSelectedModule(host);}catch(err){fb.className='form-feedback error';fb.textContent=err.message;}};
}
function openTestimonyReviewForm(button,id){
 const panel=button.closest('.section');const host=button.closest('#moduleLists')||panel;panel.querySelector('.gld-testimony-review')?.remove();
 const box=document.createElement('div');box.className='admin-form gld-testimony-review';
 box.innerHTML='<h4>Examen du témoignage #'+Number(id)+'</h4><p class="status">Vérifiez le récit et les justificatifs de consentement avant toute approbation. Pour un mineur, le consentement du représentant légal doit être présent.</p><form><div class="form-grid"><div class="field"><label>Décision</label><select name="decision" required><option value="">Choisir une décision</option><option value="approved">Approuver</option><option value="needs_changes">Demander des modifications</option><option value="rejected">Rejeter</option></select></div><div class="field"><label>Notes de révision</label><textarea name="notes" maxlength="4000"></textarea></div><div class="field"><label><input type="checkbox" name="consent_verified" value="1" required style="width:auto"> J’ai vérifié le consentement et les autorisations nécessaires.</label></div></div><div class="form-actions"><button type="submit">Enregistrer la décision</button><button type="button" class="secondary-cancel">Annuler</button></div><div class="form-feedback" aria-live="polite"></div></form>';
 host.appendChild(box);box.querySelector('.secondary-cancel').onclick=()=>box.remove();
 box.querySelector('form').onsubmit=async e=>{e.preventDefault();const form=e.currentTarget;const payload={decision:form.elements.decision.value,notes:form.elements.notes.value,consent_verified:form.elements.consent_verified.checked};const fb=form.querySelector('.form-feedback');fb.className='form-feedback status';fb.textContent='Enregistrement…';try{const r=await api('/api/v1/admin/testimonies/'+id+'/review',{method:'POST',body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Échec de la révision.');fb.className='form-feedback success';fb.textContent='Décision enregistrée.';await refreshSelectedModule(host);}catch(err){fb.className='form-feedback error';fb.textContent=err.message;}};
}
'''
if "function openTestimonyConsentForm(button,id)" not in source:
    source = source.replace("async function runRowAction(button){", helper + "\nasync function runRowAction(button){", 1)
# Route testimony consent and review buttons through their dedicated forms.
dispatch_anchor = " if(action==='edit'){openRecordEditor(path,id);return;}"
dispatch_add = " if(path==='/api/v1/admin/testimonies'&&action==='review'){openTestimonyReviewForm(button,id);return;}\n if(path==='/api/v1/admin/testimonies'&&action==='consent'){openTestimonyConsentForm(button,id);return;}"
if "openTestimonyReviewForm(button,id);return;" not in source:
    if dispatch_anchor not in source: raise SystemExit("Testimony action dispatch anchor missing.")
    source = source.replace(dispatch_anchor, dispatch_add + "\n" + dispatch_anchor, 1)
# Map the remaining testimony lifecycle actions to their protected API routes.
if "path==='/api/v1/admin/testimonies'&&action!=='review'" not in source:
    route_anchor = " if(!url)return;"
    route_add = " if(path==='/api/v1/admin/testimonies'&&action!=='review'&&action!=='consent'){url=path+'/'+id+'/'+action;}"
    if route_anchor not in source: raise SystemExit("Testimony lifecycle route anchor missing.")
    source = source.replace(route_anchor, route_add + "\n" + route_anchor, 1)
# Do not offer a change-request decision until a safe edit endpoint exists.
source = source.replace('<option value="needs_changes">Demander des modifications</option>', '')
source = source.replace("if(['approve','publish'].includes(action)&&!confirm(", "if(['approve','publish','withdraw'].includes(action)&&!confirm(")
dashboard.write_text(source, encoding="utf-8")

# Add the testimony card to the same permission family as other editorial modules.
controller = root / "app/Http/Controllers/Api/V1/Admin/DashboardController.php"
s = controller.read_text(encoding="utf-8")
if "'key' => 'testimonies'" not in s:
    anchor = "['key' => 'communication', 'label' => 'Communication / actualités', 'permission' => 'communication.manage', 'endpoint' => '/api/v1/admin/news'],"
    if anchor not in s: raise SystemExit("Dashboard communication module anchor not found.")
    s = s.replace(anchor, anchor + "\n            ['key' => 'testimonies', 'label' => 'Témoignages', 'permission' => 'testimonies.manage', 'endpoint' => '/api/v1/admin/testimonies'],", 1)
controller.write_text(s, encoding="utf-8")

# Direct publication and reversible unpublish for testimonies.
testimony_controller = root / "app/Http/Controllers/Api/V1/Admin/TestimonyController.php"
tc = testimony_controller.read_text(encoding="utf-8")
old_publish = """    public function publish(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        abort_unless($testimony->status === "approved" && $testimony->consent_status === "approved", 422, "Approbation et consentement requis.");
        abort_if($testimony->is_minor && !$testimony->guardian_consent_received_at, 422, "Autorisation parentale requise.");
        $testimony->update(["status" => "published", "visibility" => "public", "published_at" => now()]);
        return $testimony->refresh();
    }

    public function withdraw(Request $request, Testimony $testimony)"""
new_publish = """    public function publish(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        $request->validate(["consent_confirmed" => ["required", "accepted"]]);
        abort_if($testimony->is_minor && (!$testimony->guardian_consent_path || !$testimony->guardian_consent_received_at), 422, "L autorisation du représentant légal doit être conservée avant publication.");
        $testimony->update(["status" => "published", "visibility" => "public", "consent_status" => "approved", "approved_at" => $testimony->approved_at ?? now(), "approved_by" => $testimony->approved_by ?? $request->user()->id, "published_at" => now(), "withdrawn_at" => null]);
        $testimony->media()->update(["publicly_approved" => true]);
        return $testimony->refresh();
    }

    public function unpublish(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        $testimony->update(["status" => "approved", "visibility" => "private"]);
        return response()->json(["message" => "Témoignage dépublié. Le témoignage et ses médias sont conservés.", "testimony" => $testimony->refresh()]);
    }

    public function withdraw(Request $request, Testimony $testimony)"""
if old_publish not in tc: raise SystemExit("Existing testimony publish method not found.")
testimony_controller.write_text(tc.replace(old_publish, new_publish, 1), encoding="utf-8")
routes_file = root / "routes/api.php"
routes_source = routes_file.read_text(encoding="utf-8")
route_line = "            Route::post('/testimonies/{testimony}/publish', [AdminTestimonyController::class, 'publish']);"
if route_line not in routes_source: raise SystemExit("Existing testimony publish route not found.")
if "AdminTestimonyController::class, 'unpublish'" not in routes_source:
    routes_source = routes_source.replace(route_line, route_line + "\\n            Route::post('/testimonies/{testimony}/unpublish', [AdminTestimonyController::class, 'unpublish']);", 1)
routes_file.write_text(routes_source, encoding="utf-8")
print("GLD country selector and simplified testimony publishing installed.")
