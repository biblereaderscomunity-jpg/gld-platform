from pathlib import Path
import re
import sys

root=Path(sys.argv[1])
routes_dir=root/'routes'
marker='GLD_PROJECT_CONTENT_MEDIA_POST_V1'
workflow=Path('/tmp/gld_content_media_workflow.py')
if workflow.exists():
    for line_no,line in enumerate(workflow.read_text(encoding='utf-8').splitlines(),1):
        if 'ContentMediaController' in line or 'Route::' in line or 'media' in line and ('section' in line or 'events' in line or 'projects' in line):
            print(f'GLD_CONTENT_WORKFLOW:{line_no}:{line.strip()[:260]}')
matches=[]
for route_file in routes_dir.rglob('*.php'):
    source=route_file.read_text(encoding='utf-8')
    for method_start in [m.start() for m in re.finditer('Route::post', source)]:
        method_end=source.find(';', method_start)
        if method_end < 0:
            continue
        candidate=source[method_start:method_end+1]
        if 'media' in candidate and 'events' in candidate and 'contentId' in candidate:
            matches.append((route_file, source, method_start, method_end, candidate))
if len(matches)!=1:
    candidates=[]
    for route_file in routes_dir.rglob('*.php'):
        for line_no,line in enumerate(route_file.read_text(encoding='utf-8').splitlines(),1):
            if 'ContentMediaController' in line or 'media' in line and ('section' in line or 'contentId' in line):
                candidates.append(f'{route_file.relative_to(root)}:{line_no}:{line.strip()[:240]}')
    raise SystemExit(f'Expected one generic events media upload route to clone, found {len(matches)}. Candidates: {candidates[:12]}')
route_file,source,method_start,method_end,route=matches[0]
project_route=route.replace('/admin/media/events/{contentId}','/admin/media/projects/{contentId}')
project_route=project_route.replace("'events'","'projects'").replace('"events"','"projects"')
if project_route==route:
    raise SystemExit('Project route clone did not change its URI.')
source=source[:method_end+1]+"\n    "+project_route+" // "+marker+source[method_end+1:]
route_file.write_text(source,encoding='utf-8')
print('Generic project media upload route installed using the same secured content-media workflow as events.')
