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
<html lang="fr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Contacter en privé la Direction GLD pour recevoir les instructions d'un transfert Airtel Money RDC.">
<meta name="theme-color" content="#102b55"><title>Transfert privé vers GLD — Airtel Money RDC</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#172334;--muted:#667085;--paper:#f4f6fa;--line:#e3e9f2}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{width:min(960px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:#fff;border-bottom:4px solid var(--gold)}.top{padding:17px 0;font-weight:850;letter-spacing:.08em}.top small{display:block;color:#d7e4f5;font-size:.7rem}
.hero{background:linear-gradient(120deg,#102b55,#1e5aa8);color:#fff;padding:48px 0}.eyebrow{font-size:.78rem;letter-spacing:.18em;color:#f5d889;font-weight:800}.hero h1{font-size:clamp(2.2rem,6vw,3.5rem);line-height:1.1;margin:12px 0}.hero p{max-width:760px;color:#e4edfa}
main{padding:30px 0 60px}.panel{background:#fff;border:1px solid var(--line);border-radius:15px;padding:23px;margin:0 0 18px}.panel h2{color:var(--navy);margin:0 0 8px}.muted{color:var(--muted)}.pill{display:inline-block;background:#eaf5ee;color:#17633a;border-radius:99px;padding:5px 11px;font-size:.82rem;font-weight:800}
.receiver-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:18px}.receiver-field{background:#f5f8fc;border:1px solid #e1e9f3;border-radius:11px;padding:14px}.receiver-field span{display:block;color:var(--muted);font-size:.82rem;margin-bottom:4px}.receiver-field strong{display:block;color:var(--navy);font-size:1.05rem}
.steps{display:grid;gap:12px}.step{border:1px solid var(--line);border-radius:11px;padding:14px 16px;background:#fff}.step b{color:var(--navy)}.partners{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.partner{border:1px solid var(--line);border-radius:12px;padding:16px}.partner h3{margin:0 0 6px;color:var(--navy)}a{color:#174f91;font-weight:750}.partner p{font-size:.92rem;color:var(--muted)}
.notice{border-left:5px solid var(--gold);background:#fff9e9;padding:15px 18px;border-radius:8px}.private{border:2px solid #b8cbe3;background:#f5f8fc}.cta{display:inline-block;background:var(--blue);color:#fff!important;text-decoration:none;padding:13px 19px;border-radius:9px;font-weight:850;margin-top:10px}.cta.secondary{background:#fff;color:var(--blue)!important;border:1px solid #b8cbe3;margin-left:8px}.security{background:#102b55;color:#fff}.security h2{color:#fff}.security p{color:#dbe6f5}footer{background:#0b1f3d;color:#d8e3f2;padding:20px 0;font-size:.9rem}
@media(max-width:700px){.partners,.receiver-grid{grid-template-columns:1fr}.hero{padding:38px 0}.cta.secondary{margin-left:0}}
</style></head><body>
<header><div class="wrap top">GLD TRANSFER<small>GOD'S LIFE DEMONSTRATION · ANNONCE • TRANSFORMATION • MISSION</small></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">RÉCEPTION PRIVÉE · AIRTEL MONEY RDC</div><h1>Contacter la Direction GLD avant d’envoyer</h1><p>Pour recevoir les instructions exactes d’un transfert vers le portefeuille Airtel Money communiqué par GLD, écrivez d’abord à la Direction. Les coordonnées du portefeuille sont transmises uniquement dans un échange privé.</p><span class="pill">Vos coordonnées de réception ne sont pas publiées ici</span></div></section>
<main class="wrap">
<section class="panel">
<h2>Canal de réception</h2>
<p class="muted">Le canal envisagé est un transfert international vers un portefeuille mobile en République démocratique du Congo.</p>
<div class="receiver-grid">
<div class="receiver-field"><span>Opérateur de réception</span><strong>Airtel Money</strong></div>
<div class="receiver-field"><span>Pays</span><strong>République démocratique du Congo</strong></div>
</div>
<p class="muted" style="margin-top:14px">Le nom du titulaire et le numéro Airtel Money ne sont volontairement pas affichés sur cette page. La Direction les communiquera directement au contributeur concerné après vérification de sa demande.</p>
</section>
<section class="panel private">
<h2>Écrire directement à la Direction GLD</h2>
<p>Utilisez l’espace privé de contact pour demander les coordonnées et les instructions de transfert. Votre message sera transmis à l’équipe GLD dans la rubrique « Contacts / demandes » du tableau de bord.</p>
<a class="cta" href="/contribuer?intent=airtel#proposer">Écrire à la Direction GLD →</a>
<a class="cta secondary" href="/contribuer#resumeConversation">Ouvrir mon échange privé</a>
<p class="muted" style="margin-top:14px">Après votre premier message, conservez la référence GLD et le code privé qui vous seront remis. Ils vous permettront de retrouver la conversation et de répondre à la Direction dans l’espace sécurisé.</p>
</section>
<section class="panel">
<h2>Comment le transfert atteindra le portefeuille Airtel Money</h2>
<div class="steps">
<div class="step"><b>1. Demander les coordonnées en privé</b><p class="muted">Écrivez à la Direction GLD. Elle vous communiquera, dans votre échange privé, le numéro Airtel Money et le nom à saisir pour le transfert.</p></div>
<div class="step"><b>2. Vérifier la disponibilité dans votre application</b><p class="muted">Ouvrez un partenaire de transfert et vérifiez qu’il propose bien la livraison vers Airtel Money en RDC depuis votre pays d’envoi. Les pays et options disponibles varient selon le partenaire.</p></div>
<div class="step"><b>3. Saisir les coordonnées reçues en privé</b><p class="muted">Dans l’application du partenaire, choisissez RDC puis Airtel Money, et saisissez exactement le numéro et le nom communiqués par la Direction. Vérifiez les informations avant toute confirmation.</p></div>
<div class="step"><b>4. Confirmer et faire vérifier la réception</b><p class="muted">Vous confirmez vous-même le transfert dans l’application. La Direction vérifie ensuite le crédit effectif sur le portefeuille avant de confirmer la réception.</p></div>
</div>
</section>
<section class="panel">
<h2>Applications de transfert à consulter</h2>
<p class="muted">Ces liens permettent de vérifier les services et leurs corridors. Ils ne signifient pas que chaque pays d’envoi ou chaque transfert vers Airtel RDC est automatiquement disponible.</p>
<div class="partners">
<article class="partner"><h3>WorldRemit</h3><p>Vérifiez la livraison vers portefeuille mobile en RDC.</p><a href="https://www.worldremit.com/fr/congo-drc/mobile-money" target="_blank" rel="noopener noreferrer">Consulter WorldRemit</a></article>
<article class="partner"><h3>Taptap Send</h3><p>Vérifiez dans l’application si Airtel Money RDC est proposé depuis votre pays.</p><a href="https://www.taptapsend.com/" target="_blank" rel="noopener noreferrer">Consulter Taptap Send</a></article>
<article class="partner"><h3>MoneyGram</h3><p>Vérifiez si la livraison vers portefeuille Airtel Money est proposée pour votre corridor.</p><a href="https://www.moneygram.com/" target="_blank" rel="noopener noreferrer">Consulter MoneyGram</a></article>
</div>
</section>
<div class="notice"><b>Important :</b> sans le numéro communiqué en privé par la Direction, le transfert ne peut pas être adressé au portefeuille Airtel Money. Ne devinez jamais un numéro et ne lancez aucun paiement avant d’avoir reçu et vérifié les coordonnées exactes.</div>
<section class="panel security"><h2>Confidentialité et sécurité</h2><p>Le numéro et le nom du titulaire restent confidentiels. Ne communiquez jamais votre PIN Airtel Money, un OTP, un mot de passe ou un code secret à quiconque, y compris dans le chat GLD. Le site ne déclenche aucun transfert et ne collecte aucune donnée secrète de paiement.</p></section>
<section class="panel"><h2>Distinction importante</h2><p>Ce parcours décrit un transfert vers un portefeuille Airtel Money personnel communiqué en privé. Il ne constitue pas, à lui seul, un canal institutionnel de collecte de dons au nom d’une entité juridique GLD, ni une promesse de reçu fiscal ou comptable officiel. Les contributions institutionnelles GLD restent un circuit distinct qui ne sera ouvert qu’après validation des conditions légales et financières nécessaires.</p></section>
</main><footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES</div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script></body></html>
""", encoding='utf-8')
