from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "/src/app")
marker = "GLD_PUBLIC_MEDIA_ENDPOINT_LOADING_V1"

def patch(path, replacements):
    file = root / path
    if not file.is_file():
        raise SystemExit(f"GLD media loader: missing {path}")
    source = file.read_text(encoding="utf-8")
    if marker in source:
        print(f"Already patched: {path}")
        return
    for old, new, label in replacements:
        count = source.count(old)
        if count != 1:
            raise SystemExit(f"{path}: expected exactly one anchor for {label}; found {count}")
        source = source.replace(old, new, 1)
    media_css = "<style>\n.gld-info-media{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:10px;margin:0 0 14px}.gld-info-media img,.gld-info-media video{display:block;width:100%;max-height:260px;aspect-ratio:16/9;object-fit:contain;border-radius:9px;background:#101828}.gld-info-media a{display:inline-block;padding:9px 12px;border-radius:8px;background:#edf3fb;color:#234f85;font-weight:750}\n</style>\n" if path.endswith("gld-info.blade.php") else ""
    source = source.replace("</body>", media_css + f"<!-- {marker} -->\n</body>", 1)
    file.write_text(source, encoding="utf-8")
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, re.S | re.I)
    if scripts:
        check = Path("/tmp/gld-media-loader-check.js")
        check.write_text(scripts[-1], encoding="utf-8")
        subprocess.run(["node", "--check", str(check)], check=True)
    print(f"Installed public media loading: {path}")

owner_loader = r"""
 async function loadGldOwnerMedia(records,ownerType){
  await Promise.all(records.map(async item=>{
   if(!item||!item.id)return;
   try{
    const response=await fetch('/api/v1/public/'+ownerType+'/'+encodeURIComponent(item.id)+'/media',{
     cache:'no-store',signal:AbortSignal.timeout(8000),headers:{Accept:'application/json'}
    });
    if(!response.ok)return;
    const payload=await response.json();
    const media=Array.isArray(payload)?payload:(Array.isArray(payload.data)?payload.data:Array.isArray(payload.data?.data)?payload.data.data:[]);
    item.media_assets=media;
   }catch(error){console.warn('GLD public media unavailable:',ownerType,item.id,error);}
  }));
 }
"""

patch("resources/views/gld-missions.blade.php", [
    (" const list=d=>Array.isArray(d)?d:Array.isArray(d.data)?d.data:Array.isArray(d.data?.data)?d.data.data:[];",
     " const list=d=>Array.isArray(d)?d:Array.isArray(d.data)?d.data:Array.isArray(d.data?.data)?d.data.data:[];\n" + owner_loader,
     "mission media loader"),
    ("country.innerHTML='<option value=\"\">Tous les pays</option>'+countries.map(x=>'<option value=\"'+esc(x)+'\">'+esc(x)+'</option>').join('');render();}",
     "country.innerHTML='<option value=\"\">Tous les pays</option>'+countries.map(x=>'<option value=\"'+esc(x)+'\">'+esc(x)+'</option>').join('');render();loadGldOwnerMedia(items,'mission').then(render);}",
     "mission media request"),
])

patch("resources/views/gld-projects.blade.php", [
    (" const list=d=>Array.isArray(d)?d:Array.isArray(d.data)?d.data:Array.isArray(d.data?.data)?d.data.data:[];",
     " const list=d=>Array.isArray(d)?d:Array.isArray(d.data)?d.data:Array.isArray(d.data?.data)?d.data.data:[];\n" + owner_loader,
     "project media loader"),
    ("country.innerHTML='<option value=\"\">Tous les pays</option>'+countries.map(x=>'<option value=\"'+esc(x)+'\">'+esc(x)+'</option>').join('');render();}",
     "country.innerHTML='<option value=\"\">Tous les pays</option>'+countries.map(x=>'<option value=\"'+esc(x)+'\">'+esc(x)+'</option>').join('');render();loadGldOwnerMedia(items,'project').then(render);}",
     "project media request"),
])

