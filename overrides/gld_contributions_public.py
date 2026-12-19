from pathlib import Path

root = Path('/src/app')
web = root / 'routes/web.php'
source = web.read_text(encoding='utf-8')
route = "Route::view('/contribuer', 'gld-contributions')->name('gld.contributions');"
if route not in source:
    web.write_text(source.rstrip() + "\n\n" + route + "\n", encoding='utf-8')

view = root / 'resources/views/gld-contributions.blade.php'
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Participer à God's Life Demonstration : proposer son temps, ses compétences et son engagement pour la mission GLD.">
<meta name="theme-color" content="#102b55"><title>Participer à GLD</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#172334;--muted:#667085;--paper:#f4f6fa;--line:#e3e9f2}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{width:min(1080px,calc(100% - 36px));margin:auto}header{background:var(--navy);color:#fff;border-bottom:4px solid var(--gold)}
.top{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:15px 0}.brand{color:#fff;text-decoration:none;font-weight:850;letter-spacing:.08em}.brand small{display:block;color:#d7e4f5;font-size:.68rem}
nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:#fff;text-decoration:none}.hero{background:linear-gradient(120deg,var(--navy),var(--blue));color:#fff;padding:48px 0}
.eyebrow{font-size:.78rem;letter-spacing:.18em;color:#f5d889;font-weight:800}.hero h1{font-size:clamp(2.3rem,6vw,3.8rem);line-height:1.1;max-width:780px;margin:12px 0}.hero p{max-width:740px;color:#e4edfa}
main{padding:32px 0 64px}.layout{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(260px,.7fr);gap:20px;align-items:start}
.participation-paths{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:22px}.participation-choice{background:#fff;border:1px solid var(--line);border-radius:13px;padding:19px}.participation-choice h2{color:var(--navy);font-size:1.12rem;margin:0 0 8px}.participation-choice p{color:var(--muted);font-size:.93rem;min-height:76px}.participation-choice a{display:inline-block;color:var(--blue);font-weight:800;text-decoration:none}.participation-choice a:hover{text-decoration:underline}
.panel{background:#fff;border:1px solid var(--line);border-radius:15px;padding:24px;min-width:0}.panel h2,.panel h3{color:var(--navy);margin-top:0}
.intro{color:var(--muted)}.areas{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:18px 0}.area{background:#f7f9fc;border:1px solid var(--line);border-radius:10px;padding:12px}.area b{display:block;color:var(--navy)}
.field{margin:15px 0}.field label{display:block;font-weight:750;margin-bottom:6px;color:#344054}.field input,.field select,.field textarea{width:100%;padding:12px;border:1px solid #cfd7e3;border-radius:9px;font:inherit;background:#fff;color:var(--ink)}.field textarea{min-height:110px;resize:vertical}
.check{display:flex;gap:10px;align-items:flex-start;font-size:.92rem}.check input{width:auto;margin-top:6px}.submit{width:100%;border:0;border-radius:9px;padding:14px;background:var(--blue);color:#fff;font:inherit;font-weight:850;cursor:pointer}.submit:disabled{opacity:.65;cursor:wait}
.small{font-size:.86rem;color:var(--muted)}.result{display:none;margin-top:18px;padding:16px;border-radius:10px;background:#edf8f1;border:1px solid #b7e0c5;color:#14532d;overflow-wrap:anywhere}.result.error{background:#fff1f0;border-color:#f3b8b3;color:#9b1c1c}.waiting-panel{display:none;margin:14px 0;padding:16px;border:1px solid #c9d9ee;border-left:5px solid var(--blue);border-radius:10px;background:#f2f7fd;color:var(--navy)}.waiting-panel p{margin:6px 0;color:#475467}.waiting-panel.received{border-color:#b7e0c5;border-left-color:#23834b;background:#edf8f1;color:#14532d}
aside li{margin:10px 0}.side-note{background:#f7f9fc;border-radius:10px;padding:14px;margin-top:16px}.side-note strong{color:var(--navy)}
footer{background:#0b1f3d;color:#d8e3f2;padding:22px 0;font-size:.9rem}footer a{color:#fff}
.hp{position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden}
@media(max-width:760px){.top{align-items:flex-start;flex-direction:column}.layout{grid-template-columns:1fr}.participation-paths{grid-template-columns:1fr}.participation-choice p{min-height:0}.areas{grid-template-columns:1fr}.hero{padding:40px 0}}
</style>
</head>
<body>
<header><div class="wrap top"><a class="brand" href="/">GOD'S LIFE DEMONSTRATION<small>ANNONCE • TRANSFORMATION • MISSION</small></a><nav aria-label="Navigation principale"><a href="/">Accueil</a><a href="/portail">Portail GLD</a><a href="/a-propos">À propos</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">ANNONCE • TRANSFORMATION • MISSION</div><h1>Ensemble, faisons avancer la mission.</h1><p>La contribution à GLD commence par une volonté de servir, une idée, une compétence ou un engagement concret. Présentez-nous votre proposition : l’équipe GLD l’examinera et vous répondra.</p></div></section>
<main class="wrap">
<section class="participation-paths" aria-label="Façons de participer à GLD">
<div class="participation-choice"><h2>1. Envoyer ma proposition</h2><p>Partagez une idée, un projet, vos compétences ou votre volonté de servir dans une mission GLD.</p><a href="#proposer">Envoyer ma proposition →</a></div>
<div class="participation-choice"><h2>2. Envoyer ma contribution</h2><p>Soutenez financièrement les missions et projets GLD. Les applications de transfert et les moyens disponibles sont regroupés dans cette rubrique.</p><a href="#envoyer-contribution">Envoyer ma contribution →</a></div>
<div class="participation-choice"><h2>3. Participer aux activités et aux missions</h2><p>Découvrez comment vous engager, mettre vos compétences au service de GLD et rejoindre ses activités.</p><a href="#engagement">Découvrir comment participer →</a></div>
</section>
<div class="layout">
<section class="panel" id="proposer"><h2>Écrire un message privé à la Direction GLD</h2><p class="intro">Cet espace ouvre un échange privé avec l’équipe GLD. Écrivez votre premier message : dès son envoi, votre conversation s’ouvrira ici automatiquement. Pour une demande Airtel Money, les coordonnées de réception vous seront communiquées dans cet échange, jamais sur la page publique.</p>
<div class="areas">
<div class="area"><b>Missions</b><span class="small">Évangélisation, enseignement biblique et accompagnement.</span></div>
<div class="area"><b>Projets</b><span class="small">Initiatives locales, développement et réalisation de projets.</span></div>
<div class="area"><b>Formations</b><span class="small">Enseignement, mentorat et partage de compétences.</span></div>
<div class="area"><b>Services et compétences</b><span class="small">Communication, numérique, administration et expertise.</span></div>
</div>
<form id="gldContributionForm">
<div class="field"><label for="full_name">Nom complet *</label><input id="full_name" name="full_name" maxlength="160" autocomplete="name" required></div>
<div class="field"><label for="email">Adresse e-mail</label><input id="email" name="email" type="email" maxlength="190" autocomplete="email" placeholder="nom@exemple.org"></div>
<div class="field"><label for="phone">Téléphone / WhatsApp</label><input id="phone" name="phone" maxlength="40" autocomplete="tel" placeholder="+ indicatif pays"></div>
<p class="small">Indiquez au moins une coordonnée : adresse e-mail ou téléphone.</p>
<div class="field"><label for="country_name">Pays / lieu</label><input id="country_name" name="country_name" maxlength="120" autocomplete="country-name" placeholder="Votre pays ou région"></div>
<div class="field"><label for="request_type">Domaine de participation *</label><select id="request_type" name="request_type" required><option value="participation">Participation générale</option><option value="missionary_collaboration">Collaboration aux missions</option><option value="project">Participation à un projet</option><option value="training">Formation / mentorat</option><option value="partnership">Partenariat institutionnel</option><option value="other">Autre proposition</option></select></div>
<div class="field"><label for="subject">Objet de votre proposition *</label><input id="subject" name="subject" maxlength="180" required placeholder="Ex. : Appui à une mission locale"></div>
<div class="field"><label for="proposed_contribution">Comment souhaitez-vous contribuer ?</label><textarea id="proposed_contribution" name="proposed_contribution" maxlength="5000" placeholder="Décrivez votre idée, votre proposition ou le service que vous souhaitez offrir."></textarea></div>
<div class="field"><label for="skills">Compétences / expérience (facultatif)</label><textarea id="skills" name="skills" maxlength="5000" placeholder="Compétences, expérience, langues, domaines d’expertise…"></textarea></div>
<div class="field"><label for="availability">Disponibilité (facultatif)</label><select id="availability" name="availability"><option value="">À préciser lors de l’échange</option><option value="Ponctuelle">Ponctuelle</option><option value="Quelques heures par semaine">Quelques heures par semaine</option><option value="Régulière">Régulière</option><option value="À distance">À distance</option><option value="Sur place">Sur place</option></select></div>
<div class="field"><label for="message">Message complémentaire *</label><textarea id="message" name="message" minlength="10" maxlength="10000" required placeholder="Présentez brièvement votre motivation et les détails utiles."></textarea></div>
<div class="hp" aria-hidden="true"><label for="website">Ne pas remplir</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>
<input type="hidden" name="preferred_language" value="fr">
<div class="field"><label class="check"><input type="checkbox" name="privacy_consent" value="1" required><span>J’accepte que les informations fournies soient utilisées par l’équipe GLD uniquement pour examiner cette proposition et me recontacter à ce sujet. *</span></label></div>
<button class="submit" id="submitButton" type="submit">Envoyer à la Direction et ouvrir mon échange privé</button>
<p class="small">Les champs marqués d’un astérisque sont obligatoires. N’envoyez pas d’informations sensibles.</p>
<div class="result" id="formResult" role="status" aria-live="polite"></div>
</form>
</section>
<aside class="panel"><h3>Comment cela fonctionne</h3><ol><li>Vous envoyez votre proposition de participation.</li><li>L’équipe GLD la reçoit dans le tableau de bord, rubrique « Contacts / demandes ».</li><li>Elle examine votre proposition et peut vous demander des précisions.</li><li>Vous recevez une référence et un code privé pour suivre l’échange.</li></ol>
<div class="side-note"><strong>Un engagement concret</strong><p class="small">Cette page sert à présenter votre proposition et à organiser un échange avec l’équipe GLD.</p></div>
<div class="side-note"><strong>ANNONCE • TRANSFORMATION • MISSION</strong><p class="small">LIGHT ALWAYS OVERCOMES.</p></div>
</aside>
<section class="panel" id="resumeConversation" style="margin-top:22px">
<h2>Suivre un échange avec GLD</h2>
<p class="intro">Utilisez la référence et le code privé reçus après l’envoi de votre proposition. Votre code reste confidentiel.</p>
<form id="resumeForm">
<div class="field"><label for="resumeReference">Référence GLD</label><input id="resumeReference" name="reference" required maxlength="20" placeholder="GLD-0000001"></div>
<div class="field"><label for="resumeToken">Code privé de suivi</label><input id="resumeToken" name="token" type="password" required maxlength="100" autocomplete="off"></div>
<button class="submit" id="resumeButton" type="submit">Consulter mes échanges</button>
</form>
<div id="conversationArea" style="display:none;margin-top:18px">
<h3 id="conversationHeading">Conversation</h3>
<div id="conversationMessages" aria-live="polite"></div>
<div id="directionWaiting" class="waiting-panel" role="status" aria-live="polite"><strong>Votre message a été transmis à la Direction GLD.</strong><p>Nous attendons sa réponse. Gardez cette page ouverte : les nouveaux messages seront recherchés automatiquement.</p><span id="waitingLastCheck" class="small">Vérification automatique toutes les 15 secondes.</span></div>
<form id="visitorReplyForm">
<div class="field"><label for="visitorReply">Votre message à GLD</label><textarea id="visitorReply" name="message" required maxlength="5000" placeholder="Écrivez votre message…"></textarea></div>
<button class="submit" id="visitorReplyButton" type="submit">Envoyer le message</button>
</form>
</div>
<div class="result error" id="conversationError" role="alert" style="display:none"></div>
<p class="small">Pour votre sécurité, le code privé n’est pas enregistré dans le navigateur. La conversation est accessible pendant 90 jours après sa dernière activité.</p>
</section>
</div></main>
<footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES</div></footer>
<script>
(function(){
 const form=document.getElementById('gldContributionForm'),button=document.getElementById('submitButton'),result=document.getElementById('formResult');
 const params=new URLSearchParams(window.location.search);
 function prepareAirtelContact(){
  const type=document.getElementById('request_type'),subject=document.getElementById('subject'),msg=document.getElementById('message');
  if(type)type.value='other';
  if(subject)subject.value='Demande privée de coordonnées pour transfert Airtel Money RDC';
  if(msg)msg.value='Bonjour Direction GLD, je souhaite contribuer par un transfert international vers Airtel Money en RDC. Merci de me communiquer en privé le nom exact du bénéficiaire, le numéro Airtel Money et les instructions à suivre. Je vérifierai ensuite la disponibilité du service dans mon application avant tout envoi.';
 }
 document.getElementById('airtelDirectionLink')?.addEventListener('click',prepareAirtelContact);
 if(params.get('intent')==='airtel')prepareAirtelContact();
 function revealParticipationSection(id){
  const section=document.getElementById(id);
  if(section){section.hidden=false;section.style.display='block';section.style.visibility='visible';section.style.opacity='1';}
 }
 revealParticipationSection('proposer');
 revealParticipationSection('resumeConversation');
 if(params.get('intent')==='airtel'){
  const privateSection=document.getElementById('proposer');
  if(privateSection){privateSection.hidden=false;privateSection.style.display='block';privateSection.style.visibility='visible';privateSection.style.opacity='1';privateSection.scrollIntoView({behavior:'auto',block:'start'});}
  const privateHeading=privateSection?.querySelector('h2');
  if(privateHeading){privateHeading.setAttribute('tabindex','-1');privateHeading.focus({preventScroll:true});}
 }
 document.getElementById('year').textContent=new Date().getFullYear();
 function message(text,isError){result.style.display='block';result.className='result'+(isError?' error':'');result.textContent=text;}
 form.addEventListener('submit',async function(event){
  event.preventDefault();button.disabled=true;button.textContent='Envoi en cours…';result.style.display='none';
  const payload=Object.fromEntries(new FormData(form).entries());
  payload.privacy_consent=!!form.elements.privacy_consent.checked;
  try{
   const response=await fetch('/api/v1/public/contact-requests',{method:'POST',headers:{'Accept':'application/json','Content-Type':'application/json'},body:JSON.stringify(payload)});
   const data=await response.json().catch(()=>({}));
   if(!response.ok){const errors=Object.values(data.errors||{}).flat().join(' ');throw new Error(errors||data.message||'Impossible d’envoyer votre proposition. Réessayez.');}
   result.style.display='block';result.className='result';
   result.innerHTML='';
   const title=document.createElement('strong');title.textContent='Votre proposition a bien été envoyée.';
   const ref=document.createElement('p');ref.textContent='Référence : '+(data.reference||'GLD');
   const code=document.createElement('p');code.textContent='Code privé de suivi : '+(data.conversation_token||'');
   const note=document.createElement('p');note.textContent='Conservez cette référence et ce code en lieu sûr. Le code privé permet de poursuivre les échanges avec GLD. Il ne sera plus affiché après fermeture de cette page.';
   result.append(title,ref,code,note);form.reset();button.textContent='Message envoyé';
   if(data.reference && data.conversation_token){resumeForm.elements.reference.value=data.reference;resumeForm.elements.token.value=data.conversation_token;try{await fetchConversation();conversationArea.scrollIntoView({behavior:'smooth',block:'start'});}catch(chatError){showConversationError('Votre message est bien transmis à GLD. Pour ouvrir le fil privé, utilisez la référence et le code affichés ci-dessus. '+chatError.message);}}
  }catch(error){message(error.message,true);button.disabled=false;button.textContent='Réessayer l’envoi';}
 });
 const resumeForm=document.getElementById('resumeForm'),conversationArea=document.getElementById('conversationArea'),conversationMessages=document.getElementById('conversationMessages'),conversationError=document.getElementById('conversationError'),visitorReplyForm=document.getElementById('visitorReplyForm');
 let activeConversation=null,pollTimer=null,pollInProgress=false;
 function showConversationError(text){conversationError.style.display='block';conversationError.textContent=text;}
 function renderConversation(data){
  conversationArea.style.display='block';conversationError.style.display='none';
  document.getElementById('conversationHeading').textContent='Conversation '+data.reference+' · '+data.status;
  conversationMessages.replaceChildren();
  (data.messages||[]).forEach(item=>{
   const article=document.createElement('article');article.className='area';article.style.margin='10px 0';
   const author=document.createElement('strong');author.textContent=item.author_type==='staff'?'Équipe GLD':'Vous';
   const date=document.createElement('p');date.className='small';date.textContent=item.sent_at||item.created_at||'';
   const body=document.createElement('p');body.textContent=item.message||'';
   article.append(author,date,body);conversationMessages.append(article);
  });
  const closed=['closed','rejected'].includes(data.status);
  const hasDirectionReply=(data.messages||[]).some(item=>item.author_type==='staff');
  const waiting=document.getElementById('directionWaiting');
  if(waiting){waiting.style.display='block';waiting.classList.toggle('received',hasDirectionReply||closed);waiting.querySelector('strong').textContent=closed?'Cette conversation est clôturée.':(hasDirectionReply?'La Direction GLD a répondu.':'Votre message a été transmis à la Direction GLD.');waiting.querySelector('p').textContent=closed?'Vous pouvez consulter les messages précédents.':(hasDirectionReply?'La réponse de la Direction apparaît dans cette conversation. Vous pouvez poursuivre l’échange ci-dessous.':'Nous attendons sa réponse. Les nouveaux messages sont recherchés automatiquement toutes les 15 secondes.');}
  visitorReplyForm.style.display=closed?'none':'block';
  if(closed){const note=document.createElement('p');note.className='small';note.textContent='Cette conversation est clôturée. Contactez GLD si vous souhaitez demander sa réouverture.';conversationMessages.append(note);}
 }
 function startConversationPolling(){
  if(pollTimer)clearInterval(pollTimer);
  pollTimer=setInterval(async()=>{
   if(!activeConversation||pollInProgress||document.hidden)return;
   pollInProgress=true;
   try{await fetchConversation();}catch(error){const lastCheck=document.getElementById('waitingLastCheck');if(lastCheck)lastCheck.textContent='Connexion momentanément indisponible. Nouvelle tentative automatique dans 15 secondes.';}
   finally{pollInProgress=false;}
  },15000);
 }
 async function fetchConversation(){
  const reference=resumeForm.elements.reference.value.trim().toUpperCase();
  const match=reference.match(/^GLD-(\d{7})$/);
  if(!match)throw new Error('Vérifiez le format de la référence (ex. GLD-0000001).');
  const token=resumeForm.elements.token.value.trim();
  if(!token)throw new Error('Saisissez votre code privé.');
  const response=await fetch('/api/v1/public/contact-requests/'+Number(match[1])+'/messages',{headers:{Accept:'application/json','X-GLD-Conversation-Token':token}});
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.message||'Impossible de retrouver cette conversation.');
  activeConversation={id:Number(match[1]),token};
  renderConversation(data);
  const lastCheck=document.getElementById('waitingLastCheck');if(lastCheck)lastCheck.textContent='Dernière vérification : '+new Date().toLocaleTimeString('fr-FR');
  if(!pollTimer)startConversationPolling();
 }
 resumeForm.addEventListener('submit',async event=>{
  event.preventDefault();const button=document.getElementById('resumeButton');button.disabled=true;button.textContent='Vérification…';
  try{await fetchConversation();}catch(error){conversationArea.style.display='none';showConversationError(error.message);}
  finally{button.disabled=false;button.textContent='Consulter mes échanges';}
 });
 visitorReplyForm.addEventListener('submit',async event=>{
  event.preventDefault();if(!activeConversation)return;
  const button=document.getElementById('visitorReplyButton'),message=visitorReplyForm.elements.message.value.trim();if(!message)return;
  button.disabled=true;button.textContent='Envoi…';
  try{
   const response=await fetch('/api/v1/public/contact-requests/'+activeConversation.id+'/messages',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json','X-GLD-Conversation-Token':activeConversation.token},body:JSON.stringify({message})});
   const data=await response.json().catch(()=>({}));
   if(!response.ok)throw new Error(data.message||'Votre message n’a pas pu être envoyé.');
   visitorReplyForm.reset();await fetchConversation();
  }catch(error){showConversationError(error.message);}
  finally{button.disabled=false;button.textContent='Envoyer le message';}
 });
})();
</script>
</body></html>
""", encoding='utf-8')
# Keep every participation path on the same page. Transfer applications are part of financial contribution.
participation_view = view.read_text(encoding='utf-8')
financial_section = """
<section class="panel" id="envoyer-contribution" style="margin:22px 0">
<h2>Envoyer ma contribution</h2>
<p class="intro">Vous souhaitez soutenir la mission GLD par un transfert international ? Consultez les applications ci-dessous et écrivez à la Direction pour recevoir en privé les coordonnées exactes du portefeuille Airtel Money en RDC.</p>
<div class="areas">
<div class="area"><b>WorldRemit</b><span class="small">Vérifiez si le paiement vers Airtel Money RDC est disponible depuis votre pays.</span><p><a href="https://www.worldremit.com/fr/congo-drc/mobile-money" target="_blank" rel="noopener noreferrer">Ouvrir WorldRemit →</a></p></div>
<div class="area"><b>Taptap Send</b><span class="small">Vérifiez dans l'application si Airtel Money RDC est proposé pour votre pays d'envoi.</span><p><a href="https://www.taptapsend.com/" target="_blank" rel="noopener noreferrer">Ouvrir Taptap Send →</a></p></div>
<div class="area"><b>MoneyGram</b><span class="small">Vérifiez la disponibilité de la livraison vers un portefeuille mobile Airtel Money en RDC.</span><p><a href="https://www.moneygram.com/" target="_blank" rel="noopener noreferrer">Ouvrir MoneyGram →</a></p></div>
</div>
<div class="side-note"><strong>Avant tout transfert : contactez la Direction GLD.</strong><p class="small">Le nom du bénéficiaire et le numéro Airtel Money ne sont jamais publiés sur le site. La Direction vous les communiquera dans votre échange privé. Sans le numéro exact, l'application ne peut pas adresser le transfert au portefeuille.</p><a class="submit" id="airtelDirectionLink" href="/contribuer?intent=airtel#proposer" style="display:block;text-align:center;text-decoration:none;margin-top:12px">Écrire à la Direction GLD en un clic →</a></div>
<div class="side-note"><strong>À savoir</strong><p class="small">La disponibilité dépend du pays d'envoi, du partenaire et de ses conditions. Vérifiez les frais, le taux et le bénéficiaire avant de confirmer. Ce parcours concerne un transfert vers un portefeuille Airtel Money personnel communiqué en privé ; il ne constitue pas un reçu institutionnel ou fiscal GLD. Les contributions institutionnelles restent séparées.</p></div>
</section>
<section class="panel" id="engagement" style="margin:22px 0">
<h2>Participer aux activités et aux missions</h2>
<p class="intro">Vous pouvez proposer votre temps, vos compétences ou votre expérience pour contribuer aux activités de GLD.</p>
<div class="areas">
<div class="area"><b>Missions</b><span class="small">Évangélisation, enseignement biblique et accompagnement.</span></div>
<div class="area"><b>Projets et activités</b><span class="small">Initiatives locales, collaboration et réalisation de projets.</span></div>
<div class="area"><b>Formation et mentorat</b><span class="small">Transmettre des connaissances et accompagner d'autres personnes.</span></div>
<div class="area"><b>Compétences et services</b><span class="small">Communication, numérique, administration et expertise.</span></div>
</div>
<a href="#proposer" style="color:#1e5aa8;font-weight:800;text-decoration:none">Présenter ma proposition →</a>
</section>
"""
if "</main>" not in participation_view:
    raise SystemExit("GLD participation page closing main element not found.")
participation_view = participation_view.replace("</main>", financial_section + "</main>", 1)
view.write_text(participation_view, encoding='utf-8')

# Add the participation route to the existing public portal navigation and application grid.
portal = root / 'resources/views/gld-portal.blade.php'
if portal.exists():
    p = portal.read_text(encoding='utf-8')
    nav_link = '<a href="/contribuer">Participer</a>'
    if 'href="/contribuer"' not in p:
        p = p.replace('</nav>', nav_link + '</nav>', 1)
    card = """<article class="app"><div class="ico">♡</div><h3>Participer à GLD</h3><p>Proposer votre temps, vos compétences ou votre engagement pour les missions et projets GLD.</p><div class="meta">Participation · Engagement et service</div><a class="btn" href="/contribuer">Exprimer mon intérêt</a></article>"""
    if 'href="/contribuer">Exprimer mon intérêt</a>' not in p:
        anchor = '</div></section><section><h2 class="section-title">Autres applications publiées</h2>'
        if anchor in p:
            p = p.replace(anchor, card + '</div></section><section><h2 class="section-title">Autres applications publiées</h2>', 1)
        else:
            raise SystemExit('GLD portal application-grid insertion anchor missing.')
    portal.write_text(p, encoding='utf-8')
print('GLD participation page and public portal entry installed; no payment or financial records.')
