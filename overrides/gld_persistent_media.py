from pathlib import Path
import sys
root = Path(sys.argv[1])

# Keep user-uploaded media on the Railway volume mounted at /data.
filesystems = root / 'config/filesystems.php'
source = filesystems.read_text(encoding='utf-8')
anchor = "        'local' => ['driver' => 'local', 'root' => storage_path('app/private'), 'serve' => true, 'throw' => false, 'report' => false],\n"
addition = anchor + "        'gld_media' => ['driver' => 'local', 'root' => env('GLD_MEDIA_ROOT', env('APP_ENV') === 'production' ? '/data/gld-media' : storage_path('app/private/gld-media')), 'visibility' => 'private', 'throw' => true, 'report' => true],\n"
if "'gld_media' =>" not in source:
    if anchor not in source:
        raise SystemExit('Expected local filesystem disk definition was not found; refusing patch.')
    source = source.replace(anchor, addition, 1)
filesystems.write_text(source, encoding='utf-8')

controller = root / 'app/Http/Controllers/Api/V1/Admin/MediaUploadController.php'
source = controller.read_text(encoding='utf-8')
replacements = [
    ("$file->store('gld/resources/'.$resource->id, 'local')", "$file->store('gld/resources/'.$resource->id, 'gld_media')"),
    ("'storage_disk'=>'local'", "'storage_disk'=>'gld_media'"),
    ("$file->store('gld/gallery/'.$item->id,'local')", "$file->store('gld/gallery/'.$item->id,'gld_media')"),
    ("'disk'=>'local'", "'disk'=>'gld_media'"),
]
for old, new in replacements:
    if new in source:
        continue
    if old not in source:
        raise SystemExit('Expected media storage instruction was not found: ' + old)
    source = source.replace(old, new, 1)
controller.write_text(source, encoding='utf-8')

# Initialize permissions at startup because Railway mounts the volume after image creation.
entrypoint = root / 'docker/entrypoint.sh'
source = entrypoint.read_text(encoding='utf-8')
marker = '# GLD persistent media volume permissions'
if marker not in source:
    lines = source.splitlines(keepends=True)
    if not lines or not lines[0].startswith('#!'):
        raise SystemExit('Entrypoint shebang not found; cannot safely initialize persistent media volume.')
    lines.insert(1, marker + '\nmkdir -p /data/gld-media\nchown -R www-data:www-data /data/gld-media\n')
    source = ''.join(lines)
entrypoint.write_text(source, encoding='utf-8')

print('GLD uploads now use the persistent Railway volume at /data/gld-media; startup sets write permissions.')
