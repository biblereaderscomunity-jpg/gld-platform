from pathlib import Path
import re
import subprocess

root = Path('/src/app')
view = root / 'resources/views/dashboard.blade.php'
source = view.read_text(encoding='utf-8')
marker = 'GLD_DASHBOARD_PENDING_MEDIA_V2'
if marker in source:
    print('GLD pending-media manager v2 already installed.')
    raise SystemExit(0)

# The current selector is v2 and no longer uses the legacy section-map/click
# snippets. Register the unified media endpoints directly, without rewriting
# the selector or its helper function.
manager_anchor = 'async function gldOpenMediaManager(path,id){'
if source.count(manager_anchor) != 1:
    raise SystemExit('Unified media manager function missing or ambiguous.')
config = """// GLD_DASHBOARD_PENDING_MEDIA_V2
if(typeof gldMediaConfig!=='undefined'){
 gldMediaConfig['/api/v1/admin/gallery']={type:'gallery',url:id=>'/api/v1/admin/media/gallery/'+Number(id)};
 gldMediaConfig['/api/v1/admin/news']={type:'news',url:id=>'/api/v1/admin/media/news/'+Number(id)};
 gldMediaConfig['/api/v1/admin/projects']={type:'project',url:id=>'/api/v1/admin/media/project/'+Number(id)};
 gldMediaConfig['/api/v1/admin/events']={type:'event',url:id=>'/api/v1/admin/media/event/'+Number(id)};
 gldMediaConfig['/api/v1/admin/testimonies']={type:'testimony',url:id=>'/api/v1/admin/media/testimony/'+Number(id)};
 gldMediaConfig['/api/v1/admin/missions']={type:'mission',url:id=>'/api/v1/admin/media/mission/'+Number(id)};
 gldMediaConfig['/api/v1/admin/youth-activities']={type:'youth',url:id=>'/api/v1/admin/media/youth/'+Number(id)};
 gldMediaConfig['/api/v1/admin/training/courses']={type:'course',url:id=>'/api/v1/admin/media/course/'+Number(id)};
}
"""
source = source.replace(manager_anchor, config + manager_anchor, 1)
scripts = re.findall(r'<script\\b[^>]*>(.*?)</script>', source, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f'Expected one dashboard inline script, found {len(scripts)}.')
check = Path('/tmp/gld-dashboard-pending-media-v2.js')
check.write_text(scripts[0], encoding='utf-8')
subprocess.run(['node', '--check', str(check)], check=True)
view.write_text(source, encoding='utf-8')
print('Unified pending-media endpoint configuration installed; dashboard JavaScript syntax OK.')
