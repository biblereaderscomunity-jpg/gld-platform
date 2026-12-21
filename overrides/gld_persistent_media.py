from pathlib import Path
import re, sys
root=Path(sys.argv[1])
p=root/'config/filesystems.php'; s=p.read_text()
anchor="        'local' => ['driver' => 'local', 'root' => storage_path('app/private'), 'serve' => true, 'throw' => false, 'report' => false],\n"
if "'gld_media' =>" not in s:
    if anchor not in s: raise SystemExit('local disk anchor missing')
    s=s.replace(anchor,anchor+"        'gld_media' => ['driver' => env('GLD_MEDIA_DRIVER', 'local'), 'root' => env('GLD_MEDIA_ROOT', env('APP_ENV') === 'production' ? '/data/gld-media' : storage_path('app/private/gld-media')), 'key' => env('AWS_ACCESS_KEY_ID'), 'secret' => env('AWS_SECRET_ACCESS_KEY'), 'region' => env('AWS_REGION', env('AWS_DEFAULT_REGION', 'us-east-1')), 'bucket' => env('AWS_BUCKET'), 'endpoint' => env('AWS_ENDPOINT_URL_S3'), 'use_path_style_endpoint' => env('AWS_USE_PATH_STYLE_ENDPOINT', true), 'visibility' => 'private', 'throw' => true, 'report' => true],\\n",1)
p.write_text(s)

controller=root/'app/Http/Controllers/Api/V1/Admin/MediaUploadController.php'
controller.parent.mkdir(parents=True,exist_ok=True)
controller.write_text(r'''<?php
namespace App\Http\Controllers\Api\V1\Admin;
use App\Http\Controllers\Api\V1\Concerns\EnforcesTerritorialAccess;
use App\Http\Controllers\Controller;
use App\Models\GalleryItem;
use App\Models\Resource;
use App\Models\ResourceFile;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;
use Symfony\Component\HttpFoundation\StreamedResponse;
class MediaUploadController extends Controller {
 use EnforcesTerritorialAccess;
 private const MIME_TYPES=['image/jpeg','image/png','image/webp','image/gif','application/pdf','audio/mpeg','audio/mp4','audio/ogg','video/mp4','video/webm'];
 public function uploadResource(Request $request,Resource $resource){
  abort_if($resource->status==='published',422,'Une ressource publiée ne peut pas recevoir de nouveau fichier.');
  $request->validate(['files'=>['required','array','min:1','max:10'],'files.*'=>['required','file','max:15360']]);$saved=[];
  foreach($request->file('files') as $file){abort_unless(in_array($file->getMimeType(),self::MIME_TYPES,true),422,'Format de fichier non autorisé.');$path=$file->store('gld/resources/'.$resource->id,'gld_media');
   try{$record=ResourceFile::create(['resource_id'=>$resource->id,'file_role'=>'main','storage_disk'=>'gld_media','file_path'=>$path,'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),'mime_type'=>$file->getMimeType(),'file_size'=>$file->getSize(),'checksum_sha256'=>hash_file('sha256',$file->getRealPath()),'uploaded_by'=>$request->user()->id]);$saved[]=['id'=>$record->id,'name'=>$record->original_filename,'mime_type'=>$record->mime_type,'size'=>$record->file_size];}
   catch(\Throwable $e){Storage::disk('gld_media')->delete($path);throw $e;}
  }return response()->json(['message'=>'Fichiers enregistrés.','files'=>$saved],201);
 }
 public function uploadGallery(Request $request,GalleryItem $item){
  $this->assertRecord($request,$item);abort_unless(in_array($item->status,['draft','submitted'],true),422,'Cette réalisation n’accepte plus de médias.');
  $request->validate(['files'=>['required','array','min:1','max:10'],'files.*'=>['required','file','max:15360']]);$media=$item->media??[];
  abort_if(count($media)+count($request->file('files'))>20,422,'Maximum de 20 médias par réalisation.');
  foreach($request->file('files') as $file){abort_unless(in_array($file->getMimeType(),['image/jpeg','image/png','image/webp','image/gif'],true),422,'Format d’image non autorisé.');$path=$file->store('gld/gallery/'.$item->id,'gld_media');$media[]=['type'=>'image','url'=>url('/api/v1/public/gallery-media/'.$item->id.'/'.count($media)),'storage_path'=>$path,'disk'=>'gld_media','mime_type'=>$file->getMimeType(),'caption'=>Str::limit(basename($file->getClientOriginalName()),200,'')];}
  $item->update(['media'=>$media]);if(!$item->cover_url&&count($media))$item->update(['cover_url'=>$media[0]['url']]);return response()->json(['message'=>'Images enregistrées.','media'=>array_map(fn($m)=>['type'=>$m['type'],'url'=>$m['url'],'caption'=>$m['caption']??''],$media)],201);
 }
 public function resourceFile(ResourceFile $file):StreamedResponse{$resource=$file->resource;abort_unless($resource&&$resource->status==='published'&&$resource->visibility==='public',404);abort_unless(Storage::disk($file->storage_disk)->exists($file->file_path),404);return Storage::disk($file->storage_disk)->response($file->file_path,$file->original_filename,['Content-Type'=>$file->mime_type,'X-Content-Type-Options'=>'nosniff']);}
 public function galleryFile(int $itemId,int $index):StreamedResponse{$item=GalleryItem::query()->findOrFail($itemId);abort_unless($item->status==='published',404);$entry=($item->media??[])[$index]??null;abort_unless(is_array($entry)&&($entry['type']??null)==='image'&&!empty($entry['storage_path']),404);$disk=$entry['disk']??'gld_media';abort_unless(Storage::disk($disk)->exists($entry['storage_path']),404);return Storage::disk($disk)->response($entry['storage_path'],'image',['Content-Type'=>$entry['mime_type']??'application/octet-stream','X-Content-Type-Options'=>'nosniff']);}
}
''','utf-8')

