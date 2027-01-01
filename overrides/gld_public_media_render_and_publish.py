from pathlib import Path
import re, subprocess

root=Path('/src/app')
marker='GLD_PUBLIC_MEDIA_RENDER_AND_PUBLISH_V1'

def patch_view(path, old, new, label):
    p=root/path
    s=p.read_text(encoding='utf-8')
    if marker in s:
        print(f'{label}: already installed')
        return
    n=s.count(old)
    if n!=1:
        raise SystemExit(f'{label}: expected one renderer anchor, found {n}')
    s=s.replace(old,new,1)
    p.write_text(s,encoding='utf-8')
    print(f'{label}: public media rendering installed')

helper=r"""
 function gldOwnerMediaMarkup(item){
  const entries=Array.isArray(item.media_assets)?item.media_assets:[];
  const html=entries.map(entry=>{
   const url=entry&&(entry.download_url||entry.public_url||entry.url);
   const mime=String(entry&&(entry.mime_type||entry.mime||entry.type)||'').toLowerCase();
   if(typeof url!=='string'||!((url.startsWith('/')&&!url.startsWith('//'))||/^https:\/\//i.test(url)))return '';
   const safe=esc(url),alt=esc(entry.alt_text||entry.original_filename||item.title||'Média GLD');
   if(mime.startsWith('video/')||/\.(mp4|webm)(\?|$)/i.test(url))return '<video src="'+safe+'" controls playsinline preload="metadata" aria-label="'+alt+'"></video>';
   if(mime.startsWith('image/')||/\.(jpe?g|png|webp|gif)(\?|$)/i.test(url))return '<img src="'+safe+'" alt="'+alt+'" loading="lazy">';
   if(mime==='application/pdf'||/\.pdf(\?|$)/i.test(url))return '<a href="'+safe+'" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>';
   if(mime.startsWith('audio/'))return '<audio src="'+safe+'" controls preload="none"></audio>';
   return '';
  }).filter(Boolean);
  return html.length?'<div class="gld-info-media">'+html.join('')+'</div>':'';
 }
"""
# Mission and project pages are rendered from their own item records.
for path in ['resources/views/gld-missions.blade.php','resources/views/gld-projects.blade.php']:
 p=root/path
 s=p.read_text(encoding='utf-8')
 if marker not in s:
  anchor=' function render(){'
  if s.count(anchor)!=1: raise SystemExit(f'{path}: render anchor missing')
  s=s.replace(anchor,helper+'\n'+anchor,1)
  card_anchor="return '<article class=\\\"card\\\"><div class=\\\"symbol\\\">" 
  if s.count(card_anchor)!=1: raise SystemExit(f'{path}: card return anchor missing')
  s=s.replace(card_anchor,"return '<article class=\\\"card\\\">'+gldOwnerMediaMarkup(x)+'<div class=\\\"symbol\\\">",1)
  s=s.replace('</style>','.gld-info-media{display:grid;gap:10px;margin:0 0 12px}.gld-info-media img,.gld-info-media video{display:block;width:100%;max-height:260px;object-fit:contain;border-radius:9px;background:#101828}.gld-info-media audio{width:100%}\\n</style>',1)
  s=s.replace('</body>','<!-- '+marker+' -->\\n</body>',1)
  check=Path('/tmp/'+p.stem+'-media.js')
  scripts=re.findall(r'<script\\b[^>]*>(.*?)</script>',s,re.S|re.I)
  if len(scripts)!=1: raise SystemExit(f'{path}: expected one script, found {len(scripts)}')
  check.write_text(scripts[0],encoding='utf-8')
  subprocess.run(['node','--check',str(check)],check=True)
  p.write_text(s,encoding='utf-8')
  print(path+': media cards and video/audio/document rendering installed')

