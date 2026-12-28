from pathlib import Path
import sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
controller = root / "app/Http/Controllers/Api/V1/Admin/MediaUploadController.php"
source = routes.read_text(encoding="utf-8")
php = controller.read_text(encoding="utf-8")

method_marker = "GLD_YOUTH_MEDIA_UPLOAD_METHOD_V1"
if method_marker not in php:
    method = r'''
 public function uploadYouthMedia(Request $request, int $id) {
  $user=$request->user();
  abort_unless($user && $user->can('youth_activities.manage'),403,'Permission de gestion des activités jeunesse requise.');
  $activity=\App\Models\YouthActivity::query()->findOrFail($id);
  $this->assertRecord($request,$activity);
  $request->validate([
   'file'=>['required','file','max:102400','mimetypes:image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf'],
   'alt_text'=>['nullable','string','max:240']
  ]);
  $file=$request->file('file');
  $mime=$file->getMimeType();
  $path=$file->store('gld/media/youth/'.$id,'gld_media');
  abort_unless($path,500,'Impossible d’enregistrer le média dans le stockage GLD.');
  $isCover=str_starts_with($mime,'image/');
  if($isCover) DB::table('gld_media_assets')->where('owner_type','youth')->where('owner_id',$id)->where('is_cover',true)->update(['is_cover'=>false]);
  $assetId=DB::table('gld_media_assets')->insertGetId([
   'owner_type'=>'youth','owner_id'=>$id,'disk'=>'gld_media','file_path'=>$path,
   'mime_type'=>$mime,'file_size'=>$file->getSize(),
   'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),
   'alt_text'=>$request->input('alt_text'),'is_cover'=>$isCover,
   'publicly_approved'=>false,'uploaded_by'=>$user->id,
   'created_at'=>now(),'updated_at'=>now()
  ]);
  return response()->json(['message'=>'Média jeunesse enregistré en privé. La publication reste soumise à la validation et aux autorisations requises.','data'=>['id'=>$assetId,'owner_type'=>'youth','owner_id'=>$id,'mime_type'=>$mime,'publicly_approved'=>false]],201);
 }
'''
    end = php.rfind('}')
    if end < 0:
        raise SystemExit("MediaUploadController class closing brace not found.")
    php = php[:end] + "\n // " + method_marker + "\n" + method + "\n" + php[end:]
    controller.write_text(php, encoding="utf-8")


# Resolve the permission using GLD's actual role-assignment schema.
# User::can() does not resolve the dot-coded permissions in this installation.
old_guard = "$user && $user->can('youth_activities.manage')"
new_guard = """$user && DB::table('user_assignments as ua')
   ->join('roles as r','r.id','=','ua.role_id')
   ->join('permission_role as pr','pr.role_id','=','r.id')
   ->join('permissions as p','p.id','=','pr.permission_id')
   ->where('ua.user_id',$user->id)->where('ua.is_active',true)
   ->where('p.code','youth_activities.manage')
   ->where(function($q){$q->whereNull('ua.starts_at')->orWhereDate('ua.starts_at','<=',today());})
   ->where(function($q){$q->whereNull('ua.ends_at')->orWhereDate('ua.ends_at','>=',today());})
   ->exists()"""
if old_guard in php:
    php = php.replace(old_guard, new_guard, 1)
    controller.write_text(php, encoding="utf-8")
    print("Youth permission check now follows active GLD role assignments.")
elif "where('p.code','youth_activities.manage')" not in php:
    raise SystemExit("Could not locate youth permission guard; refusing an unsafe patch.")

route_marker = "GLD_YOUTH_MEDIA_POST_ROUTE_V1"
if route_marker not in source:
    anchor = "Route::post('/admin/media/mission/{id}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'uploadMissionMedia'])->middleware('auth:sanctum');"
    if source.count(anchor) != 1:
        raise SystemExit("Authenticated mission media route anchor missing or ambiguous; refusing youth route insertion.")
    route = "Route::post('/admin/media/youth/{id}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'uploadYouthMedia'])->middleware('auth:sanctum'); // " + route_marker
    source = source.replace(anchor, anchor + "\n    " + route, 1)
    routes.write_text(source, encoding="utf-8")

print("Authenticated youth media upload route installed; files remain private pending approval.")
