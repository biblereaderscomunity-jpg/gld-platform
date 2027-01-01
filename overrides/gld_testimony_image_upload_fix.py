from pathlib import Path
import re
import subprocess

root = Path('/src/app')
view = root / 'resources/views/dashboard.blade.php'
source = view.read_text(encoding='utf-8')
marker = 'GLD_TESTIMONY_IMAGE_UPLOAD_FIX_V1'
if marker in source:
    print('GLD testimony image upload fix already installed.')
    raise SystemExit(0)

old_route = "gldMediaConfig['/api/v1/admin/testimonies']={type:'testimony',url:id=>'/api/v1/admin/media/testimony/'+Number(id)};"
new_route = "gldMediaConfig['/api/v1/admin/testimonies']={type:'testimony',url:id=>'/api/v1/admin/media/testimonies/'+Number(id)};"
if source.count(old_route) != 1:
    raise SystemExit(f'Expected one testimony upload route config; found {source.count(old_route)}.')
source = source.replace(old_route, new_route, 1)

old_change = "input.addEventListener('change',()=>{"
new_change = "input.addEventListener('change',event=>{event.stopPropagation();"
if source.count(old_change) != 1:
    raise SystemExit(f'Expected one media file change handler; found {source.count(old_change)}.')
source = source.replace(old_change, new_change, 1)

if "form.addEventListener('submit',async ev=>{ev.preventDefault();" not in source:
    raise SystemExit('AJAX upload submit guard is missing; refusing an unsafe patch.')

source = source.replace('</script>', f'/* {marker} */\\n</script>', 1)
scripts = re.findall(r'<script\\b[^>]*>(.*?)</script>', source, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f'Expected one inline dashboard script, found {len(scripts)}.')
check = Path('/tmp/gld-testimony-image-upload.js')
check.write_text(scripts[0], encoding='utf-8')
subprocess.run(['node', '--check', str(check)], check=True)
view.write_text(source, encoding='utf-8')
print('Testimony image upload route corrected; file selection no longer bubbles to dashboard handlers.')
print('AJAX submit guard and dashboard JavaScript syntax verified.')
