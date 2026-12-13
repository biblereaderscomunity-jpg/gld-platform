from pathlib import Path
import sys
root = Path(sys.argv[1])

# A dedicated private disk persists on the existing Railway volume at /data.
filesystems = root / 'config/filesystems.php'
source = filesystems.read_text(encoding='utf-8')
anchor = "        'local' => ['driver' => 'local', 'root' => storage_path('app/private'), 'serve' => true, 'throw' => false, 'report' => false],\n"
addition = anchor + "        'gld_media' => ['driver' => 'local', 'root' => env('GLD_MEDIA_ROOT', env('APP_ENV') === 'production' ? '/data/gld-media' : storage_path('app/private/gld-media')), 'visibility' => 'private', 'throw' => true, 'report' => true],\n"
if "'gld_media' =>" not in source:
    if anchor not in source:
        raise SystemExit('Expected local filesystem disk definition was not found.')
    source = source.replace(anchor, addition, 1)
filesystems.write_text(source, encoding='utf-8')

# The archive has routes and upload UI but may omit the controller class itself.
controller = root / 'app/Http/Controllers/Api/V1/Admin/MediaUploadController.php'
controller.parent.mkdir(parents=True, exist_ok=True)
if not controller.exists():
    controller_php = r'''<?php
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
class MediaUploadController extends Controller
{
    use EnforcesTerritorialAccess;
    private const MIME_TYPES = ['image/jpeg','image/png','image/webp','image/gif','application/pdf','audio/mpeg','audio/mp4','audio/ogg','video/mp4','video/webm'];
    public function uploadResource(Request $request, Resource $resource)
    {
        abort_if($resource->status === 'published', 422, 'Une ressource publiée ne peut pas recevoir de nouveau fichier.');
        $request->validate(['files'=>['required','array','min:1','max:10'],'files.*'=>['required','file','max:15360']]);
        $saved=[];
        foreach ($request->file('files') as $file) {
            abort_unless(in_array($file->getMimeType(), self::MIME_TYPES, true), 422, 'Format de fichier non autorisé.');
            $path=$file->store('gld/resources/'.$resource->id, 'gld_media');
            try {
                $record=ResourceFile::create(['resource_id'=>$resource->id,'file_role'=>'main','storage_disk'=>'gld_media','file_path'=>$path,'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),'mime_type'=>$file->getMimeType(),'file_size'=>$file->getSize(),'checksum_sha256'=>hash_file('sha256',$file->getRealPath()),'uploaded_by'=>$request->user()->id]);
                $saved[]=['id'=>$record->id,'name'=>$record->original_filename,'mime_type'=>$record->mime_type,'size'=>$record->file_size];
            } catch (\Throwable $e) { Storage::disk('gld_media')->delete($path); throw $e; }
        }
        return response()->json(['message'=>'Fichiers enregistrés dans le dossier GLD.','files'=>$saved],201);
    }
    public function uploadGallery(Request $request, GalleryItem $item)
    {
        $this->assertRecord($request,$item);
        abort_unless(in_array($item->status,['draft','submitted'],true),422,'Cette réalisation n’accepte plus de nouveaux médias.');
        $request->validate(['files'=>['required','array','min:1','max:10'],'files.*'=>['required','file','max:15360']]);
        $media=$item->media ?? [];
        abort_if(count($media)+count($request->file('files'))>20,422,'Maximum de 20 médias par réalisation.');
        foreach($request->file('files') as $file) {
            abort_unless(in_array($file->getMimeType(),['image/jpeg','image/png','image/webp','image/gif'],true),422,'Format d’image non autorisé.');
            $path=$file->store('gld/gallery/'.$item->id,'gld_media');
            $media[]=['type'=>'image','url'=>url('/api/v1/public/gallery-media/'.$item->id.'/'.count($media)),'storage_path'=>$path,'disk'=>'gld_media','mime_type'=>$file->getMimeType(),'caption'=>Str::limit(basename($file->getClientOriginalName()),200,'')];
        }
        $item->update(['media'=>$media]);
        if(!$item->cover_url && count($media)) $item->update(['cover_url'=>$media[0]['url']]);
        return response()->json(['message'=>'Images enregistrées avec la fiche de réalisation.','media'=>array_map(fn($m)=>['type'=>$m['type'],'url'=>$m['url'],'caption'=>$m['caption']??''],$media)],201);
    }
    public function resourceFile(ResourceFile $file): StreamedResponse
    {
        $resource=$file->resource;
        abort_unless($resource && $resource->status==='published' && $resource->visibility==='public',404);
        abort_unless(Storage::disk($file->storage_disk)->exists($file->file_path),404);
        return Storage::disk($file->storage_disk)->response($file->file_path,$file->original_filename,['Content-Type'=>$file->mime_type,'X-Content-Type-Options'=>'nosniff']);
    }
    public function galleryFile(int $itemId,int $index): StreamedResponse
    {
        $item=GalleryItem::query()->findOrFail($itemId);
        abort_unless($item->status==='published',404);
        $media=$item->media ?? []; $entry=$media[$index] ?? null;
        abort_unless(is_array($entry) && ($entry['type']??null)==='image' && !empty($entry['storage_path']),404);
        $disk=$entry['disk']??'gld_media';
        abort_unless(Storage::disk($disk)->exists($entry['storage_path']),404);
        return Storage::disk($disk)->response($entry['storage_path'],'image',['Content-Type'=>$entry['mime_type']??'application/octet-stream','X-Content-Type-Options'=>'nosniff']);
    }
}
'''
    controller.write_text(controller_php, encoding='utf-8')

