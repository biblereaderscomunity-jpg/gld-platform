from pathlib import Path
import sys

root = Path(sys.argv[1])

# Legacy resource-file rows use the "private" disk; new files use the
# gld_media disk and persistent /data volume configured by gld_persistent_media.py.
fs = root / 'config/filesystems.php'
s = fs.read_text(encoding='utf-8')
local = "        'local' => ['driver' => 'local', 'root' => storage_path('app/private'), 'serve' => true, 'throw' => false, 'report' => false],\n"
if "'private' =>" not in s:
    if local not in s: raise SystemExit('GLD resources: filesystem anchor missing')
    s = s.replace(local, local + "        'private' => ['driver' => 'local', 'root' => storage_path('app/private'), 'serve' => false, 'throw' => false, 'report' => false],\n", 1)
fs.write_text(s, encoding='utf-8')

# Show attachment metadata in the admin resource list; file paths and checksums
# remain hidden by the existing ResourceFile model.
rc = root / 'app/Http/Controllers/Api/V1/Resources/ResourceController.php'
s = rc.read_text(encoding='utf-8')
old = "Resource::with(['category', 'uploader'])->latest();"
new = "Resource::with(['category', 'uploader', 'files'])->latest();"
if new not in s:
    if old not in s: raise SystemExit('GLD resources: admin list anchor missing')
    s = s.replace(old, new, 1)
rc.write_text(s, encoding='utf-8')

# Public lists/details expose guarded download URLs. The existing media overlay
# route returns a file only if its parent resource is published and public.
pc = root / 'app/Http/Controllers/Api/V1/Resources/PublicResourceController.php'
s = pc.read_text(encoding='utf-8')
s = s.replace("->with(['category', 'translations'])", "->with(['category', 'translations', 'files'])", 1)
old = "        return response()->json($query->latest('published_on')->paginate(24));"
new = """        $page = $query->latest('published_on')->paginate(24);
        $page->getCollection()->each(function ($resource) {
            $resource->files->each(fn ($file) => $file->setAttribute('download_url', url('/api/v1/public/resource-files/'.$file->id)));
        });
        return response()->json($page);"""
if new not in s:
    if old not in s: raise SystemExit('GLD resources: public list anchor missing')
    s = s.replace(old, new, 1)
old = "        return response()->json(['resource' => $resource]);"
new = """        $resource->files->each(fn ($file) => $file->setAttribute('download_url', url('/api/v1/public/resource-files/'.$file->id)));
        return response()->json(['resource' => $resource]);"""
if new not in s:
    if old not in s: raise SystemExit('GLD resources: public detail anchor missing')
    s = s.replace(old, new, 1)
pc.write_text(s, encoding='utf-8')

# Dashboard UI: categories, resource editing, archive action. File upload is
# already installed by gld_persistent_media.py and is deliberately not replaced.
view = root / 'resources/views/dashboard.blade.php'
s = view.read_text(encoding='utf-8')
old = "'/api/v1/admin/resources':{title:'Créer une ressource',fields:[['title','Titre','text',true],['description','Description','textarea'],['resource_type','Type','select',true,['document','audio','video','image','publication','tool','other']],['language','Langue (code)','text',true],['visibility','Visibilité','select',true,['public','restricted','private']],['author_name','Auteur','text'],['publisher_name','Éditeur','text'],['published_on','Date de publication','date']]},"
new = "'/api/v1/admin/resources':{title:'Créer une ressource',fields:[['title','Titre','text',true],['category_id','Catégorie','select',false,[]],['description','Description','textarea'],['resource_type','Type','select',true,['document','audio','video','image','publication','tool','other']],['language','Langue (code)','text',true],['visibility','Visibilité','select',true,['public','restricted','private']],['author_name','Auteur','text'],['publisher_name','Éditeur','text'],['published_on','Date de publication','date']]},\n  '/api/v1/admin/resources/categories':{title:'Créer une catégorie',fields:[['name','Nom de la catégorie','text',true],['description','Description','textarea'],['parent_id','Catégorie parente','select',false,[]],['sort_order','Ordre d’affichage','number']]},"
if new not in s:
    if old not in s: raise SystemExit('GLD resources: resource form configuration anchor missing')
    s = s.replace(old, new, 1)