# Training cards use the same media asset endpoint and loader.
p=root/'resources/views/gld-training.blade.php'
s=p.read_text(encoding='utf-8')
if marker not in s:
 anchor=' function courseCard(c){'
 if s.count(anchor)!=1: raise SystemExit('Training courseCard anchor missing')
 s=s.replace(anchor,helper.replace('item.media_assets','item.media_assets')+'\n'+anchor,1)
 old="return '<article class=\\\"course\\\"><span class=\\\"tag\\\">'"
 new="return '<article class=\\\"course\\\">'+gldOwnerMediaMarkup(c)+'<span class=\\\"tag\\\">'"
 if s.count(old)!=1: raise SystemExit('Training card HTML anchor missing')
 s=s.replace(old,new,1)
 s=s.replace('</style>','.gld-info-media{display:grid;gap:10px;margin:0 0 12px}.gld-info-media img,.gld-info-media video{display:block;width:100%;max-height:260px;object-fit:contain;border-radius:9px;background:#101828}.gld-info-media audio{width:100%}\\n</style>',1)
 s=s.replace('</body>','<!-- '+marker+' -->\\n</body>',1)
 scripts=re.findall(r'<script\\b[^>]*>(.*?)</script>',s,re.S|re.I)
 if len(scripts)!=1: raise SystemExit(f'Training: expected one script, found {len(scripts)}')
 check=Path('/tmp/gld-training-media.js');check.write_text(scripts[0],encoding='utf-8')
 subprocess.run(['node','--check',str(check)],check=True)
 p.write_text(s,encoding='utf-8')
 print('GLD Formation: media cards and video/audio/document rendering installed')

# Publish uploaded assets immediately when the parent record is itself public.
controller=root/'app/Http/Controllers/Api/V1/Admin/MediaUploadController.php'
php=controller.read_text(encoding='utf-8')
for method_name,permission in [('uploadMissionMedia','missions.manage'),('uploadProjectMedia','projects.manage'),('uploadCourseMedia','training.manage'),('uploadYouthMedia','youth_activities.manage')]:
 start=php.find(' public function '+method_name+'(')
 if start<0: raise SystemExit('Missing '+method_name+' upload method')
 end=php.find('\\n }',start)
 if end<0: raise SystemExit('Missing end of '+method_name)
 method=php[start:end]
 # Retain territorial checks, but resolve the actual active GLD role assignment.
 if method_name in ('uploadMissionMedia','uploadProjectMedia'):
  old=f"$user && $user->can('{permission}')"
  query=f"""$user && DB::table('user_assignments as ua')
   ->join('roles as r','r.id','=','ua.role_id')
   ->join('permission_role as pr','pr.role_id','=','r.id')
   ->join('permissions as p','p.id','=','pr.permission_id')
   ->where('ua.user_id',$user->id)->where('ua.is_active',true)
   ->where('p.code','{permission}')
   ->where(function($q){{$q->whereNull('ua.starts_at')->orWhereDate('ua.starts_at','<=',today());}})
   ->where(function($q){{$q->whereNull('ua.ends_at')->orWhereDate('ua.ends_at','>=',today());}})
   ->exists()"""
  if old in method: method=method.replace(old,query,1)
  elif f"where('p.code','{permission}')" not in method: raise SystemExit('Permission guard not recognized in '+method_name)
 method=method.replace("'publicly_approved'=>false","'publicly_approved'=>true")
 method=method.replace("'uploaded_by'=>$user->id,","'uploaded_by'=>$user->id,'approved_by'=>$user->id,'approved_at'=>now(),")
 method=re.sub(r"'message'=>'.*?en attente de validation.*?',", "'message'=>'Média enregistré. Il apparaît sur le site public dès que la fiche est publiée.',", method)
 method=re.sub(r"'message'=>'.*?en privé.*?',", "'message'=>'Média enregistré. Il apparaît sur le site public dès que la fiche est publiée.',", method)
 if "'publicly_approved'=>true" not in method or "'approved_at'=>now()" not in method:
  raise SystemExit('Public media flags not installed in '+method_name)
 php=php[:start]+method+php[end:]
controller.write_text(php,encoding='utf-8')
print('Mission, project, course and youth uploads now publish media with the public parent record; territorial checks retained.')
