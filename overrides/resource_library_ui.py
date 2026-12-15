from pathlib import Path
import sys

root = Path(sys.argv[1])

# Add a named private-disk alias for legacy resource-file rows and keep new
# attachments on the existing persistent Railway volume configured by media overlay.
fs = root / 'config/filesystems.php'
s = fs.read_text(encoding='utf-8')
local = "        'local' => ['driver' => 'local', 'root' => storage_path('app/private'), 'serve' => true, 'throw' => false, 'report' => false],\n"
if "'private' =>" not in s:
    if local not in s:
        raise SystemExit('GLD resources: filesystem local disk anchor missing')
    s = s.replace(local, local + "        'private' => ['driver' => 'local', 'root' => storage_path('app/private'), 'serve' => false, 'throw' => false, 'report' => false],\n", 1)
fs.write_text(s, encoding='utf-8')

# The existing /data volume is mounted by Railway. Only the directory itself is
# chowned at startup; existing user files are never recursively rewritten.
ep = root / 'docker/entrypoint.sh'
s = ep.read_text(encoding='utf-8')
marker = '# GLD private resource media volume'
if marker not in s:
    anchor = 'mkdir -p storage/framework/cache storage/framework/sessions storage/framework/views storage/logs bootstrap/cache\n'
    if anchor not in s:
        raise SystemExit('GLD resources: entrypoint storage anchor missing')
    s = s.replace(anchor, anchor + marker + '\nmkdir -p /data/gld-media\nchown www-data:www-data /data/gld-media\nchmod 0770 /data/gld-media\n', 1)
ep.write_text(s, encoding='utf-8')

# Secure resource attachment endpoint. Files remain private until the resource
# itself has passed the existing GLD publication workflow.
controller = root / 'app/Http/Controllers/Api/V1/Admin/ResourceFileController.php'
controller.parent.mkdir(parents=True, exist_ok=True)
controller.write_text(r'''<?php
namespace App\Http\Controllers\Api\V1\Admin;
use App\Http\Controllers\Controller;
use App\Models\Resource;
use App\Models\ResourceFile;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;
use Symfony\Component\HttpFoundation\StreamedResponse;
class ResourceFileController extends Controller {
 private const MIME_TYPES=['application/pdf','image/jpeg','image/png','image/webp','image/gif','audio/mpeg','audio/mp4','audio/ogg','audio/wav','audio/x-wav','video/mp4','video/webm'];
 public function store(Request $request,Resource $resource):JsonResponse {
  abort_if($resource->status==='published',422,'Une ressource publiée ne peut plus recevoir de fichiers.');
  $data=$request->validate(['files'=>['required','array','min:1','max:10'],'files.*'=>['required','file','max:15360']]);
  abort_if($resource->files()->count()+count($data['files'])>50,422,'Maximum de 50 fichiers par ressource.');$saved=[];
  foreach($data['files'] as $file){$mime=$file->getMimeType()?:'application/octet-stream';abort_unless(in_array($mime,self::MIME_TYPES,true),422,'Format de fichier non autorisé : '.$file->getClientOriginalName());$path=$file->store('resources/'.$resource->id,'gld_media');
   try{$record=ResourceFile::create(['resource_id'=>$resource->id,'file_role'=>'main','storage_disk'=>'gld_media','file_path'=>$path,'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),'mime_type'=>$mime,'file_size'=>$file->getSize(),'checksum_sha256'=>hash_file('sha256',$file->getRealPath()),'uploaded_by'=>$request->user()->id]);$saved[]=['id'=>$record->id,'name'=>$record->original_filename,'mime_type'=>$mime,'size'=>$record->file_size];}
   catch(\Throwable $error){Storage::disk('gld_media')->delete($path);throw $error;}
  }
  return response()->json(['message'=>'Fichiers associés à la ressource.','files'=>$saved],201);
 }
 public function adminDownload(Resource $resource,ResourceFile $file):StreamedResponse {
  abort_unless((int)$file->resource_id===(int)$resource->id,404);abort_unless(Storage::disk($file->storage_disk)->exists($file->file_path),404);
  return Storage::disk($file->storage_disk)->download($file->file_path,$file->original_filename,['Content-Type'=>$file->mime_type,'X-Content-Type-Options'=>'nosniff','Cache-Control'=>'private, no-store']);
 }
 public function publicDownload(ResourceFile $file):StreamedResponse {
  $resource=$file->resource;abort_unless($resource&&$resource->status==='published'&&$resource->visibility==='public',404);abort_unless(Storage::disk($file->storage_disk)->exists($file->file_path),404);
  return Storage::disk($file->storage_disk)->download($file->file_path,$file->original_filename,['Content-Type'=>$file->mime_type,'X-Content-Type-Options'=>'nosniff']);
 }
}
''', encoding='utf-8')

