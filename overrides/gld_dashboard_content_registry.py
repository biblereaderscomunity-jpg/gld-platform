from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD content registry: dashboard source missing.")
source = view.read_text(encoding="utf-8")
marker = "GLD_DASHBOARD_CONTENT_REGISTRY_V1"
if marker in source:
    print("GLD dashboard content registry already installed.")
    raise SystemExit(0)

# The base dashboard uses one shared lazy list renderer. Add explicit, visible
# consultation tabs to every editorial module without replacing existing tabs.
anchor = re.compile(r"(^\s*const configs\s*=\s*[^;\n]+;\s*)", re.M)
matches = list(anchor.finditer(source))
if len(matches) != 1:
    raise SystemExit(f"GLD content registry: expected one module config declaration, found {len(matches)}.")

injection = r"""
 // GLD_DASHBOARD_CONTENT_REGISTRY_V1
 const gldModuleIdentity=String(m.key||'')+' '+String(m.label||'');
 const gldRegistryEntries=[
  {match:/project|projet/i,label:'Fiches enregistrées',path:'/api/v1/admin/projects'},
  {match:/gallery|galerie|realisation|réalisation/i,label:'Réalisations enregistrées',path:'/api/v1/admin/gallery'},
  {match:/mission/i,label:'Missions enregistrées',path:'/api/v1/admin/missions'},
  {match:/youth|jeunesse/i,label:'Répertoire des activités',path:'/api/v1/admin/youth-activities'},
  {match:/resource|ressource/i,label:'Ressources enregistrées',path:'/api/v1/admin/resources'},
  {match:/news|actualit|communication/i,label:'Actualités enregistrées',path:'/api/v1/admin/news'},
  {match:/event|événement/i,label:'Événements enregistrés',path:'/api/v1/admin/events'},
  {match:/testimon|témoignage/i,label:'Témoignages enregistrés',path:'/api/v1/admin/testimonies'}
 ];
 const gldRegistry=gldRegistryEntries.find(entry=>entry.match.test(gldModuleIdentity));
 if(gldRegistry&&!configs.some(entry=>Array.isArray(entry)&&entry[1]===gldRegistry.path)){
  configs.unshift([gldRegistry.label,gldRegistry.path]);
 }
"""
m = matches[0]
source = source[:m.end()] + injection + source[m.end():]

# Keep the new tab within the same one-section-at-a-time navigation and use
# only the existing authenticated admin endpoints and existing list renderer.
scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"GLD content registry: expected one dashboard script, found {len(scripts)}.")
check = Path("/tmp/gld-dashboard-content-registry.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)

view.write_text(source, encoding="utf-8")
print("GLD dashboard content registry installed; JavaScript syntax OK.")
