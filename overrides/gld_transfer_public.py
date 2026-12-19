from pathlib import Path

root = Path('/src/app')
web = root / 'routes/web.php'
source = web.read_text(encoding='utf-8')
route = "Route::view('/transfer', 'gld-transfer')->name('gld.transfer');"
if route not in source:
    web.write_text(source.rstrip() + "\n\n" + route + "\n", encoding='utf-8')

view = root / 'resources/views/gld-transfer.blade.php'
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Recevoir un transfert international directement sur Airtel Money pour GLD.">
<meta name="theme-color" content="#102b55"><title>Recevoir pour GLD — Airtel Money RDC</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#172334;--muted:#667085;--paper:#f4f6fa;--line:#e3e9f2}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{width:min(960px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:#fff;border-bottom:4px solid var(--gold)}.top{padding:17px 0;font-weight:850;letter-spacing:.08em}.top small{display:block;color:#d7e4f5;font-size:.7rem}
.hero{background:linear-gradient(120deg,#102b55,#1e5aa8);color:#fff;padding:48px 0}.eyebrow{font-size:.78rem;letter-spacing:.18em;color:#f5d889;font-weight:800}.hero h1{font-size:clamp(2.2rem,6vw,3.5rem);line-height:1.1;margin:12px 0}.hero p{max-width:760px;color:#e4edfa}
main{padding:30px 0 60px}.panel{background:#fff;border:1px solid var(--line);border-radius:15px;padding:23px;margin:0 0 18px}.panel h2{color:var(--navy);margin:0 0 8px}.muted{color:var(--muted)}.recipient{background:#f0f5fc;border:1px solid #d8e4f3;border-radius:12px;padding:17px;margin:15px 0}.recipient strong{display:block;color:var(--navy);font-size:1.25rem}.pill{display:inline-block;background:#eaf5ee;color:#17633a;border-radius:99px;padding:5px 11px;font-size:.82rem;font-weight:800}
.receiver-card{border:1px solid #d7e2f0;box-shadow:0 8px 24px #102b550c}.receiver-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:18px}.receiver-field{background:#f5f8fc;border:1px solid #e1e9f3;border-radius:11px;padding:14px}.receiver-field span{display:block;color:var(--muted);font-size:.82rem;margin-bottom:4px}.receiver-field strong{display:block;color:var(--navy);font-size:1.05rem}.receiver-number{grid-column:1/-1}.receiver-number small{display:block;color:var(--muted);margin-top:5px}..steps{counter-reset:step;display:grid;gap:12px}.step{border:1px solid var(--line);border-radius:11px;padding:14px 16px;background:#fff}.step b{color:var(--navy)}.partners{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.partner{border:1px solid var(--line);border-radius:12px;padding:16px}.partner h3{margin:0 0 6px;color:var(--navy)}a{color:#174f91;font-weight:750}.partner p{font-size:.92rem;color:var(--muted)}.notice{border-left:5px solid var(--gold);background:#fff9e9;padding:15px 18px;border-radius:8px}.security{background:#102b55;color:#fff}.security h2{color:#fff}.security p{color:#dbe6f5}footer{background:#0b1f3d;color:#d8e3f2;padding:20px 0;font-size:.9rem}
@media(max-width:700px){.partners,.receiver-grid{grid-template-columns:1fr}.receiver-number{grid-column:auto}.hero{padding:38px 0}}
</style></head><body>
<header><div class="wrap top">GLD TRANSFER<small>GOD'S LIFE DEMONSTRATION · ANNONCE • TRANSFORMATION • MISSION</small></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">RÉCEPTION INTERNATIONALE</div><h1>Envoyer directement à GLD par Airtel Money</h1><p>Un expéditeur situé à l’étranger peut utiliser un partenaire de transfert international compatible avec Airtel Money RDC. L’argent arrive directement dans le portefeuille Airtel Money du bénéficiaire, sans passer par un compte marchand GLD ni par une API de paiement GLD.</p><span class="pill">Transfert direct vers portefeuille mobile</span></div></section>
<main class="wrap">
<section class="panel receiver-card">
<h2>Mobile Money Receiver Details</h2>
<p class="muted">Use these details to send support directly to GLD's designated Airtel Money wallet.</p>
<div class="receiver-grid">
<div class="receiver-field"><span>Mobile Money Provider</span><strong>Airtel Money</strong></div>
<div class="receiver-field"><span>Country &amp; Mobile Provider</span><strong>DR Congo • Airtel Money</strong></div>
<div class="receiver-field"><span>Location</span><strong>Democratic Republic of the Congo</strong></div>
<div class="receiver-field"><span>Recipient Name</span><strong>MAPENZI KABUTANO ÉLIE</strong></div>
<div class="receiver-field receiver-number"><span>Mobile Number</span><strong>Shared privately with the sender</strong><small>The wallet number is not published on this public page. Request it through GLD's official private contact.</small></div>
</div>
</section>
<section class="panel"><h2>Send directly using your preferred transfer app</h2><p class="muted">Choose a service that offers Airtel Money delivery to DR Congo from your sending country. Availability and fees vary by country.</p><div class="partners">
<article class="partner"><h3>WorldRemit</h3><p>International transfer to an Airtel Money wallet in DR Congo.</p><a href="https://www.worldremit.com/fr/congo-drc/mobile-money" target="_blank" rel="noopener noreferrer">Send via WorldRemit</a></article>
<article class="partner"><h3>Taptap Send</h3><p>Check whether Airtel Money DR Congo is available from your location.</p><a href="https://www.taptapsend.com/" target="_blank" rel="noopener noreferrer">Send via Taptap Send</a></article>
<article class="partner"><h3>MoneyGram</h3><p>Ask for mobile-wallet delivery to Airtel Money DR Congo, where available.</p><a href="https://www.moneygram.com/" target="_blank" rel="noopener noreferrer">Prefer MoneyGram</a></article>
</div></section>
<section class="panel"><h2>Comment envoyer</h2><div class="steps">
<div class="step"><b>1. Choisir un partenaire</b><p class="muted">Ouvrir l’application ou le site d’un partenaire qui propose effectivement l’envoi vers Airtel Money en RDC depuis le pays de l’expéditeur.</p></div>
<div class="step"><b>2. Sélectionner la destination</b><p class="muted">Choisir République démocratique du Congo, puis Mobile Money / Airtel Money comme mode de réception.</p></div>
<div class="step"><b>3. Saisir le bénéficiaire</b><p class="muted">Entrer le numéro communiqué en privé et le nom exact MAPENZI KABUTANO ÉLIE. Vérifier que le nom affiché correspond avant de confirmer.</p></div>
<div class="step"><b>4. Envoyer et vérifier</b><p class="muted">L’expéditeur confirme le transfert dans son application. GLD considère les fonds reçus uniquement après notification Airtel Money et vérification du crédit effectif.</p></div>
</div></section>
<section class="panel"><h2>Partenaires à utiliser</h2><p class="muted">Ces services documentent la livraison vers Airtel Money en RDC. Le pays d’envoi disponible, les frais, le taux de change et les plafonds sont affichés par chaque partenaire avant confirmation.</p><div class="partners">
<article class="partner"><h3>Taptap Send</h3><p>Indique Airtel Money RDC comme mode de livraison, généralement en quelques minutes. Le numéro du portefeuille est requis.</p><a href="https://www.taptapsend.com/" target="_blank" rel="noopener noreferrer">Ouvrir Taptap Send</a><p><a href="https://support.taptapsend.com/en/receiving-countries/how-can-i-send-money-to-the-democratic-republic-of-congo" target="_blank" rel="noopener noreferrer">Conditions RDC</a></p></article>
<article class="partner"><h3>WorldRemit</h3><p>Permet l’envoi vers les portefeuilles Airtel Money enregistrés et actifs en RDC. Versement annoncé en USD.</p><a href="https://www.worldremit.com/fr/congo-drc/mobile-money" target="_blank" rel="noopener noreferrer">Ouvrir WorldRemit</a></article>
<article class="partner"><h3>MoneyGram</h3><p>Documente l’envoi vers les portefeuilles mobiles Airtel en RDC. Le nom du titulaire et le numéro du portefeuille sont nécessaires.</p><a href="https://www.moneygram.com/" target="_blank" rel="noopener noreferrer">Ouvrir MoneyGram</a></article>
</div></section>
<div class="notice"><b>À savoir :</b> Airtel RDC indique que la réception internationale (IMT) est disponible pour les comptes Airtel Money actifs et complètement identifiés, sans activation supplémentaire. Les opérations IMT sont reçues en USD. Les limites annoncées par Airtel sont de 1 000 USD par jour et 2 500 USD par mois, sous réserve des contrôles applicables. Le partenaire d’envoi peut appliquer ses propres limites et conditions.</div>
<section class="panel security"><h2>Protection du bénéficiaire</h2><p>Ne partagez jamais le PIN Airtel Money, un OTP ou un code secret. Le numéro du portefeuille est transmis uniquement à l’expéditeur prévu. Aucun paiement n’est initié par le site GLD : l’expéditeur effectue le transfert sur la plateforme du partenaire et GLD vérifie ensuite la réception.</p></section>
</main><footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES</div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script></body></html>
""", encoding='utf-8')
