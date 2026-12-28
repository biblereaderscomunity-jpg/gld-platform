from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
controller = root / "app/Http/Controllers/Api/V1/Admin/MediaUploadController.php"
source = routes.read_text(encoding="utf-8")
php = controller.read_text(encoding="utf-8")

method_marker = "GLD_MISSION_MEDIA_UPLOAD_METHOD_V1"
if method_marker not in php:
    method = r'''
 public function uploadMissionMedia(Request $request, int $id) {
  $user=$request->user();
  abort_unless($user && $user->can('missions.manage'),403,'Permission de gestion des missions requise.');
  $mission=\App\Models\Mission::query()->findOrFail($id);
  $this->assertRecord($request,$mission);
  $request->validate(['file'=>['required','file','max:15360','mimetypes:image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf'],'alt_text'=>['nullable','string','max:240']]);
  $file=$request->file('file');
  $mime=$file->getMimeType();
  $path=$file->store('gld/media/mission/'.$id,'gld_media');
  abort_unless($path,500,'Impossible d’enregistrer le média dans le stockage GLD.');
  $isCover=str_starts_with($mime,'image/');
  if($isCover) DB::table('gld_media_assets')->where('owner_type','mission')->where('owner_id',$id)->where('is_cover',true)->update(['is_cover'=>false]);
  $assetId=DB::table('gld_media_assets')->insertGetId([
   'owner_type'=>'mission','owner_id'=>$id,'disk'=>'gld_media','file_path'=>$path,
   'mime_type'=>$mime,'file_size'=>$file->getSize(),
   'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),
   'alt_text'=>$request->input('alt_text'),'is_cover'=>$isCover,
   'publicly_approved'=>false,'uploaded_by'=>$user->id,
   'created_at'=>now(),'updated_at'=>now()
  ]);
  return response()->json(['message'=>'Média enregistré. Il est en attente de validation avant diffusion publique.','data'=>['id'=>$assetId,'owner_type'=>'mission','owner_id'=>$id,'mime_type'=>$mime,'publicly_approved'=>false]],201);
 }
'''
    end = php.rfind('}')
    if end < 0:
        raise SystemExit("MediaUploadController class closing brace not found.")
    php = php[:end] + "\n // " + method_marker + "\n" + method + "\n" + php[end:]
    controller.write_text(php, encoding="utf-8")
    print("Mission media upload handler installed with permission and territorial checks.")
else:
    print("Mission media upload handler already installed.")

route_marker = "GLD_MISSION_MEDIA_POST_ROUTE_V1"
if route_marker not in source:
    anchor = "    Route::get('/resources/{slug}', [PublicResourceController::class, 'show']);"
    if source.count(anchor) != 1:
        raise SystemExit("Could not locate the API v1 route insertion anchor.")
    route = r"    Route::post('/admin/media/mission/{id}', [\App\Http\Controllers\Api\V1\Admin\MediaUploadController::class, 'uploadMissionMedia'])->middleware('auth:sanctum'); // " + route_marker
    source = source.replace(anchor, anchor + "\n" + route, 1)
    routes.write_text(source, encoding="utf-8")
    print("Authenticated mission-only POST route registered.")
