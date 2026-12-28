from pathlib import Path
import re, sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

marker = " if ((m.key||'').toLowerCase().includes('mission')) {"
if marker not in source:
    raise SystemExit("Mission archive insertion point not found; run after lazy_module_tabs.py.")

workspace = r"""
 if ((m.key||'').toLowerCase()==='training') {
   const trainingTab=(label,key)=>{
     const b=document.createElement('button');b.type='button';b.textContent=label;b.style.width='auto';b.style.margin='0';
     b.addEventListener('click',()=>showTrainingPanel(key,b));tabs.appendChild(b);
   };
   trainingTab('Modifier un cours','edit-course');
   trainingTab('Médias des formations','media');
   trainingTab('Séances','sessions');
   trainingTab('Inscriptions','enrollments');
   trainingTab('Présences, évaluations et certificats','tracking');
   const courseCache={}, learnerCache={};
   let trainingCourses=null, trainingLearners=null;
   async function trainingJson(url,options){
     const r=await api(url,options||{});
     const d=await r.json().catch(()=>({}));
     if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||('Erreur '+r.status));
     return d;
   }
   async function trainingBase(){
     if(!trainingCourses)trainingCourses=rowsFrom(await trainingJson('/api/v1/admin/training/courses'));
     if(!trainingLearners)trainingLearners=rowsFrom(await trainingJson('/api/v1/admin/training/learners'));
   }
   function trainingOptions(select,items,label){
     select.innerHTML='<option value="">Choisir…</option>'+items.map(x=>'<option value="'+Number(x.id)+'">'+escapeHtml(label(x))+' (#'+Number(x.id)+')</option>').join('');
   }
   async function trainingCourse(id){
     if(!courseCache[id]){const d=await trainingJson('/api/v1/admin/training/courses/'+id);courseCache[id]=d.course||d;}
     return courseCache[id];
   }
   async function trainingLearner(id){
     if(!learnerCache[id]){const d=await trainingJson('/api/v1/admin/training/learners/'+id);learnerCache[id]=d.learner||d;}
     return learnerCache[id];
   }
   async function fillTrainingCourseChildren(courseSelect,targetId,kind){
     const target=document.getElementById(targetId);if(!target)return;
     target.innerHTML='<option value="">Choisir…</option>';
     if(!courseSelect.value)return;
     const course=await trainingCourse(courseSelect.value);
     const items=course[kind]||[];
     trainingOptions(target,items,x=>(x.title||x.name||kind)+' · '+(x.status||''));
   }
   async function fillTrainingEnrollments(learnerSelect,targetId){
     const target=document.getElementById(targetId);if(!target)return;
     target.innerHTML='<option value="">Choisir…</option>';
     if(!learnerSelect.value)return;
     const learner=await trainingLearner(learnerSelect.value);
     trainingOptions(target,learner.enrollments||[],x=>((x.course&&x.course.title)||('Formation #'+x.course_id))+' · '+(x.status||''));
   }
   async function trainingCatalogOptions(){
     await trainingBase();
     host.querySelectorAll('[data-training-courses]').forEach(s=>trainingOptions(s,trainingCourses,x=>(x.title||'Formation')+' · '+(x.code||'')));
     host.querySelectorAll('[data-training-learners]').forEach(s=>trainingOptions(s,trainingLearners,x=>x.full_name||'Apprenant'));
   }
   function trainingPayload(form){
     const p=Object.fromEntries(new FormData(form).entries());
     ['country_id','organizational_unit_id','capacity','duration_hours','maximum_score','score'].forEach(k=>{if(p[k]!==undefined&&p[k]!=='')p[k]=Number(p[k]);});
     ['starts_at','ends_at'].forEach(k=>{if(p[k])p[k]=p[k].replace('T',' ')+':00';});
     return p;
   }
   function bindTrainingForm(id,handler){
     const f=document.getElementById(id);if(!f)return;
     f.addEventListener('submit',async e=>{
       e.preventDefault();const fb=f.querySelector('.form-feedback'),button=f.querySelector('button[type="submit"]');
       button.disabled=true;fb.className='form-feedback status';fb.textContent='Enregistrement…';
       try{await handler(trainingPayload(f));fb.className='form-feedback success';fb.textContent='Opération enregistrée dans GLD.';f.reset();}
       catch(err){fb.className='form-feedback error';fb.textContent=err.message;}
       finally{button.disabled=false;}
     });
   }
   async function showTrainingPanel(kind,activeButton){
     [...tabs.children].forEach(b=>{b.setAttribute('aria-pressed',b===activeButton?'true':'false');b.style.background=b===activeButton?'#10243A':'#667085';});
     host.innerHTML='<p class="status">Chargement du module Formations…</p>';
     try{await trainingBase();}catch(err){host.innerHTML='<p class="error">'+escapeHtml(err.message)+'</p>';return;}
     if(kind==='edit-course'){
       host.innerHTML='<div class="admin-form"><h3>Modifier une formation existante</h3><form id="gldTrainingCourseEdit"><div class="form-grid">'+
       '<div class="field" style="grid-column:1/-1"><label>Choisir la formation</label><select id="gldTrainingCourseChoice" required><option value="">Chargement…</option></select></div>'+
       '<div class="field"><label>Titre</label><input name="title" required maxlength="200"></div>'+
       '<div class="field"><label>Type de formation</label><select name="course_type" required><option value="biblical">Biblique</option><option value="practical">Pratique</option><option value="operational">Opérationnelle</option></select></div>'+
       '<div class="field"><label>Mode de formation</label><select name="delivery_mode" required><option value="in_person">En présentiel</option><option value="online">En ligne</option><option value="hybrid">Hybride</option></select></div>'+
       '<div class="field"><label>Langue</label><input name="language" required maxlength="10"></div>'+
       '<div class="field"><label>Durée (heures)</label><input name="duration_hours" type="number" min="1" max="5000"></div>'+
       '<div class="field"><label>Statut</label><select name="status" required><option value="draft">Brouillon</option><option value="published">Publié</option><option value="active">Actif</option><option value="archived">Archivé</option></select></div>'+
       '<div class="field" style="grid-column:1/-1"><label>Description</label><textarea name="description"></textarea></div>'+
       '</div><div class="form-actions"><button type="submit">Enregistrer les modifications</button></div><div class="form-feedback" aria-live="polite"></div></form></div>';
       const choice=document.getElementById('gldTrainingCourseChoice'),form=document.getElementById('gldTrainingCourseEdit');
       trainingOptions(choice,trainingCourses,x=>(x.title||'Formation')+' · '+(x.code||''));
       choice.addEventListener('change',async()=>{
         form.reset();if(!choice.value)return;
         try{const c=await trainingCourse(choice.value);['title','course_type','delivery_mode','language','duration_hours','status','description'].forEach(k=>{if(form.elements.namedItem(k))form.elements.namedItem(k).value=c[k]??'';});}
         catch(err){form.querySelector('.form-feedback').textContent=err.message;}
       });
       bindTrainingForm('gldTrainingCourseEdit',async p=>{
         const id=choice.value;if(!id)throw new Error('Choisissez une formation.');
         await trainingJson('/api/v1/admin/training/courses/'+id,{method:'PATCH',body:JSON.stringify(p)});
         delete courseCache[id];trainingCourses=null;
         const updated=await trainingJson('/api/v1/admin/training/courses');
         trainingCourses=rowsFrom(updated);
         trainingOptions(choice,trainingCourses,x=>(x.title||'Formation')+' · '+(x.code||''));
         choice.value=id;
       });
     }else if(kind==='media'){
       host.innerHTML='<div class="admin-form"><h3>Gérer les médias d’une formation</h3><div class="form-grid"><div class="field" style="grid-column:1/-1"><label>Choisir une formation</label><select id="gldTrainingMediaCourse" data-training-courses required></select></div></div><div class="form-actions"><button type="button" id="gldTrainingMediaOpen">Ouvrir le gestionnaire des médias</button></div><p class="status">Images, vidéos MP4/WebM et PDF. Les fichiers restent privés jusqu’à validation.</p></div>';
       await trainingCatalogOptions();
       document.getElementById('gldTrainingMediaOpen').addEventListener('click',()=>{
         const id=Number(document.getElementById('gldTrainingMediaCourse').value);
         if(!id){alert('Choisissez une formation.');return;}
         if(typeof gldOpenMediaManager!=='function'){alert('Le gestionnaire des médias n’est pas disponible.');return;}
         gldOpenMediaManager('/api/v1/admin/training/courses',id);
       });
     }else if(kind==='sessions'){
       host.innerHTML='<div class="admin-form"><h3>Planifier une séance de formation</h3><form id="gldTrainingSessionForm"><div class="form-grid">'+
       '<div class="field"><label>Formation</label><select name="course_id" data-training-courses required></select></div>'+
       '<div class="field"><label>Titre de la séance</label><input name="title" required maxlength="200"></div>'+
       '<div class="field"><label>Début</label><input name="starts_at" type="datetime-local" required></div>'+
       '<div class="field"><label>Fin</label><input name="ends_at" type="datetime-local" required></div>'+
       '<div class="field"><label>ID du pays (facultatif)</label><input name="country_id" type="number" min="1"></div>'+
       '<div class="field"><label>Capacité</label><input name="capacity" type="number" min="1"></div>'+
       '<div class="field"><label>Lieu</label><input name="venue" maxlength="255"></div>'+
       '<div class="field"><label>Lien de réunion en ligne</label><input name="meeting_url" type="url"></div>'+
       '<div class="field" style="grid-column:1/-1"><label>Notes de séance</label><textarea name="session_notes"></textarea></div>'+
       '</div><div class="form-actions"><button type="submit">Enregistrer la séance</button></div><div class="form-feedback" aria-live="polite"></div></form></div>';
       await trainingCatalogOptions();
       bindTrainingForm('gldTrainingSessionForm',async p=>{const id=p.course_id;delete p.course_id;await trainingJson('/api/v1/admin/training/courses/'+id+'/sessions',{method:'POST',body:JSON.stringify(p)});});
     }else if(kind==='enrollments'){
       host.innerHTML='<div class="admin-form"><h3>Ajouter un apprenant</h3><form id="gldTrainingLearner"><div class="form-grid">'+
       '<div class="field"><label>Nom complet</label><input name="full_name" required maxlength="180"></div>'+
       '<div class="field"><label>Adresse e-mail</label><input name="email" type="email" maxlength="180"></div>'+
       '<div class="field"><label>Téléphone</label><input name="phone" maxlength="60"></div>'+
       '<div class="field"><label>ID du pays (facultatif)</label><input name="country_id" type="number" min="1"></div>'+
       '<div class="field"><label>ID de l’unité organisationnelle (facultatif)</label><input name="organizational_unit_id" type="number" min="1"></div>'+
       '<div class="field"><label>Langue préférée</label><input name="preferred_language" maxlength="10" placeholder="fr"></div>'+
       '<div class="field" style="grid-column:1/-1"><label>Notes administratives privées</label><textarea name="private_notes"></textarea></div>'+
       '</div><div class="form-actions"><button type="submit">Enregistrer l’apprenant</button></div><div class="form-feedback" aria-live="polite"></div></form></div>'+
       '<div class="admin-form"><h3>Inscrire un apprenant</h3><form id="gldTrainingEnrollForm"><div class="form-grid">'+
       '<div class="field"><label>Formation</label><select name="course_id" data-training-courses required></select></div>'+
       '<div class="field"><label>Apprenant</label><select name="learner_id" data-training-learners required></select></div>'+
       '<div class="field"><label>Date d’inscription</label><input name="enrolled_at" type="date"></div>'+
       '<div class="field" style="grid-column:1/-1"><label>Notes administratives</label><textarea name="administrative_notes"></textarea></div>'+
       '</div><div class="form-actions"><button type="submit">Enregistrer l’inscription</button></div><div class="form-feedback" aria-live="polite"></div></form></div>'+
       '<div class="admin-form"><h3>Mettre à jour le suivi d’une inscription</h3><form id="gldTrainingEnrollmentUpdate"><div class="form-grid">'+
       '<div class="field"><label>Apprenant</label><select id="gldUpdateLearner" data-training-learners required></select></div>'+
       '<div class="field"><label>Inscription</label><select id="gldUpdateEnrollment" name="enrollment_id" required><option value="">Choisir un apprenant</option></select></div>'+
       '<div class="field"><label>Statut</label><select name="status" required><option value="enrolled">Inscrit</option><option value="in_progress">En cours</option><option value="completed">Terminé</option><option value="withdrawn">Retiré</option></select></div>'+
       '<div class="field"><label>Date de fin (si terminée)</label><input name="completed_at" type="date"></div>'+
       '</div><div class="form-actions"><button type="submit">Mettre à jour</button></div><div class="form-feedback" aria-live="polite"></div></form></div>';
       await trainingCatalogOptions();
       bindTrainingForm('gldTrainingLearner',async p=>{await trainingJson('/api/v1/admin/training/learners',{method:'POST',body:JSON.stringify(p)});trainingLearners=null;});
       bindTrainingForm('gldTrainingEnrollForm',async p=>{const id=p.course_id;delete p.course_id;await trainingJson('/api/v1/admin/training/courses/'+id+'/enrollments',{method:'POST',body:JSON.stringify(p)});});
       document.getElementById('gldUpdateLearner').addEventListener('change',e=>fillTrainingEnrollments(e.currentTarget,'gldUpdateEnrollment').catch(err=>alert(err.message)));
       bindTrainingForm('gldTrainingEnrollmentUpdate',async p=>{const id=p.enrollment_id;delete p.enrollment_id;await trainingJson('/api/v1/admin/training/enrollments/'+id,{method:'PATCH',body:JSON.stringify(p)});});
     }else{
       host.innerHTML='<div class="admin-form"><h3>Enregistrer une présence</h3><form id="gldTrainingAttendance"><div class="form-grid">'+
       '<div class="field"><label>Formation</label><select id="gldAttendCourse" data-training-courses required></select></div>'+
       '<div class="field"><label>Séance</label><select name="session_id" id="gldAttendSession" required><option value="">Choisir une formation</option></select></div>'+
       '<div class="field"><label>Apprenant</label><select id="gldAttendLearner" data-training-learners required></select></div>'+
       '<div class="field"><label>Inscription</label><select name="course_enrollment_id" id="gldAttendEnrollment" required><option value="">Choisir un apprenant</option></select></div>'+
       '<div class="field"><label>Présence</label><select name="attendance_status" required><option value="present">Présent</option><option value="absent">Absent</option><option value="excused">Excusé</option><option value="late">En retard</option></select></div>'+
       '<div class="field"><label>Notes</label><input name="notes"></div>'+
       '</div><div class="form-actions"><button type="submit">Enregistrer la présence</button></div><div class="form-feedback" aria-live="polite"></div></form></div>'+
       '<div class="admin-form"><h3>Créer une évaluation</h3><form id="gldTrainingAssessment"><div class="form-grid">'+
       '<div class="field"><label>Formation</label><select name="course_id" data-training-courses required></select></div>'+
       '<div class="field"><label>Titre</label><input name="title" required maxlength="200"></div>'+
       '<div class="field"><label>Type</label><select name="assessment_type" required><option value="written">Écrite</option><option value="oral">Orale</option><option value="practical">Pratique</option><option value="participation">Participation</option></select></div>'+
       '<div class="field"><label>Note maximale</label><input name="maximum_score" type="number" min="0.01" step="0.01"></div>'+
       '<div class="field"><label>Date</label><input name="assessment_date" type="date"></div>'+
       '<div class="field" style="grid-column:1/-1"><label>Consignes</label><textarea name="instructions"></textarea></div>'+
       '</div><div class="form-actions"><button type="submit">Créer l’évaluation</button></div><div class="form-feedback" aria-live="polite"></div></form></div>'+
       '<div class="admin-form"><h3>Enregistrer un résultat</h3><form id="gldTrainingResult"><div class="form-grid">'+
       '<div class="field"><label>Formation</label><select id="gldResultCourse" data-training-courses required></select></div>'+
       '<div class="field"><label>Évaluation</label><select name="assessment_id" id="gldResultAssessment" required><option value="">Choisir une formation</option></select></div>'+
       '<div class="field"><label>Apprenant</label><select id="gldResultLearner" data-training-learners required></select></div>'+
       '<div class="field"><label>Inscription</label><select name="course_enrollment_id" id="gldResultEnrollment" required><option value="">Choisir un apprenant</option></select></div>'+
       '<div class="field"><label>Note obtenue</label><input name="score" type="number" min="0" step="0.01"></div>'+
       '<div class="field"><label>Résultat</label><select name="result_status" required><option value="evaluated">Évalué</option><option value="pending">En attente</option><option value="absent">Absent</option></select></div>'+
       '<div class="field" style="grid-column:1/-1"><label>Retour pédagogique</label><textarea name="feedback"></textarea></div>'+
       '</div><div class="form-actions"><button type="submit">Enregistrer le résultat</button></div><div class="form-feedback" aria-live="polite"></div></form></div>'+
       '<div class="admin-form"><h3>Délivrer une attestation</h3><form id="gldTrainingCertificate"><div class="form-grid">'+
       '<div class="field"><label>Apprenant</label><select id="gldCertificateLearner" data-training-learners required></select></div>'+
       '<div class="field"><label>Inscription terminée</label><select name="enrollment_id" id="gldCertificateEnrollment" required><option value="">Choisir un apprenant</option></select></div>'+
       '</div><div class="form-actions"><button type="submit">Délivrer l’attestation</button></div><div class="form-feedback" aria-live="polite"></div></form></div>';
       await trainingCatalogOptions();
       document.getElementById('gldAttendCourse').addEventListener('change',e=>fillTrainingCourseChildren(e.currentTarget,'gldAttendSession','sessions').catch(err=>alert(err.message)));
       document.getElementById('gldAttendLearner').addEventListener('change',e=>fillTrainingEnrollments(e.currentTarget,'gldAttendEnrollment').catch(err=>alert(err.message)));
       document.getElementById('gldResultCourse').addEventListener('change',e=>fillTrainingCourseChildren(e.currentTarget,'gldResultAssessment','assessments').catch(err=>alert(err.message)));
       document.getElementById('gldResultLearner').addEventListener('change',e=>fillTrainingEnrollments(e.currentTarget,'gldResultEnrollment').catch(err=>alert(err.message)));
       document.getElementById('gldCertificateLearner').addEventListener('change',e=>fillTrainingEnrollments(e.currentTarget,'gldCertificateEnrollment').catch(err=>alert(err.message)));
       bindTrainingForm('gldTrainingAttendance',async p=>{const id=p.session_id;delete p.session_id;await trainingJson('/api/v1/admin/training/sessions/'+id+'/attendance',{method:'POST',body:JSON.stringify(p)});});
       bindTrainingForm('gldTrainingAssessment',async p=>{const id=p.course_id;delete p.course_id;await trainingJson('/api/v1/admin/training/courses/'+id+'/assessments',{method:'POST',body:JSON.stringify(p)});});
       bindTrainingForm('gldTrainingResult',async p=>{const id=p.assessment_id;delete p.assessment_id;await trainingJson('/api/v1/admin/training/assessments/'+id+'/results',{method:'POST',body:JSON.stringify(p)});});
       bindTrainingForm('gldTrainingCertificate',async p=>{await trainingJson('/api/v1/admin/training/enrollments/'+p.enrollment_id+'/certificate',{method:'POST',body:JSON.stringify({})});});
     }
   }
 }
"""
source = source.replace(marker, workspace + "\n" + marker, 1)

# Validate the complete inline dashboard JavaScript after insertion.
scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one inline dashboard script, found {len(scripts)}.")
tmp = Path("/tmp/gld-training-dashboard.js")
tmp.write_text(scripts[0], encoding="utf-8")
import subprocess
subprocess.run(["node", "--check", str(tmp)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD training administration now includes a media manager tab; dashboard JavaScript syntax is valid.")
