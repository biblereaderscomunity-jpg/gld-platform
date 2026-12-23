from pathlib import Path
import gzip

path = Path("/tmp/gld_content_media_workflow.py.gz")
source = gzip.decompress(path.read_bytes()).decode("utf-8")
start = "if 'data-media-manage' not in s:"
end = "    s=s.replace(action_anchor,action_new,1)"
if source.count(start) != 1 or source.count(end) != 1:
    raise SystemExit("GLD media workflow patch block changed; refusing unsafe rewrite.")
a = source.index(start)
b = source.index(end, a) + len(end)
replacement = """if 'data-media-manage' not in s:
    if s.count(render_anchor)==1:
        s=s.replace(render_anchor,render_new,1)
        action_anchor=" target.querySelectorAll('[data-row-action]').forEach(b=>b.addEventListener('click',()=>runRowAction(b)));"
        action_new=action_anchor+"\\n target.querySelectorAll('[data-media-manage]').forEach(b=>b.addEventListener('click',()=>openContentMediaManager(b.dataset.mediaManage,Number(b.dataset.id),b.dataset.title,b.dataset.minor==='1')));"
        if s.count(action_anchor)!=1: raise SystemExit('Media manager action binding anchor mismatch.')
        s=s.replace(action_anchor,action_new,1)
    elif "data-gld-media-open" in s:
        action_anchor=" target.querySelectorAll('[data-gld-media-open]').forEach(b=>b.addEventListener('click',()=>gldOpenMediaManager(b.dataset.gldMediaPath,Number(b.dataset.gldMediaOpen))));"
        action_new=" target.querySelectorAll('[data-gld-media-open]').forEach(b=>b.addEventListener('click',()=>{const sections={'/api/v1/admin/gallery':'gallery','/api/v1/admin/news':'news','/api/v1/admin/projects':'projects','/api/v1/admin/events':'events','/api/v1/admin/testimonies':'testimonies'};const row=records.find(r=>Number(r.id)===Number(b.dataset.gldMediaOpen));const section=sections[b.dataset.gldMediaPath];if(section)openContentMediaManager(section,Number(b.dataset.gldMediaOpen),row?.title||row?.name||section,!!row?.is_minor);}));"
        if s.count(action_anchor)!=1: raise SystemExit('Existing GLD media button binding anchor mismatch.')
        s=s.replace(action_anchor,action_new,1)
    else:
        raise SystemExit('No compatible GLD media action anchor found; refusing to disable media management.')"""
source = source[:a] + replacement + source[b:]
path.write_bytes(gzip.compress(source.encode("utf-8"), compresslevel=9, mtime=0))
print("GLD media workflow adapted to the existing dashboard media button.")
