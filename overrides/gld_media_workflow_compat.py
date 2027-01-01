from pathlib import Path

path = Path("/tmp/gld_content_media_workflow.py")
source = path.read_text(encoding="utf-8")
start = source.find('render_anchor="target.innerHTML=')
end_marker = "\n\n# Testimonies are managed by the dedicated workflow"
end = source.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("Cannot locate the brittle dashboard table replacement block.")

replacement = r'''
# Add photo-management buttons through the existing row action builder.
# This is independent of the dashboard table's exact HTML template.
if 'data-media-manage' not in s:
    action_lines = [line for line in s.splitlines() if line.strip().startswith("return actions.length?")]
    if len(action_lines) != 1:
        raise SystemExit("Dashboard actionButtons return anchor missing or ambiguous.")
    action_anchor = action_lines[0]
    media_action = """ const mediaSections={'/api/v1/admin/gallery':'gallery','/api/v1/admin/news':'news','/api/v1/admin/projects':'projects','/api/v1/admin/events':'events','/api/v1/admin/testimonies':'testimonies','/api/v1/admin/missions':'mission','/api/v1/admin/youth-activities':'youth','/api/v1/admin/training/courses':'course'};
 const mediaSection=mediaSections[path];
 if(mediaSection)actions.push('<button type="button" data-media-manage="'+mediaSection+'" data-id="'+Number(id)+'" data-title="'+escapeHtml(record.title||record.name||mediaSection)+'" data-minor="'+(record.is_minor?'1':'0')+'">Gérer les médias</button>');
"""
    s = s.replace(action_anchor, media_action + action_anchor, 1)
    binding = " target.querySelectorAll('[data-row-action]').forEach(b=>b.addEventListener('click',()=>runRowAction(b)));"
    binding_new = binding + "\n target.querySelectorAll('[data-media-manage]').forEach(b=>b.addEventListener('click',()=>{const paths={gallery:'/api/v1/admin/gallery',news:'/api/v1/admin/news',projects:'/api/v1/admin/projects',events:'/api/v1/admin/events',testimonies:'/api/v1/admin/testimonies',mission:'/api/v1/admin/missions',youth:'/api/v1/admin/youth-activities',course:'/api/v1/admin/training/courses'};const path=paths[b.dataset.mediaManage];if(path&&typeof gldOpenMediaManager==='function')gldOpenMediaManager(path,Number(b.dataset.id));else if(path)alert('Le gestionnaire unifié des médias n’est pas disponible.');}));"
    if s.count(binding) != 1:
        raise SystemExit("Dashboard row-action event binding anchor missing or ambiguous.")
    s = s.replace(binding, binding_new, 1)
'''
source = source[:start] + replacement + source[end:]
path.write_text(source, encoding="utf-8")
print("GLD media workflow now uses the existing row-action builder; table markup is preserved.")
