from pathlib import Path
import re, sys
root=Path(sys.argv[1])
# The later gld_neon_s3.py overlay owns filesystem configuration. Do not bind uploads to a local disk here.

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
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Str;
use Symfony\Component\HttpFoundation\Response;
class MediaUploadController extends Controller {
 use EnforcesTerritorialAccess;
 private const MIME_TYPES=['image/jpeg','image/png','image/webp','image/gif','application/pdf','audio/mpeg','audio/mp4','audio/ogg','video/mp4','video/webm'];
 public function uploadResource(Request $request,Resource $resource){
  $this->assertRecord($request,$resource);
  // Les ressources sont destinées à la bibliothèque publique : autoriser l'ajout de médias après publication.
  $request->validate(['files'=>['required','array','min:1','max:10'],'files.*'=>['required','file','max:102400']]);$saved=[];
  foreach($request->file('files') as $file){abort_unless(in_array($file->getMimeType(),self::MIME_TYPES,true),422,'Format de fichier non autorisé.');$path=$file->store('gld/resources/'.$resource->id,'gld_media');
   try{$record=ResourceFile::create(['resource_id'=>$resource->id,'file_role'=>'main','storage_disk'=>'gld_media','file_path'=>$path,'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),'mime_type'=>$file->getMimeType(),'file_size'=>$file->getSize(),'checksum_sha256'=>hash_file('sha256',$file->getRealPath()),'uploaded_by'=>$request->user()->id]);
    // Associer aussi le média au flux public : ResourceFile seul n'est pas lu par l'API publique des médias.
    $isCover=str_starts_with($file->getMimeType(),'image/') && !\Illuminate\Support\Facades\DB::table('gld_media_assets')->where('owner_type','resource')->where('owner_id',$resource->id)->where('is_cover',true)->exists();
    $assetId=\Illuminate\Support\Facades\DB::table('gld_media_assets')->insertGetId(['owner_type'=>'resource','owner_id'=>$resource->id,'disk'=>'gld_media','file_path'=>$path,'mime_type'=>$file->getMimeType(),'file_size'=>$file->getSize(),'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),'alt_text'=>$resource->title,'is_cover'=>$isCover,'publicly_approved'=>true,'uploaded_by'=>$request->user()->id,'approved_by'=>$request->user()->id,'approved_at'=>now(),'created_at'=>now(),'updated_at'=>now()]);
    $saved[]=['id'=>$record->id,'media_asset_id'=>$assetId,'name'=>$record->original_filename,'mime_type'=>$record->mime_type,'size'=>$record->file_size,'url'=>url('/api/v1/public/media/'.$assetId),'cover_url'=>$isCover?url('/api/v1/public/media/'.$assetId):null];}
   catch(\Throwable $e){Storage::disk('gld_media')->delete($path);throw $e;}
  }return response()->json(['message'=>'Fichiers enregistrés.','files'=>$saved],201);
 }
 public function uploadGallery(Request $request,GalleryItem $item){
  $this->assertRecord($request,$item);
  $request->validate(['files'=>['required','array','min:1','max:10'],'files.*'=>['required','file','max:15360']]);$media=$item->media??[];
  abort_if(count($media)+count($request->file('files'))>20,422,'Maximum de 20 médias par réalisation.');
  foreach($request->file('files') as $file){$mime=$file->getMimeType();abort_unless(in_array($mime,['image/jpeg','image/png','image/webp','image/gif','video/mp4','video/webm','application/pdf'],true),422,'Format de média non autorisé.');$type=str_starts_with($mime,'image/')?'image':(str_starts_with($mime,'video/')?'video':'document');$path=$file->store('gld/gallery/'.$item->id,'gld_media');$caption=Str::limit(basename($file->getClientOriginalName()),200,'');$isCover=$type==='image' && !DB::table('gld_media_assets')->where('owner_type','gallery')->where('owner_id',$item->id)->where('is_cover',true)->exists();$assetId=DB::table('gld_media_assets')->insertGetId(['owner_type'=>'gallery','owner_id'=>$item->id,'disk'=>'gld_media','file_path'=>$path,'mime_type'=>$mime,'file_size'=>$file->getSize(),'original_filename'=>$caption,'alt_text'=>$item->title,'is_cover'=>$isCover,'publicly_approved'=>true,'uploaded_by'=>$request->user()->id,'approved_by'=>$request->user()->id,'approved_at'=>now(),'created_at'=>now(),'updated_at'=>now()]);$media[]=['type'=>$type,'url'=>url('/api/v1/public/media/'.$assetId),'asset_id'=>$assetId,'storage_path'=>$path,'disk'=>'gld_media','mime_type'=>$mime,'caption'=>$caption];}
  $item->update(['media'=>$media]);if(!$item->cover_url){$cover=collect($media)->first(fn($m)=>($m['type']??null)==='image');if($cover)$item->update(['cover_url'=>$cover['url']]);}return response()->json(['message'=>'Médias enregistrés.','media'=>array_map(fn($m)=>['type'=>$m['type'],'url'=>$m['url'],'caption'=>$m['caption']??''],$media)],201);
 }
 public function publicOwnerMedia(string $ownerType,int $ownerId){
  // Accept the public youth-activities URL alias while keeping the canonical media owner type.
  if($ownerType==='youth-activities')$ownerType='youth';
  $map=[
   'mission'=>['missions','published',false],
   'project'=>['projects','published',true],
   'gallery'=>['gallery_items','published',false],
   'youth'=>['youth_activities','approved',false],
   'course'=>['courses','published',false],
   'event'=>['gld_events','published',false],
   'news'=>['news_articles','published',false],
   'testimony'=>['testimonies','published',false],
  ];
  abort_unless(isset($map[$ownerType]),404);
  [$table,$status,$publicFlag]=$map[$ownerType];
  $owner=\Illuminate\Support\Facades\DB::table($table)->where('id',$ownerId)->where('status',$status);
  if($publicFlag)$owner->where('is_public',true);
  if(in_array($ownerType,['news','testimony'],true))$owner->where('visibility','public');
  if($ownerType==='testimony'){
   $owner->where('consent_status','approved')->whereNotNull('consent_document_path')
    ->where(function($q){$q->where('is_minor',false)->orWhere(function($minor){$minor->where('is_minor',true)->whereNotNull('guardian_consent_path');});});
  }
  // GLD publication uses the content status and the media publication flag; no separate youth guarantee workflow.
  abort_unless($owner->exists(),404);
  $assets=\Illuminate\Support\Facades\DB::table('gld_media_assets')
   ->where('owner_type',$ownerType)->where('owner_id',$ownerId)->where('publicly_approved',true)
   ->orderByDesc('is_cover')->orderBy('id')
   ->get(['id','mime_type','file_size','original_filename','alt_text','is_cover']);
  $rows=$assets->map(fn($asset)=>[
   'id'=>$asset->id,'mime_type'=>$asset->mime_type,'file_size'=>$asset->file_size,
   'original_filename'=>$asset->original_filename,'alt_text'=>$asset->alt_text,
   'is_cover'=>(bool)$asset->is_cover,'publicly_approved'=>true,
   'download_url'=>url('/api/v1/public/media/'.$asset->id)
  ])->values();
  // Merge approved files stored by the generic content-media workflow.
  $sectionMap=['project'=>'projects','gallery'=>'gallery','event'=>'events','news'=>'news','testimony'=>'testimonies'];
  $mediaSection=$sectionMap[$ownerType]??null;
  if($mediaSection){
   $isMinor=false;
   if($ownerType==='testimony')$isMinor=(bool)($owner->first(['is_minor'])->is_minor??false);
   $genericMedia=\Illuminate\Support\Facades\DB::table('gld_content_media')->where('section',$mediaSection)->where('content_id',$ownerId)->where('status','approved')->orderByDesc('is_cover')->orderBy('id')->get(['id','mime_type','file_size','original_filename','caption','is_cover','photo_consent_confirmed','guardian_photo_consent_confirmed']);
   foreach($genericMedia as $media){
    if($ownerType==='testimony'&&(!(bool)$media->photo_consent_confirmed||($isMinor&&!(bool)$media->guardian_photo_consent_confirmed)))continue;
    $rows->push(['id'=>$media->id,'mime_type'=>$media->mime_type,'file_size'=>$media->file_size,'original_filename'=>$media->original_filename,'alt_text'=>$media->caption,'is_cover'=>(bool)$media->is_cover,'publicly_approved'=>true,'download_url'=>url('/api/v1/public/media/'.$media->id)]);
   }
  }
  // Compatibilité avec les anciennes photos/vidéos conservées dans gallery_items.media.
  if($ownerType==='gallery'){
   $gallery=$owner->first(['media']);$entries=$gallery->media??[];
   if(is_string($entries))$entries=json_decode($entries,true)?:[];
   foreach((array)$entries as $index=>$entry){
    if(!is_array($entry)||empty($entry['type']))continue;
    $url=$entry['url']??url('/api/v1/public/gallery-media/'.$ownerId.'/'.$index);
    if($rows->contains(fn($row)=>($row['download_url']??null)===$url))continue;
    $rows->push(['id'=>$entry['asset_id']??null,'mime_type'=>$entry['mime_type']??null,'file_size'=>null,'original_filename'=>$entry['caption']??'Média GLD','alt_text'=>$entry['caption']??'Média GLD','is_cover'=>false,'publicly_approved'=>true,'type'=>$entry['type'],'download_url'=>$url]);
   }
  }
  return response()->json(['data'=>$rows->values()])->header('Cache-Control','public, max-age=60, stale-while-revalidate=300');
 }
 public function publicMediaAsset(int $assetId):Response{
  $asset=\Illuminate\Support\Facades\DB::table('gld_media_assets')->where('id',$assetId)->where('publicly_approved',true)->first();
  abort_unless($asset,404);
  $map=[
   'mission'=>['missions','published',false],
   'project'=>['projects','published',true],
   'gallery'=>['gallery_items','published',false],
   'youth'=>['youth_activities','approved',false],
   'course'=>['courses','published',false],
   'event'=>['gld_events','published',false],
   'news'=>['news_articles','published',false],
   'testimony'=>['testimonies','published',false],
   'resource'=>['resources','published',false],
  ];
  abort_unless(isset($map[$asset->owner_type]),404);
  [$table,$status,$publicFlag]=$map[$asset->owner_type];
  $owner=\Illuminate\Support\Facades\DB::table($table)->where('id',$asset->owner_id)->where('status',$status);
  if($publicFlag)$owner->where('is_public',true);
  if($asset->owner_type==='resource')$owner->where('visibility','public');
  if(in_array($asset->owner_type,['news','testimony'],true))$owner->where('visibility','public');
  if($asset->owner_type==='testimony'){
   $owner->where('consent_status','approved')->whereNotNull('consent_document_path')
    ->where(function($q){$q->where('is_minor',false)->orWhere(function($minor){$minor->where('is_minor',true)->whereNotNull('guardian_consent_path');});});
  }
  // Public media follows the published activity and its media publication flag; no additional youth guarantee gate.
  abort_unless($owner->exists(),404);
  abort_unless(!empty($asset->disk)&&!empty($asset->file_path),404);
  $disk=Storage::disk($asset->disk);
  // Neon S3 may report a false negative for exists() on private objects; video access is validated by its signed URL instead.
  if(!str_starts_with($asset->mime_type?:'', 'video/'))abort_unless($disk->exists($asset->file_path),404);
  $mime=$asset->mime_type?:'application/octet-stream';
  $filename=basename($asset->original_filename?:'gld-media');
  // Stream large video files directly from Neon Object Storage with a signed URL.
  // This avoids PHP/S3 exists() false negatives and preserves browser byte-range seeking.
  if(str_starts_with($mime,'video/')){
   try{
    $signedUrl=$disk->temporaryUrl($asset->file_path,now()->addHours(6),['ResponseContentType'=>$mime,'ResponseContentDisposition'=>'inline; filename="'.addslashes($filename).'"']);
    return redirect()->away($signedUrl,302,['Cache-Control'=>'no-store','X-Content-Type-Options'=>'nosniff']);
   }catch(\Throwable $e){report($e);abort(502,'Le stockage vidéo est temporairement indisponible.');}
  }
  $servePath=$asset->file_path;
  // Generate and cache a WebP preview once; keep the original object untouched.
  if(str_starts_with($mime,'image/')&&function_exists('imagecreatefromstring')&&function_exists('imagewebp')){
   $previewPath=$asset->file_path.'.gld-preview.webp';
   if(!$disk->exists($previewPath)){
    $source=@imagecreatefromstring($disk->get($asset->file_path));
    if($source){$width=imagesx($source);$height=imagesy($source);$scale=min(1,1280/max(1,$width));$targetWidth=max(1,(int)round($width*$scale));$targetHeight=max(1,(int)round($height*$scale));$preview=imagecreatetruecolor($targetWidth,$targetHeight);imagealphablending($preview,true);imagecopyresampled($preview,$source,0,0,0,0,$targetWidth,$targetHeight,$width,$height);ob_start();imagewebp($preview,null,78);$bytes=ob_get_clean();imagedestroy($preview);imagedestroy($source);if($bytes!==false&&strlen($bytes)>0)$disk->put($previewPath,$bytes);}
   }
   if($disk->exists($previewPath)){$servePath=$previewPath;$mime='image/webp';}
  }
  $headers=['Content-Type'=>$mime,'Content-Disposition'=>'inline; filename="'.addslashes($filename).'"','X-Content-Type-Options'=>'nosniff','Cache-Control'=>'public, max-age=31536000, immutable','Accept-Ranges'=>'bytes'];
  if(str_starts_with($mime,'video/')&&preg_match('/bytes=(\d*)-(\d*)/',(string)request()->header('Range'),$match)){
   $content=$disk->get($servePath);$size=strlen($content);$start=$match[1]===''?0:(int)$match[1];$end=$match[2]===''?$size-1:min((int)$match[2],$size-1);
   if($start>=$size||$start>$end)return response('',416,['Content-Range'=>'bytes */'.$size]);
   $chunk=substr($content,$start,$end-$start+1);$headers['Content-Range']='bytes '.$start.'-'.$end.'/'.$size;$headers['Content-Length']=(string)strlen($chunk);return response($chunk,206,$headers);
  }
  return $disk->response($servePath,$filename,$headers);
 }
 public function publicResourceMedia(int $resourceId){
  $resource=Resource::query()->whereKey($resourceId)->where('status','published')->where('visibility','public')->firstOrFail();
  $assets=\Illuminate\Support\Facades\DB::table('gld_media_assets')->where('owner_type','resource')->where('owner_id',$resource->id)->where('publicly_approved',true)->orderByDesc('is_cover')->orderBy('id')->get(['id','file_path','mime_type','file_size','original_filename','alt_text','is_cover']);
  $assetRows=$assets->map(fn($asset)=>['id'=>$asset->id,'mime_type'=>$asset->mime_type,'file_size'=>$asset->file_size,'original_filename'=>$asset->original_filename,'alt_text'=>$asset->alt_text,'is_cover'=>(bool)$asset->is_cover,'download_url'=>url('/api/v1/public/media/'.$asset->id)]);
  $legacyFiles=\Illuminate\Support\Facades\DB::table('resource_files')->where('resource_id',$resource->id)->orderBy('id')->get(['id','file_path','mime_type','file_size','original_filename']);
  $fileRows=$legacyFiles->reject(fn($file)=>$assets->contains(fn($asset)=>$asset->file_path===$file->file_path))->map(fn($file)=>['id'=>null,'mime_type'=>$file->mime_type,'file_size'=>$file->file_size,'original_filename'=>$file->original_filename,'alt_text'=>$file->original_filename,'is_cover'=>false,'download_url'=>url('/api/v1/public/resource-files/'.$file->id)]);
  return response()->json(['data'=>$assetRows->concat($fileRows)->values()]);
 }
 public function resourceFile(ResourceFile $file):StreamedResponse{$resource=$file->resource;abort_unless($resource&&$resource->status==='published'&&$resource->visibility==='public',404);abort_unless(Storage::disk($file->storage_disk)->exists($file->file_path),404);return Storage::disk($file->storage_disk)->response($file->file_path,$file->original_filename,['Content-Type'=>$file->mime_type,'X-Content-Type-Options'=>'nosniff']);}
 public function galleryFile(int $itemId,int $index):StreamedResponse{$item=GalleryItem::query()->findOrFail($itemId);abort_unless($item->status==='published',404);$entry=($item->media??[])[$index]??null;abort_unless(is_array($entry)&&in_array(($entry['type']??null),['image','video','document'],true)&&!empty($entry['storage_path']),404);$disk=$entry['disk']??'gld_media';abort_unless(Storage::disk($disk)->exists($entry['storage_path']),404);$mime=$entry['mime_type']??'application/octet-stream';abort_unless(in_array($mime,['image/jpeg','image/png','image/webp','image/gif','video/mp4','video/webm','application/pdf'],true),404);return Storage::disk($disk)->response($entry['storage_path'],$entry['caption']??'media',['Content-Type'=>$mime,'Content-Disposition'=>'inline; filename="'.addslashes($entry['caption']??'media').'"','X-Content-Type-Options'=>'nosniff']);}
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
 routes_to_add = (
  "\n    Route::get('/public/resource-files/{file}', [MediaUploadController::class, 'resourceFile'])->whereNumber('file');"
  "\n    Route::get('/public/media/{assetId}', [MediaUploadController::class, 'publicMediaAsset'])->whereNumber('assetId');"
  "\n    Route::get('/public/gallery-media/{itemId}/{index}', [MediaUploadController::class, 'galleryFile'])->whereNumber('itemId')->whereNumber('index');"
  "\n    Route::get('/public/resources/{resourceId}/media', [MediaUploadController::class, 'publicResourceMedia'])->whereNumber('resourceId');"
  "\n    Route::get('/public/{ownerType}/{ownerId}/media', [MediaUploadController::class, 'publicOwnerMedia'])->where('ownerType', 'mission|project|gallery|youth|youth-activities|course|event|news|testimony')->whereNumber('ownerId');"
 )
 s=s.replace(a, a + routes_to_add, 1)
a="            Route::post('/', [ResourceController::class, 'store']);"
if 'uploadResource' not in s:
 if a not in s: raise SystemExit('resource route anchor missing')
 s=s.replace(a, a + "\n            Route::post('/{resource}/files', [MediaUploadController::class, 'uploadResource']);", 1)
a="            Route::post('/gallery', [GalleryManagementController::class, 'store']);"
if 'uploadGallery' not in s:
 if a not in s: raise SystemExit('gallery route anchor missing')
 s=s.replace(a, a + "\n            Route::post('/gallery/{item}/media', [MediaUploadController::class, 'uploadGallery']);", 1)
routes.write_text(s)

view=root/'resources/views/dashboard.blade.php'; s=view.read_text()
needle=" box.querySelector('.create-record-form').addEventListener('submit',async e=>{"
if 'name="gld_media_files"' not in s:
 picker=""" if(['/api/v1/admin/resources','/api/v1/admin/gallery'].includes(path)){const field=document.createElement('div');field.className='field';const gallery=path==='/api/v1/admin/gallery';field.innerHTML='<label>'+(gallery?'Photos, vidéos ou PDF de la réalisation':'Fichiers de la ressource')+' (10 fichiers maximum, 15 Mo chacun)</label><input type="file" name="gld_media_files" multiple '+(gallery?'accept="image/jpeg,image/png,image/webp,image/gif,video/mp4,video/webm,application/pdf"':'accept="image/jpeg,image/png,image/webp,image/gif,application/pdf,audio/mpeg,audio/mp4,audio/ogg,video/mp4,video/webm"')+'><small>Les fichiers sont associés automatiquement à la ressource.</small>';box.querySelector('.form-grid').appendChild(field);if(!gallery){const typeField=box.querySelector('[name="resource_type"]');const picker=field.querySelector('[name="gld_media_files"]');const syncRequired=()=>{picker.required=typeField?.value==='video';};typeField?.addEventListener('change',syncRequired);syncRequired();}}\n"""
 if needle not in s: raise SystemExit('form submit anchor missing')
 s=s.replace(needle,picker+needle,1)
pattern=r"try\{const r=await api\(path,\{method:'POST',body:JSON\.stringify\(payload\)\}\);.*?await Promise\.all\(cfgs\.map\(\(\[label,p\]\)=>loadModuleList\(label,p,listHost,moduleKey\)\)\);\}\}"
replacement="""try{let d={};if(form.dataset.pendingRecordId){d={id:Number(form.dataset.pendingRecordId)};}else{const r=await api(path,{method:'POST',body:JSON.stringify(payload)});d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Erreur '+r.status);const created=d.resource||d;const createdId=created.id??d.data?.id??d.resource?.data?.id??d.resource_id??d.id;if(createdId)form.dataset.pendingRecordId=String(createdId);}
   const selectedFiles=form.elements.namedItem('gld_media_files')?.files;
   if(selectedFiles?.length){const record=d.resource||d;const recordId=record.id||Number(form.dataset.pendingRecordId);if(!recordId)throw new Error('Identifiant du brouillon absent.');const fd=new FormData();for(const file of selectedFiles)fd.append('files[]',file);const uploadPath=path==='/api/v1/admin/resources'?path+'/'+recordId+'/files':'/api/v1/admin/gallery/'+recordId+'/media';const upload=await fetch(uploadPath,{method:'POST',headers:{'Accept':'application/json','Authorization':'Bearer '+localStorage.getItem(tokenKey)},body:fd});const uploaded=await upload.json().catch(()=>({}));if(!upload.ok)throw new Error((uploaded.message||Object.values(uploaded.errors||{}).flat().join(' ')||'Échec du transfert ('+upload.status+')')+' Brouillon #'+recordId+' conservé; resélectionne les fichiers pour terminer l’envoi.');if(!Array.isArray(uploaded.files)||uploaded.files.length!==selectedFiles.length)throw new Error('Le serveur n’a pas confirmé tous les fichiers transférés. Le brouillon #'+recordId+' est conservé.');}
   delete form.dataset.pendingRecordId;feedback.className='form-feedback success';feedback.textContent='Enregistré. Les fichiers sont liés à la ressource et apparaissent dans la bibliothèque publique dès que la ressource est publiée.';form.reset();const listHost=form.closest('.card').querySelector('#moduleLists');if(listHost){listHost.querySelectorAll(':scope > .section').forEach(el=>el.remove());const moduleKey=window.currentModuleKey;const cfgs=moduleViews[moduleKey]||[];await Promise.all(cfgs.map(([label,p])=>loadModuleList(label,p,listHost,moduleKey)));}}"""
if 'form.dataset.pendingRecordId' not in s or 'selectedFiles' not in s:
 s,n=re.subn(pattern,replacement,s,count=1,flags=re.S)
 if n!=1: raise SystemExit('Could not replace draft form submit handler.')
else:
 print('Existing draft file-upload handler detected; preserving it.')
view.write_text(s)

entry=root/'docker/entrypoint.sh'; s=entry.read_text()
marker='# GLD persistent media volume permissions'
if marker not in s:
 lines=s.splitlines(keepends=True)
 if not lines or not lines[0].startswith('#!'): raise SystemExit('Entrypoint shebang missing')
 lines.insert(1,marker+'\nmkdir -p /data/gld-media\nchown -R www-data:www-data /data/gld-media\n')
 entry.write_text(''.join(lines))
print('Installed GLD upload controller, routes and file picker; persistent /data storage configured.')