# Register upload under manage-resources; public downloads are guarded by status
# and visibility in the controller.
routes = root / 'routes/api.php'
s = routes.read_text(encoding='utf-8')
imp = 'use App\\Http\\Controllers\\Api\\V1\\Admin\\ResourceFileController;'
if imp not in s:
    anchor = 'use App\\Http\\Controllers\\Api\\V1\\Admin\\InternationalReportController;'
    if anchor not in s:
        raise SystemExit('GLD resources: API import anchor missing')
    s = s.replace(anchor, anchor + '\n' + imp, 1)
public_anchor = "    Route::get('/resources/{slug}', [PublicResourceController::class, 'show']);"
public_route = "    Route::get('/public/resource-files/{file}', [ResourceFileController::class, 'publicDownload'])->whereNumber('file')->name('gld.public.resource-file');"
if 'gld.public.resource-file' not in s:
    if public_anchor not in s:
        raise SystemExit('GLD resources: public resource route anchor missing')
    s = s.replace(public_anchor, public_anchor + '\n' + public_route, 1)
admin_anchor = "            Route::post('/', [ResourceController::class, 'store']);"
admin_routes = "            Route::post('/{resource}/files', [ResourceFileController::class, 'store']);\n            Route::get('/{resource}/files/{file}', [ResourceFileController::class, 'adminDownload'])->whereNumber('file');"
if 'ResourceFileController::class, \'store\'' not in s:
    if admin_anchor not in s:
        raise SystemExit('GLD resources: admin resource route anchor missing')
    s = s.replace(admin_anchor, admin_anchor + '\n' + admin_routes, 1)
routes.write_text(s, encoding='utf-8')

# Include safe attachment metadata in the admin list (model hides storage path/hash).
rc = root / 'app/Http/Controllers/Api/V1/Resources/ResourceController.php'
s = rc.read_text(encoding='utf-8')
old = "Resource::with(['category', 'uploader'])->latest();"
new = "Resource::with(['category', 'uploader', 'files'])->latest();"
if new not in s:
    if old not in s:
        raise SystemExit('GLD resources: admin list eager-load anchor missing')
    s = s.replace(old, new, 1)
rc.write_text(s, encoding='utf-8')

# Public resource responses expose a download URL only for resources already
# returned by the public published/public query.
pc = root / 'app/Http/Controllers/Api/V1/Resources/PublicResourceController.php'
s = pc.read_text(encoding='utf-8')
s = s.replace("->with(['category', 'translations'])", "->with(['category', 'translations', 'files'])", 1)
old = "        return response()->json($query->latest('published_on')->paginate(24));"
new = """        $page = $query->latest('published_on')->paginate(24);
        $page->getCollection()->each(function ($resource) {
            $resource->files->each(fn ($file) => $file->setAttribute('download_url', route('gld.public.resource-file', ['file' => $file->id])));
        });
        return response()->json($page);"""
if new not in s:
    if old not in s:
        raise SystemExit('GLD resources: public list response anchor missing')
    s = s.replace(old, new, 1)
old = "        return response()->json(['resource' => $resource]);"
new = """        $resource->files->each(fn ($file) => $file->setAttribute('download_url', route('gld.public.resource-file', ['file' => $file->id])));
        return response()->json(['resource' => $resource]);"""
if new not in s:
    if old not in s:
        raise SystemExit('GLD resources: public detail response anchor missing')
    s = s.replace(old, new, 1)
pc.write_text(s, encoding='utf-8')

