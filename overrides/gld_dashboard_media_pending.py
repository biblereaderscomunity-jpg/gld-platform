from pathlib import Path
import re
import subprocess

root = Path('/src/app')
view = root / 'resources/views/dashboard.blade.php'
source = view.read_text(encoding='utf-8')
marker = 'GLD_DASHBOARD_PENDING_MEDIA_V1'
if marker in source:
    print('GLD pending-media manager already installed.')
    raise SystemExit(0)

sections_old = "const sections={'/api/v1/admin/gallery':'gallery','/api/v1/admin/news':'news','/api/v1/admin/projects':'projects','/api/v1/admin/events':'events','/api/v1/admin/testimonies':'testimonies','/api/v1/admin/training/courses':'course'};"
sections_new = "const sections={'/api/v1/admin/gallery':'gallery','/api/v1/admin/news':'news','/api/v1/admin/projects':'projects','/api/v1/admin/events':'events','/api/v1/admin/testimonies':'testimonies','/api/v1/admin/training/courses':'course','/api/v1/admin/missions':'mission','/api/v1/admin/youth-activities':'youth'};"
if source.count(sections_old) != 1:
    raise SystemExit('Dashboard media selector section map missing or ambiguous.')
source = source.replace(sections_old, sections_new, 1)

click_old = "button.addEventListener('click',()=>{const record=records.find(item=>String(item.id)===select.value);if(record)openContentMediaManager(section,Number(record.id),record.title||record.name||section,!!record.is_minor);});"
click_new = """button.addEventListener('click',()=>{
 const record=records.find(item=>String(item.id)===select.value);if(!record)return;
 if(section==='mission'||section==='youth'||section==='course'){
  if(typeof gldOpenMediaManager!=='function'){alert('Le gestionnaire des médias n’est pas disponible.');return;}
  const path=section==='mission'?'/api/v1/admin/missions':section==='youth'?'/api/v1/admin/youth-activities':'/api/v1/admin/training/courses';
  gldOpenMediaManager(path,Number(record.id));
 }else openContentMediaManager(section,Number(record.id),record.title||record.name||section,!!record.is_minor);
});"""
if source.count(click_old) != 1:
    raise SystemExit('Dashboard media selector action missing or ambiguous.')
source = source.replace(click_old, click_new, 1)

source = source.replace('Choisir un élément pour gérer les photos', 'Choisir une fiche pour consulter les médias en attente')
source = source.replace('Gérer les photos', 'Médias en attente')
if 'gldMediaConfig' not in source:
    raise SystemExit('MediaAsset configuration missing from dashboard; refusing to add a nonfunctional button.')

manager_anchor = 'async function gldOpenMediaManager(path,id){'
if source.count(manager_anchor) != 1:
    raise SystemExit('Unified media manager function missing or ambiguous.')
config = """// GLD_DASHBOARD_PENDING_MEDIA_V1
if(typeof gldMediaConfig!=='undefined'){
 gldMediaConfig['/api/v1/admin/missions']={type:'mission',url:id=>'/api/v1/admin/media/mission/'+Number(id)};
 gldMediaConfig['/api/v1/admin/youth-activities']={type:'youth',url:id=>'/api/v1/admin/media/youth/'+Number(id)};
 gldMediaConfig['/api/v1/admin/training/courses']={type:'course',url:id=>'/api/v1/admin/media/course/'+Number(id)};
}
"""
source = source.replace(manager_anchor, config + manager_anchor, 1)

scripts = re.findall(r'<script\b[^>]*>(.*?)</script>', source, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f'Expected one dashboard inline script, found {len(scripts)}.')
check = Path('/tmp/gld-dashboard-pending-media.js')
check.write_text(scripts[0], encoding='utf-8')
subprocess.run(['node', '--check', str(check)], check=True)
view.write_text(source, encoding='utf-8')
print('Pending media manager now covers Missions, Youth and Formation using the existing authenticated preview and approval workflow.')
print('Existing media records are preserved; youth public delivery remains subject to existing safeguards.')
print('Dashboard JavaScript syntax OK.')
