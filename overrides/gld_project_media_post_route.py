from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
controller = root / "app/Http/Controllers/Api/V1/Admin/MediaUploadController.php"
php = controller.read_text(encoding="utf-8")
route_source = routes.read_text(encoding="utf-8")

method_marker = "GLD_PROJECT_MEDIA_UPLOAD_METHOD_V1"
if method_marker not in php:
    method = r'''
 public function uploadProjectMedia(Request $request, int $id) {
  $user=$request->user();
  abort_unless($user && $user->can('projects.manage'),403,'Permission de gestion des projets requise.');
  $project=\\App\\Models\\Project::query()->findOrFail($id);
  $this->assertRecord($request,$project);
  $request->validate([
   'file'=>['required','file','max:102400','mimetypes:image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf'],
   'alt_text'=>['nullable','string','max:240']
  ]);
  $file=$request->file('file');
  $mime=$file->getMimeType();
  $path=$file->store('gld/media/project/'.$id,'gld_media');
  abort_unless($path,500,'Impossible d’enregistrer le média dans le stockage GLD.');
  $isCover=str_starts_with($mime,'image/');
  if($isCover) DB::table('gld_media_assets')->where('owner_type','project')->where('owner_id',$id)->where('is_cover',true)->update(['is_cover'=>false]);
  $assetId=DB::table('gld_media_assets')->insertGetId([
   'owner_type'=>'project','owner_id'=>$id,'disk'=>'gld_media','file_path'=>$path,
   'mime_type'=>$mime,'file_size'=>$file->getSize(),
   'original_filename'=>Str::limit(basename($file->getClientOriginalName()),240,''),
   'alt_text'=>$request->input('alt_text'),'is_cover'=>$isCover,
   'publicly_approved'=>false,'uploaded_by'=>$user->id,
   'created_at'=>now(),'updated_at'=>now()
  ]);
  return response()->json(['message'=>'Média du projet enregistré en privé. Publiez-le après vérification des droits.','data'=>['id'=>$assetId,'owner_type'=>'project','owner_id'=>$id,'mime_type'=>$mime,'publicly_approved'=>false]],201);
 }
'''
    method = method.replace('\\\\App\\\\Models\\\\Project', '\\App\\Models\\Project')
    end = php.rfind('}')
    if end < 0:
        raise SystemExit("MediaUploadController class closing brace not found.")
    php = php[:end] + "\n // " + method_marker + "\n" + method + "\n" + php[end:]
    controller.write_text(php, encoding="utf-8")

route_marker = "GLD_PROJECT_MEDIA_POST_ROUTE_V1"
if route_marker not in route_source:
    anchor = "    Route::get('/resources/{slug}', [PublicResourceController::class, 'show']);"
    if route_source.count(anchor) != 1:
        raise SystemExit("Could not locate the API v1 route insertion anchor.")
    route = r"    Route::post('/admin/media/project/{id}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'uploadProjectMedia'])->middleware('auth:sanctum'); // " + route_marker
    route = route.replace('\\\\App\\\\Http\\\\Controllers', '\\App\\Http\\Controllers')
    route_source = route_source.replace(anchor, anchor + "\n" + route, 1)
    routes.write_text(route_source, encoding="utf-8")

# Route the Projects selector through the same central gld_media_assets manager.
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")
config_anchor = "gldMediaConfig['/api/v1/admin/training/courses']={type:'course',url:id=>'/api/v1/admin/media/course/'+Number(id)};"
config_new = config_anchor + "\ngldMediaConfig['/api/v1/admin/projects']={type:'project',url:id=>'/api/v1/admin/media/project/'+Number(id)};"
if "gldMediaConfig['/api/v1/admin/projects']" not in source:
    if source.count(config_anchor) != 1:
        raise SystemExit("Unified media config anchor missing or ambiguous.")
    source = source.replace(config_anchor, config_new, 1)

pattern = re.compile(r"openContentMediaManager\\(section,\\s*Number\\(record\\.id\\),\\s*record\\.title\\|\\|record\\.name\\|\\|section,\\s*!!record\\.is_minor\\);")
replacement = "if(section==='projects'){if(typeof gldOpenMediaManager!=='function'){alert('Le gestionnaire central des médias n’est pas disponible.');return;}gldOpenMediaManager('/api/v1/admin/projects',Number(record.id));}else openContentMediaManager(section,Number(record.id),record.title||record.name||section,!!record.is_minor);"
source, count = pattern.subn(lambda m: replacement, source, count=1)
if count != 1 and "gldOpenMediaManager('/api/v1/admin/projects'" not in source:
    raise SystemExit("Project media selector action missing or ambiguous.")
scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one dashboard inline script, found {len(scripts)}.")
check = Path("/tmp/gld-project-media-dashboard.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)
view.write_text(source, encoding="utf-8")
print("Projects now upload to gld_media_assets through an authenticated route; dashboard JavaScript syntax OK.")
