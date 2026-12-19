from pathlib import Path

root = Path('/src/app')
web = root / 'routes/web.php'
source = web.read_text(encoding='utf-8')
if "name('gld.transfer')" not in source:
    web.write_text(source.rstrip() + "\n\nRoute::view('/transfer', 'gld-transfer')->name('gld.transfer');\n", encoding='utf-8')

view = root / 'resources/views/gld-transfer.blade.php'
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="GLD Transfer — transfert personnel vers Airtel Money RDC et contributions officielles à GLD.">
<meta name="theme-color" content="#102b55"><title>GLD Transfer — Transfert et contributions</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#172334;--muted:#667085;--paper:#f4f6fa;--line:#e3e9f2;--white:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{width:min(1080px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:white;border-bottom:4px solid var(--gold)}.top{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:16px 0}.brand{color:#fff;text-decoration:none;font-weight:850;letter-spacing:.08em}.brand small{display:block;color:#d7e4f5;font-size:.68rem;letter-spacing:.12em}nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:white;text-decoration:none;font-size:.92rem}
.hero{background:linear-gradient(120deg,#102b55,#1e5aa8);color:#fff;padding:55px 0}.eyebrow{font-size:.78rem;letter-spacing:.18em;color:#f5d889;font-weight:800}.hero h1{font-size:clamp(2.2rem,6vw,3.8rem);line-height:1.08;max-width:820px;margin:12px 0}.hero p{max-width:780px;color:#e4edfa;font-size:1.06rem}
.status{display:inline-flex;align-items:center;gap:9px;background:#fff3d3;color:#6a4b08;border:1px solid #f0d78d;border-radius:999px;padding:7px 13px;font-size:.84rem;font-weight:800;margin-top:12px}
main{padding:35px 0 64px}.notice{background:#fff;border-left:5px solid var(--gold);padding:17px 20px;border-radius:10px;box-shadow:0 4px 16px #102b5508;margin-bottom:25px}.notice strong{color:var(--navy)}h2{color:var(--navy);margin:0 0 8px}.lead{color:var(--muted);max-width:850px;margin:0 0 18px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.card{background:#fff;border:1px solid var(--line);border-radius:15px;padding:23px;min-height:210px}.card h3{color:var(--navy);margin:10px 0 7px}.card p{color:var(--muted);margin:0}.symbol{width:46px;height:46px;border-radius:13px;background:#eaf1fb;color:var(--navy);display:grid;place-items:center;font-size:1.4rem;font-weight:800}.section{margin-top:35px}.provider{background:#fff;border:1px solid var(--line);border-radius:13px;padding:19px}.provider h3{margin:0 0 6px;color:var(--navy)}.provider p{margin:0 0 12px;color:var(--muted)}.provider a{color:#174f91;font-weight:750}.tag{display:inline-block;background:#eef2f7;color:#344054;border-radius:6px;padding:3px 8px;font-size:.76rem;font-weight:800;margin-bottom:8px}.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.step{background:#fff;border:1px solid var(--line);border-radius:12px;padding:17px}.step b{color:var(--navy)}.safety{background:#102b55;color:#fff;border-radius:14px;padding:22px;margin-top:28px}.safety h2{color:#fff}.safety p,.safety li{color:#dbe6f5}.safety ul{padding-left:21px}footer{background:#0b1f3d;color:#d8e3f2;padding:23px 0;font-size:.9rem}footer a{color:white}
@media(max-width:720px){.top{align-items:flex-start;flex-direction:column}.grid,.steps{grid-template-columns:1fr}.hero{padding:42px 0}}
</style></head><body>
<header><div class="wrap top"><a class="brand" href="/transfer">GLD TRANSFER<small>GOD'S LIFE DEMONSTRATION</small></a><nav aria-label="Navigation principale"><a href="/portail">Portail GLD</a><a href="/info">GLD INFO</a><a href="/formation">GLD Formation</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">ANNONCE • TRANSFORMATION • MISSION</div><h1>Deux services distincts, une plateforme claire.</h1><p>GLD Transfer prépare un parcours de transfert personnel vers votre propre portefeuille Airtel Money en République démocratique du Congo, ainsi qu'un parcours séparé pour les contributions officielles à God's Life Demonstration.</p><span class="status">Phase de préparation · Aucun transfert réel activé</span></div></section>
<main class="wrap">
<div class="notice"><strong>Transparence :</strong> aucun paiement ni transfert n'est actuellement ouvert sur cette page. Les deux prestataires présentés plus bas sont des pistes techniques à vérifier et à contractualiser, pas des partenaires déjà connectés à GLD.</div>
<section><h2>Choisissez le service</h2><p class="lead">Les fonds personnels ne seront jamais mélangés aux contributions institutionnelles de GLD.</p>
<div class="grid">
<article class="card" id="personnel"><div class="symbol">⇄</div><span class="tag">Parcours personnel</span><h3>Vers mon Airtel Money — RDC</h3><p>Le bénéficiaire est limité au portefeuille personnel du propriétaire de l'application. Le numéro sera saisi dans un espace privé sécurisé, jamais affiché publiquement. Aucun autre bénéficiaire ne sera proposé. L'ouverture reste bloquée tant qu'un prestataire n'a pas confirmé par écrit qu'il accepte le profil personnel et un moyen réel de financement adapté.</p></article>
<article class="card" id="contributions"><div class="symbol">♡</div><span class="tag">Parcours institutionnel</span><h3>Contribuer à GLD</h3><p>Les contributions sont destinées exclusivement aux fonds et projets officiels de God's Life Demonstration. Elles nécessitent un canal marchand GLD vérifié et un rapprochement comptable avant tout reçu.</p></article>
</div></section>
<section class="section" id="providers"><h2>Deux prestataires à évaluer pour le transfert personnel</h2><p class="lead">Les documentations publiques décrivent des fonctions de décaissement vers des portefeuilles mobiles. La disponibilité réelle pour le numéro Airtel ciblé, l'ouverture d'un compte personnel ou marchand, les conditions d'éligibilité et le financement du solde doivent encore être confirmés directement avec chaque prestataire.</p>
<div class="grid">
<article class="provider"><span class="tag">Option A · MaishaPay</span><h3>Décaissement B2C</h3><p>La documentation décrit un endpoint de transfert vers un portefeuille mobile et cite Airtel parmi les opérateurs. L'accès nécessite un compte marchand et des identifiants API conservés côté serveur.</p><a href="https://docs.maishapay.net/front" target="_blank" rel="noopener noreferrer">Documentation officielle MaishaPay</a></article>
<article class="provider"><span class="tag">Option B · CinetPay</span><h3>API Transfer / Mass Payout</h3><p>CinetPay décrit des transferts vers Mobile Money en RDC, notamment Airtel. Ses conditions publiques prévoient une formule pour personne physique avec pièce d'identité, et autorisent le reversement/transfert vers Mobile Money dans des plafonds progressifs soumis à validation. Le compte de transfert doit toutefois être approvisionné : les modalités publiques mentionnent un virement, un dépôt d'espèces sur le compte bancaire de CinetPay ou un transfert depuis un solde de collecte. Il reste à confirmer directement que le compte personnel peut accéder à l'API de décaissement et quelle méthode de financement est effectivement disponible.</p><a href="https://cinetpay.com/products/api-direct" target="_blank" rel="noopener noreferrer">Documentation officielle CinetPay</a></article>
</div>
<div class="notice" style="margin-top:18px"><strong>État des intégrations :</strong> aucune clé API, aucun compte marchand et aucun solde de transfert ne sont configurés. GLD ne simulera pas un paiement et n'affichera jamais « envoyé » sans confirmation serveur authentifiée du prestataire.</div>
</section>
<section class="section"><h2>Étapes avant ouverture</h2><div class="steps">
<div class="step"><b>01 · Éligibilité</b><p>Confirmer par écrit que le prestataire accepte le montage, le pays de financement et le versement vers le portefeuille Airtel Money personnel en RDC.</p></div>
<div class="step"><b>02 · Financement et coûts</b><p>Vérifier comment approvisionner le transfert sans présumer d'un compte bancaire, puis afficher frais, taux, limites et montant reçu.</p></div>
<div class="step"><b>03 · Intégration et tests</b><p>Configurer les clés privées, webhooks signés, contrôles anti-doublons, statuts, échecs et remboursements en sandbox avant tout pilote.</p></div>
</div></section>
<section class="safety"><h2>Sécurité et séparation</h2><ul><li>Un seul bénéficiaire personnel : le portefeuille Airtel Money du propriétaire, en RDC.</li><li>Le numéro personnel ne figure ni dans le code public, ni dans GitHub, ni dans les pages publiques.</li><li>Les contributions GLD restent séparées du transfert personnel et de tout solde de prestataire.</li><li>GLD ne demande jamais de PIN, OTP, mot de passe bancaire ou code secret Mobile Money.</li><li>Aucune transaction réelle sans prestataire contracté, financement confirmé et tests réussis.</li></ul></section>
</main><footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES · <a href="/portail">Portail GLD</a></div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script></body></html>
""", encoding='utf-8')
print('GLD Transfer dual-path preparation page installed.')
