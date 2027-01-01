from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

helper = r'''// GLD_MEDIA_MANAGER_SELECTOR_V2
function attachMediaManagerSelector(target,records,path){
 const sections={'/api/v1/admin/gallery':'gallery','/api/v1/admin/news':'news','/api/v1/admin/projects':'projects','/api/v1/admin/events':'events','/api/v1/admin/testimonies':'testimonies','/api/v1/admin/training/courses':'course','/api/v1/admin/missions':'mission','/api/v1/admin/youth-activities':'youth'};
 const section=sections[path];if(!section||!Array.isArray(records)||!records.length)return;
 const panel=document.createElement('div');panel.className='admin-form';panel.dataset.mediaManage='selector';
 const label=document.createElement('label');label.textContent='Choisir un élément pour gérer les photos';
 const select=document.createElement('select');
 records.forEach(record=>{const option=document.createElement('option');option.value=String(record.id);option.textContent=(record.title||record.name||section)+' (#'+record.id+')';select.appendChild(option);});
 const button=document.createElement('button');button.type='button';button.textContent='Gérer les photos';button.style.width='auto';
 button.addEventListener('click',()=>{const record=records.find(item=>String(item.id)===select.value);if(!record)return;const mediaPath=path;if(typeof window.gldOpenMediaManager==='function')window.gldOpenMediaManager(mediaPath,Number(record.id));else if(typeof openContentMediaManager==='function')openContentMediaManager(section,Number(record.id),record.title||record.name||section,!!record.is_minor);else alert('Le gestionnaire central des médias est indisponible.');});
 panel.append(label,select,button);target.prepend(panel);
}

'''
anchor = "function renderRecords(target,records,path){"
if source.count(anchor) != 1:
    raise SystemExit("Dashboard renderRecords function not found uniquely.")

if "function attachMediaManagerSelector(" not in source:
    source = source.replace(anchor, helper + anchor, 1)

# Publish the helper on window so every dashboard callback resolves the same function.
assignment = "window.attachMediaManagerSelector=attachMediaManagerSelector;"
if assignment not in source:
    helper_end = source.find(anchor)
    if helper_end < 0:
        raise SystemExit("renderRecords anchor disappeared before helper assignment.")
    source = source[:helper_end] + assignment + "\n" + source[helper_end:]

start = source.index(anchor)
tail = source[start + len(anchor):]
next_function = re.search(r'\n(?:async\s+)?function\s+[A-Za-z_$][\w$]*\s*\(', tail)
if not next_function:
    raise SystemExit("Could not find renderRecords function boundary.")
segment_end = start + len(anchor) + next_function.start()
close = source.rfind("\n}", start, segment_end)
if close < 0:
    raise SystemExit("Could not locate renderRecords closing brace.")
render_body = source[start:close]
call = "if(typeof window.attachMediaManagerSelector==='function')window.attachMediaManagerSelector(target,records,path);"
legacy_call = "attachMediaManagerSelector(target,records,path);"
if legacy_call in source and call not in source:
    source = source.replace(legacy_call, call, 1)
if call not in render_body:
    source = source[:close] + "\n " + call + source[close:]

if "function attachMediaManagerSelector(" not in source or call not in source[start:source.index("\n}", start)+2]:
    raise SystemExit("Media selector definition/call verification failed.")

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one dashboard inline script, found {len(scripts)}.")
check = Path("/tmp/gld-dashboard-media-selector-v2.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)

# Disable stale GET responses across dashboard lists after create/update operations.
api_old = "const api=async(path,opts={})=>fetch(path,{...opts,headers:"
api_new = "const api=async(path,opts={})=>fetch(path,{cache:'no-store',...opts,headers:"
if api_old in source and api_new not in source:
    source = source.replace(api_old, api_new, 1)

# Normalize Laravel paginator and common API collection envelopes.
rows_pattern = re.compile(r"function rowsFrom\(payload\)\s*\{.*?\n\}", re.S)
rows_replacement = """function rowsFrom(payload){
 if(Array.isArray(payload)) return payload;
 const candidates=[payload?.data,payload?.items,payload?.records,payload?.results,payload?.projects,payload?.activities];
 for(const value of candidates){
  if(Array.isArray(value)) return value;
  if(value&&typeof value==='object'){
   for(const nested of [value.data,value.items,value.records,value.results]){
    if(Array.isArray(nested)) return nested;
   }
  }
 }
 if(payload?.data&&typeof payload.data==='object') return [payload.data];
 if(payload&&typeof payload==='object'&&!('current_page' in payload)&&!('total' in payload)) return [payload];
 return [];
}"""
if rows_pattern.search(source):
    source, count = rows_pattern.subn(rows_replacement, source, count=1)
    if count != 1: raise SystemExit("Could not safely normalize dashboard list responses.")
else:
    raise SystemExit("rowsFrom function missing; refusing list normalization.")

view.write_text(source, encoding="utf-8")
print("GLD media selector v2: function definition and renderRecords call verified; JavaScript syntax OK.")
