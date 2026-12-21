from pathlib import Path

path = Path("/tmp/gld_content_media_workflow.py")
source = path.read_text(encoding="utf-8")
start = source.find(' render_anchor="target.innerHTML=')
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
    media_action = """ const mediaSections={'/api/v1/admin/gallery':'gallery','/api/v1/admin/news':'news','/api/v1/admin/projects':'projects','/api/v1/admin/events':'events','/api/v1/admin/testimonies':'testimonies'};
 const mediaSection=mediaSections[path];
 if(mediaSection)actions.push('<button type="button" data-media-manage="'+mediaSection+'" data-id="'+Number(id)+'" data-title="'+escapeHtml(record.title||record.name||mediaSection)+'" data-minor="'+(record.is_minor?'1':'0')+'">Gérer les photos</button>');
"""
    s = s.replace(action_anchor, media_action + action_anchor, 1)
    binding = " target.querySelectorAll('[data-row-action]').forEach(b=>b.addEventListener('click',()=>runRowAction(b)));"
    binding_new = binding + "\n target.querySelectorAll('[data-media-manage]').forEach(b=>b.addEventListener('click',()=>openContentMediaManager(b.dataset.mediaManage,Number(b.dataset.id),b.dataset.title,b.dataset.minor==='1')));"
    if s.count(binding) != 1:
        raise SystemExit("Dashboard row-action event binding anchor missing or ambiguous.")
    s = s.replace(binding, binding_new, 1)
'''
source = source[:start] + replacement + source[end:]
path.write_text(source, encoding="utf-8")
print("GLD media workflow now uses the existing row-action builder; table markup is preserved.")
