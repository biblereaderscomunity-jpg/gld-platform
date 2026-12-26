from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD dashboard alignment: dashboard view missing.")
source = view.read_text(encoding="utf-8")
marker = "GLD_DASHBOARD_FUNDAMENTAL_ALIGNMENT_V1"
if marker in source:
    print("GLD dashboard fundamental alignment already installed.")
    raise SystemExit(0)

anchor = "const controls=document.createElement('div');"
if source.count(anchor) != 1:
    raise SystemExit("GLD dashboard alignment: expected one list-first module toolbar anchor; refusing unsafe patch.")

injection = r"""
   // GLD_DASHBOARD_FUNDAMENTAL_ALIGNMENT_V1
   const gldMissionGuide=[
    {match:/mission/i,title:'Mission et implantation',text:'Organiser les sorties d’évangélisation, les campagnes, l’implantation des assemblées, leur consolidation et le suivi des postes missionnaires.',publicSection:'Missions'},
    {match:/project|projet/i,title:'Projets missionnaires',text:'Présenter les initiatives qui soutiennent la vision, les objectifs et la continuité du travail missionnaire.',publicSection:'Projets'},
    {match:/youth|jeunesse/i,title:'Activités de jeunesse',text:'Gérer les activités destinées aux jeunes et leur contribution à la vie chrétienne et à la mission.',publicSection:'Activités'},
    {match:/resource|ressource/i,title:'Ressources bibliques et documentaires',text:'Classer les enseignements, documents et supports utiles à la formation et à l’évangélisation.',publicSection:'Ressources'},
    {match:/news|actualit|communication/i,title:'Actualités et communication',text:'Informer sur les activités et les nouvelles de la mission. Vérifier le contenu et son média avant publication.',publicSection:'Actualités'},
    {match:/event|événement/i,title:'Événements et campagnes',text:'Planifier et documenter les campagnes, rencontres et autres activités missionnaires.',publicSection:'Activités'},
    {match:/testimon|témoignage/i,title:'Témoignages',text:'Recueillir et publier les témoignages avec respect, exactitude et les autorisations nécessaires.',publicSection:'Témoignages'},
    {match:/gallery|galerie|realisation|réalisation/i,title:'Réalisations',text:'Documenter les réalisations de terrain et les étapes concrètes de la mission.',publicSection:'Activités'},
    {match:/formation|training|cours/i,title:'Formation et enseignement',text:'Organiser les contenus de formation biblique et l’accompagnement des personnes engagées.',publicSection:'Formations'}
   ];
   const gldGuideEntry=gldMissionGuide.find(entry=>entry.match.test(String(m.key||'')+' '+String(m.label||'')));
   if(gldGuideEntry){
    const guide=document.createElement('section');
    guide.className='gld-fundamental-module-guide';
    guide.setAttribute('aria-label','Repères de gestion GLD');
    const heading=document.createElement('strong');
    heading.textContent=gldGuideEntry.title;
    const paragraph=document.createElement('p');
    paragraph.textContent=gldGuideEntry.text;
    const destination=document.createElement('small');
    destination.textContent='Rubrique correspondante du site public : '+gldGuideEntry.publicSection+'.';
    guide.append(heading,paragraph,destination);
    host.appendChild(guide);
   }
"""
source = source.replace(anchor, injection + "\n   " + anchor, 1)

style = `
<style id="gld-dashboard-fundamental-alignment">
/* GLD_DASHBOARD_FUNDAMENTAL_ALIGNMENT_V1 — guidance only; existing forms, APIs and permissions are unchanged */
#moduleView .gld-fundamental-module-guide{margin:12px 0 16px;padding:14px 16px;border:1px solid #d9e3f0;border-left:4px solid #d6a63a;border-radius:11px;background:#f7f9fc;color:#263b56}
#moduleView .gld-fundamental-module-guide strong{display:block;margin-bottom:5px;color:#102b55;font-size:1rem}
#moduleView .gld-fundamental-module-guide p{margin:0 0 6px;line-height:1.5}
#moduleView .gld-fundamental-module-guide small{color:#52647b;font-weight:600}
@media(max-width:640px){#moduleView .gld-fundamental-module-guide{padding:12px}}
</style>
`;
const head = source.search(/<\\/head\\s*>/i);
if (head >= 0) source = source.slice(0, head) + style + source.slice(head);
else source = style + source;

const scripts = [...source.matchAll(/<script\\b[^>]*>([\\s\\S]*?)<\\/script>/gi)];
if (scripts.length !== 1) throw new Error(`Expected one inline dashboard script, found ${scripts.length}.`);
const check = Path("/tmp/gld-dashboard-fundamental-alignment.js");
check.write_text(scripts[0][1], encoding="utf-8");
subprocess.run(["node", "--check", str(check)], check=True);
view.write_text(source, encoding="utf-8");
print("GLD dashboard mission-purpose guide installed; JavaScript syntax OK.");
