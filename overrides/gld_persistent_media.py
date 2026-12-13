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
    ("Storage::disk('local')->delete($path)", "Storage::disk('gld_media')->delete($path)"),
]
for old, new in replacements:
    if new in source:
        continue
    if old not in source:
        raise SystemExit('Expected media storage instruction was not found: ' + old)
    source = source.replace(old, new, 1)
controller.write_text(source, encoding='utf-8')

# Initialize write permissions after Railway mounts its persistent volume.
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

# Preserve the created draft ID after a failed transfer so retrying does not create duplicates.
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
if old not in source:
    raise SystemExit('Could not locate the exact dashboard upload retry block; refusing patch.')
source = source.replace(old, new, 1)
needle = "   feedback.className='form-feedback success';feedback.textContent='Enregistré. Les fichiers sont associés au brouillon. Le contenu reste soumis au circuit de validation GLD.';form.reset();"
replacement = "   delete form.dataset.pendingRecordId;feedback.className='form-feedback success';feedback.textContent='Enregistré. Les fichiers sont associés au brouillon. Le contenu reste soumis au circuit de validation GLD.';form.reset();"
if needle not in source:
    raise SystemExit('Could not locate successful draft save cleanup anchor.')
source = source.replace(needle, replacement, 1)
view.write_text(source, encoding='utf-8')

print('GLD uploads now use the persistent Railway volume at /data/gld-media; retry preserves the same draft ID.')