course_render = r"""
 function renderCourseRows(items){
  list.innerHTML=items.length?items.map(courseCard).join(''):'<div class="notice">Aucune formation publiée pour le moment. Revenez bientôt.</div>';
  list.querySelectorAll('[data-course]').forEach(b=>b.addEventListener('click',()=>openForm(items.find(c=>c.code===b.dataset.course))));
 }
"""
patch("resources/views/gld-training.blade.php", [
    (" const labels={biblical:'Formation biblique',practical:'Formation pratique',operational:'Formation opérationnelle',in_person:'Présentiel',online:'En ligne',hybrid:'Hybride'};",
     " const labels={biblical:'Formation biblique',practical:'Formation pratique',operational:'Formation opérationnelle',in_person:'Présentiel',online:'En ligne',hybrid:'Hybride'};\n" + owner_loader.replace("loadGldOwnerMedia","loadGldOwnerMedia") + course_render,
     "course media loader"),
    ("list.innerHTML=items.length?items.map(courseCard).join(''):'<div class=\"notice\">Aucune formation publiée pour le moment. Revenez bientôt.</div>';list.querySelectorAll('[data-course]').forEach(b=>b.addEventListener('click',()=>openForm(items.find(c=>c.code===b.dataset.course))));}",
     "renderCourseRows(items);loadGldOwnerMedia(items,'course').then(()=>renderCourseRows(items));}",
     "course media request"),
])

info_loader = r"""
 function gldInfoMediaMarkup(item){
  const entries=Array.isArray(item.media_assets)?item.media_assets:[];
  const media=entries.map(entry=>{
   const url=entry&&(entry.download_url||entry.public_url||entry.url);
   const mime=String(entry&&(entry.mime_type||entry.mime||entry.type)||'').toLowerCase();
   if(typeof url!=='string'||!((url.startsWith('/')&&!url.startsWith('//'))||/^https:\/\//i.test(url)))return '';
   const safe=esc(url),alt=esc(entry.alt_text||entry.original_filename||item.title||'Média GLD');
   if(mime.startsWith('video/')||/\.(mp4|webm)(\?|$)/i.test(url))return '<video src="'+safe+'" controls playsinline preload="metadata" aria-label="'+alt+'"></video>';
   if(mime.startsWith('image/')||/\.(jpe?g|png|webp|gif)(\?|$)/i.test(url))return '<img src="'+safe+'" alt="'+alt+'" loading="lazy">';
   if(mime==='application/pdf'||/\.pdf(\?|$)/i.test(url))return '<a href="'+safe+'" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>';
   return '';
  }).filter(Boolean);
  if(!media.length)return '';
  return '<div class="gld-info-media">'+media.join('')+'</div>';
 }
 async function loadGldInfoMedia(records,kind){
  const ownerType=({news:'news',event:'event',mission:'mission',testimony:'testimony',activity:'youth',gallery:'gallery'})[kind];
  if(!ownerType)return;
  await Promise.all(records.map(async item=>{
   if(!item||!item.id)return;
   try{
    const response=await fetch('/api/v1/public/'+ownerType+'/'+encodeURIComponent(item.id)+'/media',{cache:'no-store',signal:AbortSignal.timeout(8000),headers:{Accept:'application/json'}});
    if(!response.ok)return;
    const payload=await response.json();
    item.media_assets=Array.isArray(payload)?payload:(Array.isArray(payload.data)?payload.data:Array.isArray(payload.data?.data)?payload.data.data:[]);
   }catch(error){console.warn('GLD INFO media unavailable:',ownerType,item.id,error);}
  }));
 }
"""
patch("resources/views/gld-info.blade.php", [
    (" function card(x,kind){", info_loader + "\n function card(x,kind){"),
    ("  let media=image?'<img src=\"'+esc(image)+'\" alt=\"\" loading=\"lazy\" style=\"width:100%;height:170px;object-fit:cover;border-radius:9px;margin-bottom:12px\">':'';",
     "  let media=gldInfoMediaMarkup(x)+(image&&!gldInfoMediaMarkup(x)?'<img src=\"'+esc(image)+'\" alt=\"\" loading=\"lazy\" style=\"width:100%;height:170px;object-fit:cover;border-radius:9px;margin-bottom:12px\">':'');"),
    ("   el.innerHTML=items.length?items.slice(0,6).map(x=>card(x,f.kind)).join(''):'<div class=\"notice\">'+esc(f.empty)+'</div>';",
     "   el.innerHTML=items.length?items.slice(0,6).map(x=>card(x,f.kind)).join(''):'<div class=\"notice\">'+esc(f.empty)+'</div>';\n   if(items.length)loadGldInfoMedia(items.slice(0,6),f.kind).then(()=>{el.innerHTML=items.slice(0,6).map(x=>card(x,f.kind)).join('');});"),
])
print("GLD public media endpoint loader installed for Missions, Projects, Formation and GLD INFO.");
