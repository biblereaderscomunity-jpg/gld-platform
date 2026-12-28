from pathlib import Path
import re
import sys

root=Path(sys.argv[1])
routes_dir=root/'routes'
marker='GLD_PROJECT_CONTENT_MEDIA_POST_V1'
pattern=re.compile(r"Route::post\\s*\\(\\s*(['\\\"])/admin/media/events/\\{contentId\\}\\1.*?;",re.S)
matches=[]
for route_file in routes_dir.rglob('*.php'):
    source=route_file.read_text(encoding='utf-8')
    for match in pattern.finditer(source):
        matches.append((route_file,source,match))
if len(matches)!=1:
    candidates=[]
    for route_file in routes_dir.rglob('*.php'):
        for line_no,line in enumerate(route_file.read_text(encoding='utf-8').splitlines(),1):
            if 'Route::post' in line and 'media' in line and ('events' in line or 'contentId' in line):
                candidates.append(f'{route_file.relative_to(root)}:{line_no}:{line.strip()[:220]}')
    raise SystemExit(f'Expected one generic events media upload route to clone, found {len(matches)}. Candidates: {candidates[:8]}')
route_file,source,match=matches[0]
route=match.group(0)
project_route=route.replace('/admin/media/events/{contentId}','/admin/media/projects/{contentId}')
project_route=project_route.replace("'events'","'projects'").replace('"events"','"projects"')
if project_route==route:
    raise SystemExit('Project route clone did not change its URI.')
source=source[:match.end()]+"\\n    "+project_route+" // "+marker+source[match.end():]
route_file.write_text(source,encoding='utf-8')
print('Generic project media upload route installed using the same secured content-media workflow as events.')