# Migrate any controller shipped in the archive to persistent media storage.
source = controller.read_text(encoding='utf-8')
replacements = [
    ("$file->store('gld/resources/'.$resource->id, 'local')", "$file->store('gld/resources/'.$resource->id, 'gld_media')"),
    ("'storage_disk'=>'local'", "'storage_disk'=>'gld_media'"),
    ("$file->store('gld/gallery/'.$item->id,'local')", "$file->store('gld/gallery/'.$item->id,'gld_media')"),
    ("'disk'=>'local'", "'disk'=>'gld_media'"),
    ("Storage::disk('local')->delete($path)", "Storage::disk('gld_media')->delete($path)"),
]
for old, new in replacements:
    if new in source:
        continue
    if old not in source:
        raise SystemExit('Expected media storage instruction missing: ' + old)
    source = source.replace(old, new, 1)
controller.write_text(source, encoding='utf-8')

# Railway mounts the volume after image creation; initialize it at container startup.
entrypoint = root / 'docker/entrypoint.sh'
source = entrypoint.read_text(encoding='utf-8')
marker = '# GLD persistent media volume permissions'
if marker not in source:
    lines = source.splitlines(keepends=True)
    if not lines or not lines[0].startswith('#!'):
        raise SystemExit('Entrypoint shebang not found.')
    lines.insert(1, marker + '\nmkdir -p /data/gld-media\nchown -R www-data:www-data /data/gld-media\n')
    entrypoint.write_text(''.join(lines), encoding='utf-8')

# On a failed upload, retry against the existing draft rather than creating a duplicate.
view = root / 'resources/views/dashboard.blade.php'
source = view.read_text(encoding='utf-8')
old = """try{const r=await api(path,{method:'POST',body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||`Erreur ${r.status}`);
   const selectedFiles=form.elements.namedItem('gld_media_files')?.files;
   if(selectedFiles?.length){
     const record=d.resource||d;const recordId=record.id;"""
new = """try{let d={};if(form.dataset.pendingRecordId){d={id:Number(form.dataset.pendingRecordId)};}else{const r=await api(path,{method:'POST',body:JSON.stringify(payload)});d=await r.json();if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||`Erreur ${r.status}`);const created=d.resource||d;if(created.id)form.dataset.pendingRecordId=String(created.id);}
   const selectedFiles=form.elements.namedItem('gld_media_files')?.files;
   if(selectedFiles?.length){
     const record=d.resource||d;const recordId=record.id||Number(form.dataset.pendingRecordId);"""
if old in source:
    source = source.replace(old, new, 1)
elif 'form.dataset.pendingRecordId' not in source:
    raise SystemExit('Could not locate the dashboard upload retry block.')
needle = "   feedback.className='form-feedback success';feedback.textContent='Enregistré. Les fichiers sont associés au brouillon. Le contenu reste soumis au circuit de validation GLD.';form.reset();"
if needle in source:
    source = source.replace(needle, "   delete form.dataset.pendingRecordId;"+needle, 1)
view.write_text(source, encoding='utf-8')

print('GLD upload controller installed; media now persists on Railway /data and draft retries are safe.')
