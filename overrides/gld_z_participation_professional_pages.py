from pathlib import Path

view = Path("/src/app/resources/views/gld-contributions.blade.php")
if not view.is_file():
    raise SystemExit("GLD participation view is missing; refusing to continue.")
source = view.read_text(encoding="utf-8")

# Replace in-page jumps with dedicated, shareable participation interfaces.
source = source.replace('href="#proposer">Envoyer ma proposition', 'href="#proposer">Envoyer ma proposition')
source = source.replace('href="#envoyer-contribution">Envoyer ma contribution', 'href="#envoyer-contribution">Envoyer ma contribution')
source = source.replace('href="#engagement">Découvrir comment participer', 'href="#engagement">Participer aux activités et aux missions')
source = source.replace('<h2>Exprimer votre intérêt</h2>', '<h2>Envoyer ma proposition</h2>')
source = source.replace('<h2>Envoyer ma contribution</h2>', '<h2>Envoyer ma contribution</h2>')
source = source.replace('<h2>Participer aux activités et aux missions</h2>', '<h2>Participer aux activités et aux missions</h2>')
source = source.replace(
    '<a href="#proposer" style="color:#1e5aa8;font-weight:800;text-decoration:none">Présenter ma proposition →</a>',
    '<a href="#proposer" style="color:#1e5aa8;font-weight:800;text-decoration:none">Présenter ma proposition →</a>'
)

application_catalog = """Aucune application de transfert n’est actuellement validée ni activée pour recevoir des contributions GLD. Le catalogue ci-dessous est informatif : la disponibilité dépend du pays réel d’envoi, du pays de réception et des conditions du prestataire. Aucun paiement ne peut être initié depuis cette page.
<div class="gld-app-catalog" aria-label="Applications et partenaires de transfert recensés">
  <h3>Applications recensées selon le pays</h3>
  <p class="gld-app-catalog-note">Partenaires annoncés pour la réception en RDC sur Orange Money — disponibilité et éligibilité à confirmer directement auprès du prestataire :</p>
  <div class="gld-app-country"><strong>Belgique</strong><span>Belmoney · Remitly · Ria · WorldRemit</span></div>
  <div class="gld-app-country"><strong>Royaume-Uni</strong><span>Mukuru · Taptap Send · Paysend · Remitly · Ria · WorldRemit</span></div>
  <div class="gld-app-country"><strong>France, Allemagne, Autriche, Espagne, Finlande, Irlande, Italie et Pays-Bas</strong><span>Remitly · WorldRemit · Ria (selon le pays)</span></div>
  <div class="gld-app-country"><strong>Canada</strong><span>iCash · Save Money Transfer · Remitly · WorldRemit · Ria</span></div>
  <div class="gld-app-country"><strong>États-Unis</strong><span>MoneyGram · Remitly · WorldRemit · Ria</span></div>
  <div class="gld-app-country"><strong>Afrique du Sud</strong><span>Ria · MoneyGram · Love Money Transfer · Mukuru et partenaires locaux annoncés</span></div>
  <div class="gld-app-country"><strong>Autres pays recensés</strong><span>Suisse, pays nordiques, Australie, Corée du Sud, Israël et plusieurs pays d’Afrique — partenaires à confirmer individuellement.</span></div>
  <h3>Réseaux de réception annoncés depuis la RDC</h3>
  <p class="gld-app-catalog-note">Orange Money RDC publie également des destinations partenaires, notamment Malawi, Zambie, Tanzanie, Ouganda, Rwanda, Cameroun, Kenya, Ghana, Nigeria et plusieurs autres pays. Cela ne garantit pas qu’un service soit disponible pour chaque utilisateur ou chaque opérateur.</p>
  <div class="gld-app-status"><strong>Statut GLD : vérification requise — aucun prestataire activé.</strong><span>Les noms ci-dessus ne constituent ni une recommandation, ni une approbation, ni une instruction d’envoyer de l’argent. Les frais, taux, limites, licences, contrats et conditions doivent être vérifiés avant toute publication d’un lien de paiement.</span></div>
</div>"""
source = source.replace(
    'Les applications et prestataires autorisés seront présentés ici selon le pays concerné.',
    application_catalog
)

source = source.replace(
    'Les devises, frais, taux, délais et instructions seront clairement indiqués avant toute contribution.',
    'Aucun moyen de paiement n’est ouvert à ce jour. Les devises, frais, taux, délais et instructions ne seront publiés qu’après vérification officielle.'
)

style = r"""
/* GLD_PARTICIPATION_SINGLE_PAGE_V2 — direct sections, no duplicate cards */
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
style += r"""
.gld-app-catalog{margin:22px 0;padding:22px;border:1px solid #dce5f0;border-radius:14px;background:#f8fbff}
.gld-app-catalog h3{margin:18px 0 9px;color:#173d70;font-size:1.15rem}
.gld-app-catalog h3:first-child{margin-top:0}
.gld-app-catalog-note{color:#53657b;font-size:.94rem}
.gld-app-country{display:grid;grid-template-columns:minmax(170px, .8fr) 1.5fr;gap:12px;padding:12px 0;border-bottom:1px solid #e4ebf3}
.gld-app-country strong{color:#203d61}
.gld-app-country span{color:#42546b}
.gld-app-status{display:grid;gap:6px;margin-top:18px;padding:15px;border-left:4px solid #c59b3c;background:#fff8e9;border-radius:8px;color:#66532e}
.gld-app-status strong{color:#624710}
@media(max-width:650px){.gld-app-country{grid-template-columns:1fr;gap:4px}}
"""
if "</style>" not in source:
    raise SystemExit("GLD participation stylesheet anchor not found.")
source = source.replace("</style>", style + "\n</style>", 1)

router = r"""
<script id="gld-participation-single-page">
(function(){
  const main=document.querySelector('main.wrap');
  if(!main)return;
  const cards=main.querySelector('.participation-paths');
  const sections={
    '#proposer':['proposer','resumeConversation'],
    '#envoyer-contribution':['envoyer-contribution'],
    '#engagement':['engagement']
  };
  const ids=['proposer','resumeConversation','envoyer-contribution','engagement'];
  function closeAll(){
    ids.forEach(id=>{
      const section=document.getElementById(id);
      if(section)section.hidden=true;
    });
  }
  function openSection(hash){
    const selected=sections[hash];
    if(!selected)return;
    closeAll();
    selected.forEach(id=>{
      const section=document.getElementById(id);
      if(section)section.hidden=false;
    });
    const first=document.getElementById(selected[0]);
    if(first)first.scrollIntoView({behavior:'smooth',block:'start'});
  }
  // On first arrival, show only the three prominent choice buttons.
  closeAll();
  const aside=main.querySelector('.layout > aside');
  if(aside)aside.hidden=true;
  main.addEventListener('click',function(event){
    const link=event.target.closest('a[href^="#"]');
    if(!link||!main.contains(link))return;
    const hash=link.getAttribute('href');
    if(!sections[hash])return;
    event.preventDefault();
    openSection(hash);
  });
})();
</script>
"""
if "</body>" not in source:
    raise SystemExit("GLD participation body anchor not found.")
source = source.replace("</body>", router + "\n</body>", 1)
view.write_text(source, encoding="utf-8")
print("GLD participation pages separated with dedicated URLs and return links; no payment provider was invented.")
