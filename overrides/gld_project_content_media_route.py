from pathlib import Path
import re
import sys

root=Path(sys.argv[1])
routes=root/'routes/api.php'
source=routes.read_text(encoding='utf-8')
marker='GLD_PROJECT_CONTENT_MEDIA_POST_V1'
if marker not in source:
    pattern=re.compile(r"Route::post\((['\"])/admin/media/events/\{contentId\}\1.*?;",re.S)
    matches=list(pattern.finditer(source))
    if len(matches)!=1:
        raise SystemExit(f'Expected one generic events media upload route to clone, found {len(matches)}.')
    route=matches[0].group(0)
    project_route=route.replace('/admin/media/events/{contentId}','/admin/media/projects/{contentId}')
    project_route=project_route.replace("'events'","'projects'").replace('"events"','"projects"')
    if project_route==route:
        raise SystemExit('Project route clone did not change its URI.')
    source=source[:matches[0].end()]+ "\\n    "+project_route+" // "+marker + source[matches[0].end():]
    routes.write_text(source,encoding='utf-8')
print('Generic project media upload route installed using the same secured content-media workflow as events.')