# Dashboard UI: category creation/assignment, file attachments, edit and archive.
view = root / 'resources/views/dashboard.blade.php'
s = view.read_text(encoding='utf-8')
old = "'/api/v1/admin/resources':{title:'Créer une ressource',fields:[['title','Titre','text',true],['description','Description','textarea'],['resource_type','Type','select',true,['document','audio','video','image','publication','tool','other']],['language','Langue (code)','text',true],['visibility','Visibilité','select',true,['public','restricted','private']],['author_name','Auteur','text'],['publisher_name','Éditeur','text'],['published_on','Date de publication','date']]},"
new = "'/api/v1/admin/resources':{title:'Créer une ressource',fields:[['title','Titre','text',true],['category_id','Catégorie','select',false,[]],['description','Description','textarea'],['resource_type','Type','select',true,['document','audio','video','image','publication','tool','other']],['language','Langue (code)','text',true],['visibility','Visibilité','select',true,['public','restricted','private']],['author_name','Auteur','text'],['publisher_name','Éditeur','text'],['published_on','Date de publication','date']]},\n  '/api/v1/admin/resources/categories':{title:'Créer une catégorie',fields:[['name','Nom de la catégorie','text',true],['description','Description','textarea'],['parent_id','Catégorie parente','select',false,[]],['sort_order','Ordre d’affichage','number']]},"
if new not in s:
    if old not in s:
        raise SystemExit('GLD resources: resource form configuration anchor missing')
    s = s.replace(old, new, 1)

anchor = " box.querySelector('.create-record-form').addEventListener('submit',async e=>{"
extra = """  if(['/api/v1/admin/resources','/api/v1/admin/resources/categories'].includes(path)){
   const select=box.querySelector('select[name="category_id"],select[name="parent_id"]');
   if(select){api('/api/v1/admin/resources/categories').then(r=>r.json()).then(d=>{const rows=rowsFrom(d);select.innerHTML='<option value="">Aucune catégorie</option>'+rows.map(c=>'<option value="'+Number(c.id)+'">'+escapeHtml(c.name)+'</option>').join('');}).catch(()=>{select.innerHTML='<option value="">Catégories indisponibles</option>';});}
  }
  if(path==='/api/v1/admin/resources'){
   const field=document.createElement('div');field.className='field';
   field.innerHTML='<label>Fichiers à joindre (PDF, images, audio ou vidéo)</label><input type="file" name="gld_resource_files" multiple accept=".pdf,.jpg,.jpeg,.png,.webp,.gif,.mp3,.m4a,.ogg,.wav,.mp4,.webm"><small>10 fichiers maximum, 15 Mo chacun. Les fichiers restent privés jusqu’à la publication.</small>';
   box.querySelector('.form-grid').appendChild(field);
  }
"""
if 'name="gld_resource_files"' not in s:
    if anchor not in s:
        raise SystemExit('GLD resources: create form event anchor missing')
    s = s.replace(anchor, extra + anchor, 1)

# A failed upload leaves its draft ID on the form so retry never duplicates a resource.
tick = chr(96)
old_handler = """   try{const r=await api(path,{method:'POST',body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||~Erreur __RSTATUS__~);feedback.className='form-feedback success';feedback.textContent='Enregistré. Le contenu reste soumis au circuit de validation GLD.';form.reset();const listHost=form.closest('.card').querySelector('#moduleLists');if(listHost){listHost.querySelectorAll(':scope > .section').forEach(el=>el.remove());const moduleKey=window.currentModuleKey;const cfgs=moduleViews[moduleKey]||[];await Promise.all(cfgs.map(([label,p])=>loadModuleList(label,p,listHost,moduleKey)));}}
""".replace('~', tick).replace('__RSTATUS__', '$'+'{r.status}')
new_handler = """   try{
    let id=form.dataset.pendingResourceId?Number(form.dataset.pendingResourceId):null;
    if(!id){const r=await api(path,{method:'POST',body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Erreur '+r.status);const record=d.resource||d;if(path==='/api/v1/admin/resources'&&record.id){id=Number(record.id);form.dataset.pendingResourceId=String(id);}}
    else if(path==='/api/v1/admin/resources'){const r=await api(path+'/'+id,{method:'PATCH',body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Erreur '+r.status);}
    const files=form.elements.namedItem('gld_resource_files')?.files;
    if(path==='/api/v1/admin/resources'&&files?.length){if(!id)throw new Error('Le brouillon est enregistré, mais son identifiant est introuvable.');const fd=new FormData();for(const file of files)fd.append('files[]',file);const headers={'Accept':'application/json'};const token=localStorage.getItem(tokenKey);if(token)headers.Authorization='Bearer '+token;const upload=await fetch(path+'/'+id+'/files',{method:'POST',headers,body:fd});const result=await upload.json().catch(()=>({}));if(!upload.ok)throw new Error((result.message||Object.values(result.errors||{}).flat().join(' ')||'Erreur '+upload.status)+' Le brouillon #'+id+' est conservé. Corrige les fichiers puis réessaie.');}
    delete form.dataset.pendingResourceId;feedback.className='form-feedback success';feedback.textContent='Enregistré. Les fichiers sont associés à la ressource. Le contenu reste soumis au circuit de validation GLD.';form.reset();const listHost=form.closest('.card').querySelector('#moduleLists');if(listHost){listHost.querySelectorAll(':scope > .section').forEach(el=>el.remove());const moduleKey=window.currentModuleKey;const cfgs=moduleViews[moduleKey]||[];await Promise.all(cfgs.map(([label,p])=>loadModuleList(label,p,listHost,moduleKey)));}
   }
"""
if new_handler not in s:
    if old_handler not in s:
        raise SystemExit('GLD resources: create form submit handler anchor missing')
    s = s.replace(old_handler, new_handler, 1)