# Add category options to the already existing create form, without touching its
# file-upload submit handler from the persistent-media overlay.
anchor = " box.querySelector('.create-record-form').addEventListener('submit',async e=>{"
extra = """  if(['/api/v1/admin/resources','/api/v1/admin/resources/categories'].includes(path)){
   const select=box.querySelector('select[name="category_id"],select[name="parent_id"]');
   if(select){api('/api/v1/admin/resources/categories').then(r=>r.json()).then(d=>{const rows=rowsFrom(d);select.innerHTML='<option value="">Aucune catégorie</option>'+rows.map(c=>'<option value="'+Number(c.id)+'">'+escapeHtml(c.name)+'</option>').join('');}).catch(()=>{select.innerHTML='<option value="">Catégories indisponibles</option>';});}
  }
"""
if "select[name=\"category_id\"]" not in s:
    if anchor not in s: raise SystemExit('GLD resources: create form anchor missing')
    s = s.replace(anchor, extra + anchor, 1)

# Enable editing drafts/archives and archiving through the existing review route.
old_actions = " if(path==='/api/v1/admin/resources'&&['draft','archived'].includes(status))add('Soumettre','submit');\n if(path==='/api/v1/admin/resources'&&status==='pending_review')add('Approuver publication','approve');"
new_actions = "  if(path==='/api/v1/admin/resources'&&status!=='archived'){add('Modifier et médias','edit');if(['draft'].includes(status))add('Soumettre','submit');}\n  if(path==='/api/v1/admin/resources'&&status!=='archived')add('Archiver','archive');\n  if(path==='/api/v1/admin/resources'&&status==='pending_review')add('Approuver publication','approve');"
if new_actions not in s:
    if old_actions not in s: raise SystemExit('GLD resources: action buttons anchor missing')
    s = s.replace(old_actions, new_actions, 1)

tick = chr(96)
old_route = " else if(path==='/api/v1/admin/resources'){url="+tick+"/api/v1/admin/resources/"+'$'+'{id}/'+'$'+"{action==='approve'?'review':action}"+tick+";if(action==='approve')body={decision:'publish'};}"
new_route = " else if(path==='/api/v1/admin/resources'){url=action==='approve'||action==='archive'?"+tick+"/api/v1/admin/resources/"+'$'+'{id}/review'+tick+":"+tick+"/api/v1/admin/resources/"+'$'+'{id}/'+'$'+'{action}'+tick+";if(action==='approve')body={decision:'publish'};if(action==='archive')body={decision:'archive'};}"
if new_route not in s:
    if old_route not in s: raise SystemExit('GLD resources: row action route anchor missing')
    s = s.replace(old_route, new_route, 1)

# ResourceController::show returns {resource: ...}; unwrap it in the generic editor.
s = s.replace('  const record=d.mission||d.project||d;\n', '   const record=d.mission||d.project||d.resource||d;\n', 1)
old_fill = "  fields.forEach(([name,,type])=>{const el=form.elements.namedItem(name);if(!el)return;let value=record[name];if(value===null||value===undefined)return;if(type==='date')el.value=String(value).slice(0,10);else el.value=value;});"
new_fill = """   if(path==='/api/v1/admin/resources'){
    const select=form.elements.namedItem('category_id');
    if(select){const r=await api('/api/v1/admin/resources/categories');const d=await r.json();if(!r.ok)throw new Error(d.message||'Impossible de charger les catégories.');const rows=rowsFrom(d);select.innerHTML='<option value="">Aucune catégorie</option>'+rows.map(c=>'<option value="'+Number(c.id)+'">'+escapeHtml(c.name)+'</option>').join('');}
    const files=record.files||[];const info=document.createElement('div');info.className='field';info.style.gridColumn='1/-1';info.innerHTML='<label>Fichiers déjà associés</label>'+(files.length?files.map(f=>'<p>'+escapeHtml(f.original_filename||('Fichier #'+f.id))+' · '+escapeHtml(f.mime_type||'')+' · '+Math.ceil(Number(f.file_size||0)/1024)+' Ko</p>').join(''):'<p class="status">Aucun fichier joint.</p>');form.querySelector('.form-grid').appendChild(info);
   }
  fields.forEach(([name,,type])=>{const el=form.elements.namedItem(name);if(!el)return;let value=record[name];if(value===null||value===undefined)return;if(type==='date')el.value=String(value).slice(0,10);else el.value=value;});"""
if new_fill not in s:
    if old_fill not in s: raise SystemExit('GLD resources: record editor preload anchor missing')
    s = s.replace(old_fill, new_fill, 1)

view.write_text(s, encoding='utf-8')
print('GLD Resources & Library UI installed; existing persistent media upload workflow preserved.')
