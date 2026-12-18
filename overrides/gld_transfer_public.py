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
<meta name="description" content="GLD Transfer — contributions financières internationales destinées à God's Life Demonstration.">
<meta name="theme-color" content="#102b55"><title>GLD Transfer — Contributions internationales</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#172334;--muted:#667085;--paper:#f4f6fa;--line:#e3e9f2;--white:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{width:min(1080px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:white;border-bottom:4px solid var(--gold)}.top{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:16px 0}.brand{color:#fff;text-decoration:none;font-weight:850;letter-spacing:.08em}.brand small{display:block;color:#d7e4f5;font-size:.68rem;letter-spacing:.12em}nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:white;text-decoration:none;font-size:.92rem}
.hero{background:linear-gradient(120deg,#102b55,#1e5aa8);color:#fff;padding:62px 0}.eyebrow{font-size:.78rem;letter-spacing:.18em;color:#f5d889;font-weight:800}.hero h1{font-size:clamp(2.4rem,6vw,4.2rem);line-height:1.08;max-width:800px;margin:12px 0}.hero p{max-width:740px;color:#e4edfa;font-size:1.06rem}
.status{display:inline-flex;align-items:center;gap:9px;background:#fff3d3;color:#6a4b08;border:1px solid #f0d78d;border-radius:999px;padding:7px 13px;font-size:.84rem;font-weight:800;margin-top:12px}
main{padding:38px 0 64px}.notice{background:#fff;border-left:5px solid var(--gold);padding:17px 20px;border-radius:10px;box-shadow:0 4px 16px #102b5508;margin-bottom:26px}.notice strong{color:var(--navy)}.intro h2,.section h2{color:var(--navy);margin:0 0 8px}.intro{max-width:780px;margin-bottom:22px}.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.card{background:#fff;border:1px solid var(--line);border-radius:15px;padding:24px;min-height:250px}.symbol{width:48px;height:48px;border-radius:13px;background:#eaf1fb;color:var(--navy);display:grid;place-items:center;font-size:1.45rem;font-weight:800}.card h3{color:var(--navy);margin:14px 0 7px}.card p{color:var(--muted);margin:0}.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:18px}.step{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px}.step b{color:var(--navy)}.number{color:#b18420;font-weight:900;font-size:.8rem;letter-spacing:.12em}.section{margin-top:38px}.section p{color:var(--muted);max-width:850px}.safety{background:#102b55;color:#fff;border-radius:14px;padding:22px;margin-top:28px}.safety h2{color:#fff}.safety p{color:#dbe6f5}.safety ul{padding-left:21px;color:#e8eff9}footer{background:#0b1f3d;color:#d8e3f2;padding:23px 0;font-size:.9rem}footer a{color:white}
@media(max-width:720px){.top{align-items:flex-start;flex-direction:column}.cards,.steps{grid-template-columns:1fr}.hero{padding:45px 0}}
</style></head><body>
<header><div class="wrap top"><a class="brand" href="/transfer">GLD TRANSFER<small>GOD'S LIFE DEMONSTRATION</small></a><nav aria-label="Navigation principale"><a href="/portail">Portail GLD</a><a href="/info">GLD INFO</a><a href="/formation">GLD Formation</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">ANNONCE • TRANSFORMATION • MISSION</div><h1>Contribuer à la mission, partout dans le monde.</h1><p>GLD Transfer prépare des moyens sécurisés de contribuer financièrement aux missions et projets de God's Life Demonstration depuis différents pays, avec l'appui de prestataires de paiement autorisés.</p><span class="status">Phase préparatoire · Transactions non ouvertes</span></div></section>
<main class="wrap">
<div class="notice"><strong>Important — aucune transaction n'est activée sur cette page.</strong><br>Ne transmettez pas d'argent, de code PIN, de mot de passe ou de coordonnées bancaires à une personne prétendant agir au nom de GLD pour recevoir une contribution. Les prestataires, pays et tarifs seront publiés uniquement après vérification.</div>
<section><div class="intro"><h2>Un seul objectif : soutenir la mission GLD</h2><p>GLD Transfer est exclusivement destiné aux contributions financières versées à God's Life Demonstration. Il ne permet pas les paiements d'argent entre particuliers.</p></div>
<div class="cards">
<article class="card" id="contributions"><div class="symbol">♡</div><h3>Contributions à GLD</h3><p>Contributions destinées aux fonds et projets officiels de God's Life Demonstration. Chaque contribution devra être dirigée vers un canal officiel vérifié, puis rapprochée et enregistrée dans la comptabilité GLD avant l'émission d'un reçu.</p></article>
<article class="card" id="applications"><div class="symbol">⇄</div><h3>Contributions internationales à GLD</h3><p>Les contributeurs pourront découvrir les moyens de paiement disponibles selon leur pays et leur devise. Les fonds seront versés à GLD par un prestataire dûment autorisé, après validation des modalités légales et contractuelles.</p></article>
</div></section>
<section class="section" id="prestataires"><h2>Applications et prestataires de paiement</h2><p>Cette rubrique accueillera les applications et moyens de paiement autorisés pour soutenir GLD, avec les pays desservis, les devises, les frais et les conditions confirmées. Aucun prestataire n'est encore présenté comme disponible : les liens ne seront publiés qu'après vérification de sa licence, du contrat et des essais requis.</p><div class="notice">Catalogue en préparation — aucun lien de paiement ou de paiement réel n'est actif.</div></section>
<section class="section"><h2>Comment le service sera préparé</h2><div class="steps">
<div class="step"><div class="number">ÉTAPE 01</div><b>Vérifier les prestataires</b><p>Licence, entité juridique, pays couverts, contrat et validité réglementaire.</p></div>
<div class="step"><div class="number">ÉTAPE 02</div><b>Afficher les conditions</b><p>Montant envoyé, frais, taux, montant reçu, délai et modalités de réclamation.</p></div>
<div class="step"><div class="number">ÉTAPE 03</div><b>Tester en environnement sécurisé</b><p>Essais techniques et rapprochement en mode sandbox avant toute activation.</p></div>
</div></section>
<section class="safety"><h2>La sécurité avant tout</h2><p>GLD ne conservera pas l'argent des utilisateurs et ne créera pas de portefeuille de fonds clients. Les contributions seront encaissées par des prestataires autorisés, après validation juridique et technique dans chaque pays.</p><ul><li>Aucun paiement réel pendant la phase préparatoire.</li><li>Pas de collecte de PIN, mots de passe ou données complètes de carte.</li><li>Pas de confirmation « payé » sans preuve vérifiée du prestataire ou rapprochement officiel.</li></ul></section>
<section class="section"><h2>Une transparence complète</h2><p>Avant l'ouverture d'un parcours de contribution, GLD publiera les pays concernés, le prestataire responsable, les devises, les frais, les taux applicables, les délais et les moyens de contacter le support. Si une autorisation ou une preuve de licence ne peut pas être confirmée, le moyen de contribution restera désactivé.</p></section>
</main><footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES · <a href="/portail">Portail GLD</a></div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script></body></html>
""", encoding='utf-8')
print('GLD Transfer informational page and route installed.')