old_actions = " if(path==='/api/v1/admin/resources'&&['draft','archived'].includes(status))add('Soumettre','submit');\n if(path==='/api/v1/admin/resources'&&status==='pending_review')add('Approuver publication','approve');"
new_actions = "  if(path==='/api/v1/admin/resources'&&['draft','archived'].includes(status)){add('Modifier','edit');add('Soumettre','submit');}\n  if(path==='/api/v1/admin/resources'&&status!=='archived')add('Archiver','archive');\n  if(path==='/api/v1/admin/resources'&&status==='pending_review')add('Approuver publication','approve');"
if new_actions not in s:
    if old_actions not in s:
        raise SystemExit('GLD resources: resource action buttons anchor missing')
    s = s.replace(old_actions, new_actions, 1)

old_route = " else if(path==='/api/v1/admin/resources'){url="+tick+"/api/v1/admin/resources/"+'$'+'{id}/'+'$'+"{action==='approve'?'review':action}"+tick+";if(action==='approve')body={decision:'publish'};}"
new_route = " else if(path==='/api/v1/admin/resources'){url=action==='approve'||action==='archive'?"+tick+"/api/v1/admin/resources/"+'$'+'{id}/review'+tick+":"+tick+"/api/v1/admin/resources/"+'$'+'{id}/'+'$'+'{action}'+tick+";if(action==='approve')body={decision:'publish'};if(action==='archive')body={decision:'archive'};}"
if new_route not in s:
    if old_route not in s:
        raise SystemExit('GLD resources: resource action route anchor missing')
    s = s.replace(old_route, new_route, 1)

s = s.replace('  const record=d.mission||d.project||d;\n', '   const record=d.mission||d.project||d.resource||d;\n', 1)
old_fill = "  fields.forEach(([name,,type])=>{const el=form.elements.namedItem(name);if(!el)return;let value=record[name];if(value===null||value===undefined)return;if(type==='date')el.value=String(value).slice(0,10);else el.value=value;});"
new_fill = """   if(path==='/api/v1/admin/resources'){
    const select=form.elements.namedItem('category_id');
    if(select){const r=await api('/api/v1/admin/resources/categories');const d=await r.json();if(!r.ok)throw new Error(d.message||'Impossible de charger les catégories.');const rows=rowsFrom(d);select.innerHTML='<option value="">Aucune catégorie</option>'+rows.map(c=>'<option value="'+Number(c.id)+'">'+escapeHtml(c.name)+'</option>').join('');}
    const files=record.files||[];const info=document.createElement('div');info.className='field';info.style.gridColumn='1/-1';info.innerHTML='<label>Fichiers déjà associés</label>'+(files.length?files.map(f=>'<p>'+escapeHtml(f.original_filename||('Fichier #'+f.id))+' · '+escapeHtml(f.mime_type||'')+' · '+Math.ceil(Number(f.file_size||0)/1024)+' Ko</p>').join(''):'<p class="status">Aucun fichier joint.</p>');form.querySelector('.form-grid').appendChild(info);
   }
  fields.forEach(([name,,type])=>{const el=form.elements.namedItem(name);if(!el)return;let value=record[name];if(value===null||value===undefined)return;if(type==='date')el.value=String(value).slice(0,10);else el.value=value;});"""
if new_fill not in s:
    if old_fill not in s:
        raise SystemExit('GLD resources: record editor preload anchor missing')
    s = s.replace(old_fill, new_fill, 1)

view.write_text(s, encoding='utf-8')
print('GLD Resources & Library overlay installed.')
