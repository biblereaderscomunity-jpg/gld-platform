from pathlib import Path

view = Path("/src/app/resources/views/gld-contributions.blade.php")
if not view.is_file():
    raise SystemExit("GLD participation view is missing; refusing to continue.")
source = view.read_text(encoding="utf-8")

# Replace in-page jumps with dedicated, shareable participation interfaces.
source = source.replace('href="#proposer">Envoyer ma proposition', 'href="/contribuer?section=proposal">Ouvrir cette rubrique')
source = source.replace('href="#envoyer-contribution">Envoyer ma contribution', 'href="/contribuer?section=contribution">Ouvrir cette rubrique')
source = source.replace('href="#engagement">Découvrir comment participer', 'href="/contribuer?section=engagement">Ouvrir cette rubrique')
source = source.replace('<h2>Exprimer votre intérêt</h2>', '<a class="gld-back" href="/contribuer">← Retour à Participer</a><h2>Envoyer ma proposition</h2>')
source = source.replace('<h2>Envoyer ma contribution</h2>', '<a class="gld-back" href="/contribuer">← Retour à Participer</a><h2>Envoyer ma contribution</h2>')
source = source.replace('<h2>Participer aux activités et aux missions</h2>', '<a class="gld-back" href="/contribuer">← Retour à Participer</a><h2>Participer aux activités et aux missions</h2>')
source = source.replace(
    '<a href="#proposer" style="color:#1e5aa8;font-weight:800;text-decoration:none">Présenter ma proposition →</a>',
    '<a href="/contribuer?section=proposal" style="color:#1e5aa8;font-weight:800;text-decoration:none">Présenter ma proposition →</a>'
)

source = source.replace(
    'Les applications et prestataires autorisés seront présentés ici selon le pays concerné.',
    'Aucune application de transfert n’est actuellement validée et activée par GLD. Seules les applications dont la licence, le pays de service, le contrat et le parcours de paiement auront été vérifiés seront publiées ici.'
)
source = source.replace(
    'Les devises, frais, taux, délais et instructions seront clairement indiqués avant toute contribution.',
    'Aucun moyen de paiement n’est ouvert à ce jour. Les devises, frais, taux, délais et instructions ne seront publiés qu’après vérification officielle.'
)

style = r"""
/* GLD_PARTICIPATION_PROFESSIONAL_PAGES_V1 */
body{background:#f3f6fb;line-height:1.65}
.hero{padding:58px 0 54px;background:radial-gradient(ellipse at 85% 20%,rgba(255,255,255,.13),transparent 38%),linear-gradient(118deg,#0b2041,#1d559d)}
.hero h1{max-width:820px;letter-spacing:-.035em}
main.wrap{padding-top:34px;padding-bottom:72px}
.participation-paths{gap:18px}
.participation-choice{padding:25px 23px;border-radius:16px;box-shadow:0 8px 26px rgba(16,43,85,.055);transition:transform .18s ease,box-shadow .18s ease}
.participation-choice:hover{transform:translateY(-3px);box-shadow:0 14px 32px rgba(16,43,85,.11)}
.participation-choice h2{font-size:1.18rem;line-height:1.35}
.participation-choice p{min-height:92px;line-height:1.6}
.participation-choice a{display:inline-flex;align-items:center;min-height:44px;padding:0 15px;border-radius:9px;background:#edf3fc;color:#174a8c}
.panel{border:1px solid #e2e8f1;border-radius:17px;padding:clamp(20px,4vw,34px);box-shadow:0 10px 30px rgba(16,43,85,.055)}
.panel h2{font-size:clamp(1.55rem,3vw,2rem);letter-spacing:-.025em}
.intro{font-size:1.02rem;line-height:1.7}
.field input,.field select,.field textarea{border-color:#cbd5e1;border-radius:10px;min-height:48px}
.field textarea{min-height:130px}
.submit{min-height:52px;border-radius:10px;background:linear-gradient(110deg,#174a8c,#2867b4);box-shadow:0 5px 14px rgba(30,90,168,.18)}
.gld-back{display:inline-flex;align-items:center;min-height:42px;margin:0 0 18px;padding:7px 13px;border:1px solid #d7e1ef;border-radius:9px;color:#174a8c;background:#f7faff;text-decoration:none;font-weight:750}
.gld-back:hover{background:#edf3fc}
.gld-status{margin:20px 0;padding:22px;border:1px solid #e6d8ae;border-left:5px solid #c59b3c;border-radius:13px;background:#fffaf0}
.gld-status strong{display:block;color:#5f4614;font-size:1.05rem;margin-bottom:6px}
.gld-status p{margin:0;color:#695b3e}
.layout{display:block}
#proposer,#resumeConversation,#envoyer-contribution,#engagement{max-width:860px;margin:0 auto 22px}
#resumeConversation{margin-top:22px!important}
footer{margin-top:30px}
@media(max-width:760px){.participation-paths{grid-template-columns:1fr}.participation-choice p{min-height:0}.hero{padding:42px 0}.panel{padding:21px}}
"""
if "</style>" not in source:
    raise SystemExit("GLD participation stylesheet anchor not found.")
source = source.replace("</style>", style + "\n</style>", 1)

router = r"""
<script id="gld-participation-page-router">
(function(){
  const requested=new URLSearchParams(window.location.search).get('section');
  const allowed=['proposal','contribution','engagement'];
  const page=allowed.includes(requested)?requested:'home';
  const main=document.querySelector('main.wrap');
  if(!main)return;
  const cards=main.querySelector('.participation-paths');
  const proposer=document.getElementById('proposer');
  const aside=main.querySelector('.layout > aside');
  const follow=document.getElementById('resumeConversation');
  const contribution=document.getElementById('envoyer-contribution');
  const engagement=document.getElementById('engagement');
  const title=document.querySelector('.hero h1');
  const description=document.querySelector('.hero p');
  const copy={
    home:['Ensemble, faisons avancer la mission.','Choisissez simplement la manière dont vous souhaitez participer à la mission GLD.'],
    proposal:['Envoyer ma proposition','Présentez votre idée, vos compétences ou votre disponibilité. L’équipe GLD examinera votre proposition et pourra vous recontacter.'],
    contribution:['Envoyer ma contribution','Consultez les informations officielles avant tout versement. Aucun paiement ne peut être effectué par cette page actuellement.'],
    engagement:['Participer aux activités et aux missions','Découvrez les domaines dans lesquels vous pouvez servir et prendre part aux activités de GLD.']
  };
  if(title)title.textContent=copy[page][0];
  if(description)description.textContent=copy[page][1];
  if(cards)cards.hidden=page!=='home';
  if(proposer)proposer.hidden=page!=='proposal';
  if(aside)aside.hidden=true;
  if(follow)follow.hidden=page!=='proposal';
  if(contribution)contribution.hidden=page!=='contribution';
  if(engagement)engagement.hidden=page!=='engagement';
  if(page!=='home')document.title=copy[page][0]+' — Participer à GLD';
})();
</script>
"""
if "</body>" not in source:
    raise SystemExit("GLD participation body anchor not found.")
source = source.replace("</body>", router + "\n</body>", 1)
view.write_text(source, encoding="utf-8")
print("GLD participation pages separated with dedicated URLs and return links; no payment provider was invented.")
