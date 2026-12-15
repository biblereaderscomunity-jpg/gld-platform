from pathlib import Path

root = Path('/src/app')
web = root / 'routes/web.php'
source = web.read_text(encoding='utf-8')
if "name('gld.contributions')" not in source:
    web.write_text(source.rstrip() + "\n\nRoute::view('/contribuer', 'gld-contributions')->name('gld.contributions');\n", encoding='utf-8')

view = root / 'resources/views/gld-contributions.blade.php'
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Contribuer à God's Life Demonstration — soutenir les fonds, projets et missions GLD."><meta name="theme-color" content="#102b55"><title>Contribuer à GLD</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#172334;--muted:#667085;--paper:#f4f6fa;--line:#e3e9f2;--white:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{width:min(1040px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:#fff;border-bottom:4px solid var(--gold)}.top{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:15px 0}.brand{color:#fff;text-decoration:none;font-weight:850;letter-spacing:.08em}.brand small{display:block;color:#d7e4f5;font-size:.68rem}nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:#fff;text-decoration:none}
.hero{background:linear-gradient(120deg,var(--navy),var(--blue));color:#fff;padding:52px 0}.eyebrow{font-size:.78rem;letter-spacing:.18em;color:#f5d889;font-weight:800}.hero h1{font-size:clamp(2.4rem,6vw,4rem);line-height:1.1;max-width:760px;margin:12px 0}.hero p{max-width:720px;color:#e4edfa}.pill{display:inline-block;margin-top:10px;padding:7px 13px;border-radius:999px;background:#fff3d3;color:#694b08;font-weight:800;font-size:.82rem}
main{padding:34px 0 64px}.notice{background:#fff;border:1px solid #efd58b;border-left:5px solid var(--gold);border-radius:10px;padding:17px 20px;margin-bottom:24px}.notice strong{color:var(--navy)}.layout{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(270px,.8fr);gap:20px;align-items:start}.panel{background:#fff;border:1px solid var(--line);border-radius:15px;padding:23px;min-width:0}.panel h2,.panel h3{color:var(--navy);margin-top:0}.field{margin:16px 0}.field label{display:block;font-weight:750;margin-bottom:6px;color:#344054}.field select,.field input{width:100%;padding:12px;border:1px solid #cfd7e3;border-radius:9px;font:inherit;background:#fff;color:var(--ink)}.amounts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px}.amounts button{border:1px solid #cfd7e3;background:#fff;border-radius:9px;padding:10px;font-weight:800;color:var(--navy);cursor:pointer}.amounts button.active{background:#eaf1fb;border-color:var(--blue);box-shadow:inset 0 0 0 1px var(--blue)}.method{display:flex;justify-content:space-between;gap:12px;padding:12px;border:1px solid var(--line);border-radius:10px;margin:9px 0;color:#475467}.method b{color:var(--navy)}.method span{font-size:.78rem;color:#8a5a00;font-weight:800}.summary{background:#f7f9fc;border-radius:11px;padding:15px;margin-top:16px}.summary strong{color:var(--navy)}.disabled{opacity:.6}.muted{color:var(--muted)}.noaction{display:block;width:100%;border:0;border-radius:9px;padding:13px;background:#d0d5dd;color:#475467;font:inherit;font-weight:850;cursor:not-allowed;margin-top:17px}.small{font-size:.86rem;color:var(--muted)}footer{background:#0b1f3d;color:#d8e3f2;padding:22px 0;font-size:.9rem}footer a{color:#fff}
@media(max-width:760px){.top{align-items:flex-start;flex-direction:column}.layout{grid-template-columns:1fr}.amounts{grid-template-columns:repeat(2,minmax(0,1fr))}.hero{padding:42px 0}}
</style></head><body>
<header><div class="wrap top"><a class="brand" href="/contribuer">CONTRIBUER À GLD<small>GOD'S LIFE DEMONSTRATION</small></a><nav aria-label="Navigation principale"><a href="/portail">Portail GLD</a><a href="/info">GLD INFO</a><a href="/">Accueil</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">ANNONCE • TRANSFORMATION • MISSION</div><h1>Votre contribution soutient la mission.</h1><p>Préparez votre contribution au fonds général, à une mission ou à un projet GLD. Le parcours est conçu pour être simple, transparent et accessible depuis votre téléphone.</p><span class="pill">Préparation en cours · Contributions réelles non ouvertes</span></div></section>
<main class="wrap">
<div class="notice"><strong>La réception des contributions est en préparation.</strong><br>GLD n'a pas encore finalisé son enregistrement légal ni son compte marchand. Aucun argent ne peut être envoyé depuis cette page. N'effectuez aucun paiement à un intermédiaire se présentant comme représentant de GLD.</div>
<div class="layout"><section class="panel"><h2>Préparer une contribution</h2><p class="muted">Vous pouvez parcourir le formulaire de démonstration. Aucune donnée n'est envoyée et aucune transaction n'est créée.</p>
<div class="field"><label for="destination">Destination de la contribution</label><select id="destination"><option value="Fonds général GLD">Fonds général GLD</option><option value="Missions GLD">Missions GLD</option><option value="Projets GLD">Projets GLD</option><option value="Formations GLD">Formations GLD</option></select></div>
<div class="field"><label>Montant indicatif</label><div class="amounts"><button type="button" data-amount="5">5</button><button type="button" data-amount="10">10</button><button type="button" data-amount="25">25</button><button type="button" data-amount="50">50</button></div></div>
<div class="field"><label for="amount">Ou saisir un montant indicatif</label><input id="amount" type="number" min="1" max="1000000" step="0.01" placeholder="Ex. 20"></div>
<div class="field"><label for="currency">Devise souhaitée</label><select id="currency"><option value="USD">USD — Dollar américain</option><option value="EUR">EUR — Euro</option><option value="GBP">GBP — Livre sterling</option><option value="CDF">CDF — Franc congolais</option><option value="MWK">MWK — Kwacha malawien</option></select></div>
<div class="field"><label for="country">Pays depuis lequel vous effectuerez le paiement</label><select id="country"><option value="">Choisir le pays de paiement</option><option value="CD">République démocratique du Congo</option><option value="MW">Malawi</option><option value="ZA">Afrique du Sud</option><option value="GB">Royaume-Uni</option><option value="US">États-Unis</option><option value="FR">France</option><option value="OTHER">Autre pays</option></select><p class="small">Ce choix concerne le pays d'émission de votre moyen de paiement, pas votre nationalité ni votre résidence.</p></div>
<div class="summary" aria-live="polite"><strong>Récapitulatif de démonstration</strong><p id="summary">Fonds général GLD · Montant non renseigné · Pays non sélectionné.</p></div>
<button class="noaction" type="button" disabled aria-disabled="true">Contributions bientôt disponibles</button>
</section>
<aside class="panel"><h3>Moyens de contribution prévus</h3><p class="muted">Les méthodes seront proposées selon le pays, la devise et les accords effectivement validés pour GLD.</p>
<div class="method"><b>Mobile Money</b><span>Non activé</span></div><div class="method"><b>Carte bancaire</b><span>Non activée</span></div><div class="method"><b>Virement bancaire</b><span>Non activé</span></div>
<div class="summary"><strong>Engagement de transparence</strong><p class="small">Avant l'ouverture, GLD indiquera le bénéficiaire légal, les frais éventuels, la devise de règlement et les conditions. Un reçu officiel ne sera émis qu'après vérification et rapprochement de la réception.</p></div>
</aside></div></main>
<footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES · <a href="/portail">Portail GLD</a></div></footer>
<script>
(function(){const $=id=>document.getElementById(id),amount=$('amount'),dest=$('destination'),country=$('country'),currency=$('currency'),summary=$('summary');$('year').textContent=new Date().getFullYear();function update(){const n=Number(amount.value),a=amount.value&&Number.isFinite(n)&&n>0?n.toLocaleString('fr-FR',{maximumFractionDigits:2})+' '+currency.value:'Montant non renseigné';const c=country.options[country.selectedIndex]?.text||'Pays non sélectionné';summary.textContent=dest.value+' · '+a+' · '+c+'. Démonstration uniquement.';}document.querySelectorAll('[data-amount]').forEach(b=>b.addEventListener('click',()=>{amount.value=b.dataset.amount;document.querySelectorAll('[data-amount]').forEach(x=>x.classList.toggle('active',x===b));update();}));[amount,dest,country,currency].forEach(x=>x.addEventListener('input',update));[dest,country,currency].forEach(x=>x.addEventListener('change',update));update();})();
</script></body></html>
""", encoding='utf-8')

# Add a clear contribution entry to the existing public portal when its view is present.
portal = root / 'resources/views/gld-portal.blade.php'
if portal.exists():
    p = portal.read_text(encoding='utf-8')
    link = '<a href="/contribuer">Contribuer à GLD</a>'
    if link not in p:
        anchor = '<a href="/formation">GLD Formation</a>'
        if anchor in p:
            p = p.replace(anchor, anchor + link, 1)
        else:
            p = p.replace('</nav>', link + '</nav>', 1)
    card = """<article class="app"><div class="ico">♡</div><h3>Contribuer à GLD</h3><p>Soutenir le fonds général, les missions et les projets de God's Life Demonstration.</p><div class="meta">Contributions en préparation · Paiements non ouverts</div><a class="btn" href="/contribuer">Découvrir</a></article>"""
    if 'href="/contribuer">Découvrir</a>' not in p:
        anchor = '<article class="app"><div class="ico">✦</div><h3>GLD Formation</h3>'
        if anchor in p:
            start = p.index(anchor)
            end = p.index('</article>', start) + len('</article>')
            p = p[:end] + card + p[end:]
        else:
            p = p.replace('</div></section>', card + '</div></section>', 1)
    portal.write_text(p, encoding='utf-8')
print('GLD contributions public experience installed.')