routes=root/'routes/api.php'; s=routes.read_text()
imp='use App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController;'
if imp not in s:
 a='use App\\Http\\Controllers\\Api\\V1\\Admin\\InternationalReportController;'
 if a not in s: raise SystemExit('controller import anchor missing')
 s=s.replace(a,a+'\n'+imp,1)
a="    Route::get('/resources/{slug}', [PublicResourceController::class, 'show']);"
if "'/public/resource-files/" not in s:
 if a not in s: raise SystemExit('public resource route anchor missing')
 s=s.replace(a,a+"\n    Route::get('/public/resource-files/{file}', [MediaUploadController::class, 'resourceFile'])->whereNumber('file');\n    Route::get('/public/gallery-media/{itemId}/{index}', [MediaUploadController::class, 'galleryFile'])->whereNumber('itemId')->whereNumber('index');",1)
a="            Route::post('/', [ResourceController::class, 'store']);"
if 'uploadResource' not in s:
 if a not in s: raise SystemExit('resource route anchor missing')
 s=s.replace(a,a+"\n            Route::post('/{resource}/files', [MediaUploadController::class, 'uploadResource']);",1)
a="            Route::post('/gallery', [GalleryManagementController::class, 'store']);"
if 'uploadGallery' not in s:
 if a not in s: raise SystemExit('gallery route anchor missing')
 s=s.replace(a,a+"\n            Route::post('/gallery/{item}/media', [MediaUploadController::class, 'uploadGallery']);",1)
routes.write_text(s)

view=root/'resources/views/dashboard.blade.php'; s=view.read_text()
needle=" box.querySelector('.create-record-form').addEventListener('submit',async e=>{"
if 'name="gld_media_files"' not in s:
 picker=""" if(['/api/v1/admin/resources','/api/v1/admin/gallery'].includes(path)){const field=document.createElement('div');field.className='field';const gallery=path==='/api/v1/admin/gallery';field.innerHTML='<label>'+(gallery?'Photos de la réalisation':'Fichiers de la ressource')+' (10 fichiers maximum, 15 Mo chacun)</label><input type="file" name="gld_media_files" multiple '+(gallery?'accept="image/jpeg,image/png,image/webp,image/gif"':'accept="image/jpeg,image/png,image/webp,image/gif,application/pdf,audio/mpeg,audio/mp4,audio/ogg,video/mp4,video/webm"')+'><small>Les fichiers restent privés avant publication.</small>';box.querySelector('.form-grid').appendChild(field);}\n"""
 if needle not in s: raise SystemExit('form submit anchor missing')
 s=s.replace(needle,picker+needle,1)
pattern=r"try\{const r=await api\(path,\{method:'POST',body:JSON\.stringify\(payload\)\}\);.*?await Promise\.all\(cfgs\.map\(\(\[label,p\]\)=>loadModuleList\(label,p,listHost,moduleKey\)\)\);\}\}"
replacement="""try{let d={};if(form.dataset.pendingRecordId){d={id:Number(form.dataset.pendingRecordId)};}else{const r=await api(path,{method:'POST',body:JSON.stringify(payload)});d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Erreur '+r.status);const created=d.resource||d;if(created.id)form.dataset.pendingRecordId=String(created.id);}
   const selectedFiles=form.elements.namedItem('gld_media_files')?.files;
   if(selectedFiles?.length){const record=d.resource||d;const recordId=record.id||Number(form.dataset.pendingRecordId);if(!recordId)throw new Error('Identifiant du brouillon absent.');const fd=new FormData();for(const file of selectedFiles)fd.append('files[]',file);const uploadPath=path==='/api/v1/admin/resources'?path+'/'+recordId+'/files':'/api/v1/admin/gallery/'+recordId+'/media';const upload=await fetch(uploadPath,{method:'POST',headers:{'Accept':'application/json','Authorization':'Bearer '+localStorage.getItem(tokenKey)},body:fd});const uploaded=await upload.json().catch(()=>({}));if(!upload.ok)throw new Error((uploaded.message||Object.values(uploaded.errors||{}).flat().join(' ')||'Échec du transfert ('+upload.status+')')+' Brouillon #'+recordId+' conservé; resélectionne les fichiers pour terminer l’envoi.');}
   delete form.dataset.pendingRecordId;feedback.className='form-feedback success';feedback.textContent='Enregistré. Les fichiers sont associés au brouillon. Le contenu reste soumis au circuit de validation GLD.';form.reset();const listHost=form.closest('.card').querySelector('#moduleLists');if(listHost){listHost.querySelectorAll(':scope > .section').forEach(el=>el.remove());const moduleKey=window.currentModuleKey;const cfgs=moduleViews[moduleKey]||[];await Promise.all(cfgs.map(([label,p])=>loadModuleList(label,p,listHost,moduleKey)));}}"""
s,n=re.subn(pattern,replacement,s,count=1,flags=re.S)
if n!=1: raise SystemExit('Could not replace draft form submit handler.')
view.write_text(s)

entry=root/'docker/entrypoint.sh'; s=entry.read_text()
marker='# GLD persistent media volume permissions'
if marker not in s:
 lines=s.splitlines(keepends=True)
 if not lines or not lines[0].startswith('#!'): raise SystemExit('Entrypoint shebang missing')
 lines.insert(1,marker+'\nmkdir -p /data/gld-media\nchown -R www-data:www-data /data/gld-media\n')
 entry.write_text(''.join(lines))
print('Installed GLD upload controller, routes and file picker; persistent /data storage configured.')
