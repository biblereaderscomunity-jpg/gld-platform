from pathlib import Path
import re, subprocess, sys

root=Path(sys.argv[1])

def once(src, old, new, label):
    n=src.count(old)
    if n!=1: raise SystemExit(f"{label}: expected 1 anchor, found {n}")
    return src.replace(old,new,1)

# MediaAssetController: add secure video/PDF support while retaining approval and rights checks.
p=root/'app/Http/Controllers/Api/V1/Admin/MediaAssetController.php'
if p.exists():
    s=p.read_text(encoding='utf-8')
    old="""        $data=$request->validate([
            'image'=>['required','image','mimes:jpg,jpeg,png,webp','max:8192'],
            'alt_text'=>['nullable','string','max:240'],
            'is_cover'=>['sometimes','boolean'],
            'rights_confirmed'=>['required','accepted'],
        ]);
        $file=$request->file('image');
        $path=$file->store('gld/media/'.$type.'/'.$id,'gld_media');"""
    new="""        $data=$request->validate([
            'file'=>['required','file','max:15360','mimetypes:image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf'],
            'alt_text'=>['nullable','string','max:240'],
            'is_cover'=>['sometimes','boolean'],
            'rights_confirmed'=>['required','accepted'],
        ]);
        $file=$request->file('file');
        $mime=$file->getMimeType();
        abort_unless(in_array($mime,['image/jpeg','image/png','image/webp','video/mp4','video/webm','application/pdf'],true),422,'Format non autorisé. Utilisez JPG, PNG, WebP, MP4, WebM ou PDF.');
        if(str_starts_with($mime,'image/')){
            $info=@getimagesize($file->getRealPath());
            abort_unless($info && ($info[0]*$info[1])<=16000000 && $info[0]<=6000 && $info[1]<=6000,422,'Image illisible ou trop grande (16 mégapixels maximum).');
        }
        $isCover=($data['is_cover']??true) && str_starts_with($mime,'image/');
        $path=$file->store('gld/media/'.$type.'/'.$id,'gld_media');
        abort_unless($path,500,'Impossible d’enregistrer le média dans le stockage privé.');"""
    s=once(s,old,new,'MediaAsset upload validation')
    s=once(s,"if($data['is_cover']??true) MediaAsset::query()->where('owner_type',$type)->where('owner_id',$id)->update(['is_cover'=>false]);",
             "if($isCover) MediaAsset::query()->where('owner_type',$type)->where('owner_id',$id)->update(['is_cover'=>false]);",'MediaAsset cover handling')
    s=once(s,"'alt_text'=>$data['alt_text']??null,'is_cover'=>$data['is_cover']??true,",
             "'alt_text'=>$data['alt_text']??null,'is_cover'=>$isCover,",'MediaAsset cover flag')
    s=s.replace("'Content-Type' => $asset->mime_type,","'Content-Type' => $asset->mime_type,\n            'Content-Disposition' => 'inline',")
    s=s.replace("'Content-Type'=>$asset->mime_type,","'Content-Type'=>$asset->mime_type,'Content-Disposition'=>'inline',")
    s=s.replace("Image enregistrée en privé; une vérification des autorisations est nécessaire avant diffusion.","Média enregistré en privé; une vérification des droits et autorisations est nécessaire avant diffusion.")
    s=s.replace("Image ajoutée. Elle apparaîtra lorsque la fiche sera publique.","Média ajouté. Il apparaîtra lorsque la fiche sera publique.")
    p.write_text(s,encoding='utf-8')

# ContentMediaController: safe images plus video/PDF, all still private drafts until review.
p=root/'app/Http/Controllers/Api/V1/Admin/ContentMediaController.php'
if p.exists():
    s=p.read_text(encoding='utf-8')
    s=once(s,"private const MIME_TYPES = ['image/jpeg', 'image/png', 'image/webp'];",
           "private const MIME_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'video/mp4', 'video/webm', 'application/pdf'];",
           'ContentMedia MIME allowlist')
    start=s.find("    private function storeSanitizedImage(")
    end=s.find("    private function adminMediaBase(",start)
    if start<0 or end<0: raise SystemExit('ContentMedia storage anchors missing')
    method=r'''    private function storeSanitizedMedia(UploadedFile $file, string $section, int $contentId): array
    {
        $mime = $file->getMimeType();
        abort_unless(in_array($mime, self::MIME_TYPES, true), 422, 'Format non autorisé. Utilisez JPG, PNG, WebP, MP4, WebM ou PDF.');
        $extension = match ($mime) {
            'image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp',
            'video/mp4' => 'mp4', 'video/webm' => 'webm', 'application/pdf' => 'pdf',
        };
        $path = 'gld/content/'.$section.'/'.$contentId.'/'.Str::uuid().'.'.$extension;
        $size = (int) $file->getSize();
        if (str_starts_with($mime, 'image/')) {
            $info = @getimagesize($file->getRealPath());
            abort_unless($info && in_array($info['mime'] ?? '', ['image/jpeg','image/png','image/webp'], true), 422, 'Image illisible ou format non autorisé.');
            abort_if(($info[0] * $info[1]) > 16000000 || $info[0] > 6000 || $info[1] > 6000, 422, 'Image trop grande; maximum 16 mégapixels.');
            $image = @imagecreatefromstring(file_get_contents($file->getRealPath()));
            abort_unless($image, 422, 'Image illisible.');
            if ($mime === 'image/png' || $mime === 'image/webp') { imagealphablending($image, false); imagesavealpha($image, true); }
            ob_start();
            $written = match ($mime) {
                'image/jpeg' => imagejpeg($image, null, 88),
                'image/png' => imagepng($image, null, 6),
                'image/webp' => imagewebp($image, null, 88),
            };
            $bytes = ob_get_clean();
            imagedestroy($image);
            abort_unless($written && is_string($bytes) && strlen($bytes) > 0, 422, 'Impossible de traiter cette image.');
            $size = strlen($bytes);
            abort_unless(Storage::disk('gld_media')->put($path, $bytes), 500, 'Impossible d’enregistrer le média sécurisé.');
        } else {
            $stored = $file->store('gld/content/'.$section.'/'.$contentId, 'gld_media');
            abort_unless($stored, 500, 'Impossible d’enregistrer le média privé.');
            $path = $stored;
        }
        return ['path'=>$path, 'mime_type'=>$mime, 'file_size'=>$size, 'original_filename'=>Str::limit(basename($file->getClientOriginalName()), 250, '')];
    }

'''
    s=s[:start]+method+s[end:]
    old="""    private function validateImage(Request $request): void
    {
        $request->validate([
            'files' => ['required', 'array', 'min:1', 'max:10'],
            'files.*' => ['required', 'image', 'mimes:jpg,jpeg,png,webp', 'max:5120'],
            'caption' => ['nullable', 'string', 'max:500'],
            'is_cover' => ['sometimes', 'boolean'],
            'photo_consent_confirmed' => ['sometimes', 'boolean'],
            'guardian_photo_consent_confirmed' => ['sometimes', 'boolean'],
        ]);
    }"""
    new="""    private function validateMedia(Request $request): void
    {
        $request->validate([
            'files' => ['required', 'array', 'min:1', 'max:10'],
            'files.*' => ['required', 'file', 'max:15360', 'mimetypes:image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf'],
            'caption' => ['nullable', 'string', 'max:500'],
            'is_cover' => ['sometimes', 'boolean'],
            'photo_consent_confirmed' => ['sometimes', 'boolean'],
            'guardian_photo_consent_confirmed' => ['sometimes', 'boolean'],
        ]);
    }"""
    s=once(s,old,new,'ContentMedia validation')
    s=s.replace('$this->validateImage($request);','$this->validateMedia($request);')
    s=s.replace('$this->storeSanitizedImage($file, $section, $contentId)','$this->storeSanitizedMedia($file, $section, $contentId)')
    s=s.replace("'is_cover' => $request->boolean('is_cover') && $index === 0,",
                "'is_cover' => $request->boolean('is_cover') && $index === 0 && str_starts_with($stored['mime_type'], 'image/'),")
    s=once(s,"$request->validate(['file' => ['required', 'image', 'mimes:jpg,jpeg,png,webp', 'max:5120'], 'photo_consent_confirmed' => ['sometimes','boolean'], 'guardian_photo_consent_confirmed' => ['sometimes','boolean']]);",
             "$request->validate(['file' => ['required', 'file', 'max:15360', 'mimetypes:image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf'], 'photo_consent_confirmed' => ['sometimes','boolean'], 'guardian_photo_consent_confirmed' => ['sometimes','boolean']]);",
             'ContentMedia replacement validation')
    s=s.replace("'Content-Type' => $media->mime_type,","'Content-Type' => $media->mime_type,\n            'Content-Disposition' => 'inline',")
    p.write_text(s,encoding='utf-8')

# Dashboard media UI.
view=root/'resources/views/dashboard.blade.php'
s=view.read_text(encoding='utf-8')
s=once(s,"function gldInstallCreateMedia(path,box){if(!gldMediaConfig[path])return;",
         "function gldInstallCreateMedia(path,box){if(!gldMediaConfig[path]||['/api/v1/admin/resources','/api/v1/admin/gallery'].includes(path))return;",
         'Resource/Gallery create-form handler')
s=s.replace("Image de couverture (JPG, PNG ou WebP · 8 Mo maximum)","Média (JPG, PNG, WebP, MP4, WebM ou PDF · 15 Mo maximum)")
s=s.replace('accept="image/jpeg,image/png,image/webp"','accept="image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf"')
pattern=r"function gldBindPreview\(container\)\{.*?\}\n async function gldUploadCover"
m=re.search(pattern,s,re.S)
if not m: raise SystemExit('Dashboard media preview function not found')
fn=r'''function gldBindPreview(container){
 const input=container.querySelector('[name="gld_cover_image"]'),preview=container.querySelector('.gld-media-preview');
 if(!input||!preview)return;
 input.addEventListener('change',()=>{
  preview.replaceChildren();const file=input.files?.[0];if(!file)return;
  const allowed=['image/jpeg','image/png','image/webp','video/mp4','video/webm','application/pdf'];
  if(!allowed.includes(file.type)||file.size>15*1024*1024){input.value='';preview.textContent='Format non autorisé ou fichier supérieur à 15 Mo.';return;}
  const url=URL.createObjectURL(file);let node;
  if(file.type.startsWith('video/')){node=document.createElement('video');node.controls=true;node.preload='metadata';node.src=url;}
  else if(file.type==='application/pdf'){node=document.createElement('a');node.href=url;node.target='_blank';node.rel='noopener';node.textContent='Ouvrir l’aperçu PDF';}
  else{node=document.createElement('img');node.alt='Aperçu du média';node.src=url;}
  node.style.maxWidth='100%';node.style.maxHeight='180px';node.style.borderRadius='8px';preview.appendChild(node);
 });
}
 async function gldUploadCover'''
s=s[:m.start()]+fn+s[m.end():]
s=once(s,
"async function gldUploadCover(path,id,container){const cfg=gldMediaConfig[path],file=container.querySelector('[name=\"gld_cover_image\"]')?.files?.[0];if(!cfg||!file)return false;const rights=container.querySelector('[name=\"gld_rights_confirmed\"]');if(!rights?.checked)throw new Error('Confirmez les droits et autorisations avant de transférer l’image.');const fd=new FormData();fd.append('image',file);fd.append('alt_text',container.querySelector('[name=\"gld_alt_text\"]')?.value||'');fd.append('is_cover','1');fd.append('rights_confirmed','1');await gldMediaRequest(cfg.url(id),{method:'POST',body:fd});return true;}",
"async function gldUploadCover(path,id,container){const cfg=gldMediaConfig[path],file=container.querySelector('[name=\"gld_cover_image\"]')?.files?.[0];if(!cfg||!file)return false;const rights=container.querySelector('[name=\"gld_rights_confirmed\"]');if(!rights?.checked)throw new Error('Confirmez les droits et autorisations avant de transférer ce média.');const fd=new FormData();fd.append('file',file);fd.append('alt_text',container.querySelector('[name=\"gld_alt_text\"]')?.value||'');fd.append('is_cover',file.type.startsWith('image/')?'1':'0');fd.append('rights_confirmed','1');await gldMediaRequest(cfg.url(id),{method:'POST',body:fd});return true;}",
'Dashboard media upload payload')

# Generic manager uses authenticated preview for image, video and PDF.
start=s.find(" async function gldOpenMediaManager(path,id){")
end=s.find("\n window.gldOpenMediaManager",start)
if start<0 or end<0: raise SystemExit('Generic media manager anchors not found')
manager=r''' async function gldOpenMediaManager(path,id){
 const cfg=gldMediaConfig[path];if(!cfg)return;
 const host=$('moduleLists')||$('moduleView');let panel=host.querySelector('.gld-media-manager');if(panel)panel.remove();
 panel=document.createElement('section');panel.className='admin-form gld-media-manager';
 panel.innerHTML='<div class="toolbar"><h3>Médias du dossier #'+Number(id)+'</h3><button type="button" class="gld-media-close" style="width:auto;background:#667085">Fermer</button></div><form class="gld-media-upload"><div class="form-grid">'+gldMediaPickerMarkup('edit')+'</div><div class="form-actions"><button type="submit">Transférer le média</button></div><div class="form-feedback" aria-live="polite"></div></form><div class="gld-media-list status">Chargement des médias…</div>';
 host.prepend(panel);panel.querySelector('.gld-media-close').onclick=()=>panel.remove();
 const form=panel.querySelector('form');gldBindPreview(form);const list=panel.querySelector('.gld-media-list');
 async function refresh(){
  const d=await gldMediaRequest('/api/v1/admin/media/'+cfg.type+'/'+Number(id));const assets=d.data||[];
  list.innerHTML=assets.length?assets.map(a=>{
   const aid=Number(a.id),url='/api/v1/admin/media/assets/'+aid+'/preview';
   const preview=a.mime_type?.startsWith('video/')?'<video controls preload="metadata" data-gld-preview="'+aid+'" style="max-width:100%;max-height:180px"></video>':a.mime_type==='application/pdf'?'<a data-gld-preview="'+aid+'" href="#" target="_blank" rel="noopener">Ouvrir le PDF</a>':'<img data-gld-preview="'+aid+'" alt="'+escapeHtml(a.alt_text||'Aperçu du média')+'" style="max-width:100%;max-height:160px;object-fit:contain">';
   return '<article class="card" style="margin:10px 0">'+preview+'<p>'+escapeHtml(a.original_filename||'Média')+' · '+Math.ceil(Number(a.file_size||0)/1024)+' Ko</p><p>'+(a.is_cover?'Couverture':'Média')+' · '+(a.publicly_approved?'Autorisation de diffusion accordée':'En attente d’autorisation')+'</p>'+(a.publicly_approved?'':'<button type="button" data-gld-media-approve="'+aid+'">Autoriser la diffusion</button>')+'</article>';
  }).join(''):'<p>Aucun média associé à ce dossier.</p>';
  for(const a of assets){const el=list.querySelector('[data-gld-preview="'+Number(a.id)+'"]');if(!el)continue;try{const headers={'Accept':'application/json',...(localStorage.getItem(tokenKey)?{'Authorization':'Bearer '+localStorage.getItem(tokenKey)}:{})};const response=await fetch('/api/v1/admin/media/assets/'+Number(a.id)+'/preview',{headers});if(!response.ok)throw new Error('Aperçu indisponible');const blobUrl=URL.createObjectURL(await response.blob());if(el.tagName==='A')el.href=blobUrl;else el.src=blobUrl;}catch(_){if(el.tagName==='IMG')el.alt='Aperçu indisponible';else if(el.tagName==='A')el.textContent='PDF indisponible';}}
  list.querySelectorAll('[data-gld-media-approve]').forEach(b=>b.onclick=async()=>{b.disabled=true;try{await gldMediaRequest('/api/v1/admin/media/'+Number(b.dataset.gldMediaApprove)+'/approve',{method:'POST'});await refresh();}catch(e){alert(e.message);b.disabled=false;}});
 }
 form.addEventListener('submit',async ev=>{ev.preventDefault();const fb=form.querySelector('.form-feedback');fb.textContent='Transfert sécurisé…';try{await gldUploadCover(path,id,form);fb.className='form-feedback success';fb.textContent='Média enregistré en privé. Une autorisation est nécessaire avant sa diffusion.';form.reset();form.querySelector('.gld-media-preview').replaceChildren();await refresh();}catch(e){fb.className='form-feedback error';fb.textContent=e.message;}});
 try{await refresh();}catch(e){list.innerHTML='<p class="error">'+escapeHtml(e.message)+'</p>';}
 panel.scrollIntoView({behavior:'smooth',block:'start'});
}'''
s=s[:start]+manager+s[end:]

# Multi-file content media manager (News, Projects, Events, Gallery, Testimonies).
s=s.replace("Ajouter des photos (10 maximum, 5 Mo par image)","Ajouter des médias (images, vidéos MP4/WebM ou PDF · 10 maximum, 15 Mo chacun)")
s=s.replace('accept="image/jpeg,image/png,image/webp" multiple required','accept="image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf" multiple required')
s=s.replace('accept="image/jpeg,image/png,image/webp" data-media-replace','accept="image/jpeg,image/png,image/webp,video/mp4,video/webm,application/pdf" data-media-replace')
s=s.replace("Enregistrer les photos en brouillon","Enregistrer les médias en brouillon")
s=s.replace("Photos enregistrées en brouillon.","Médias enregistrés en brouillon.")
old_local=r"""form.elements.files.addEventListener('change',()=>{$('gldMediaLocalPreview').innerHTML=[...form.elements.files.files].map(file=>'<div class="card"><img alt="Aperçu" src="'+URL.createObjectURL(file)+'" style="width:100%;max-height:160px;object-fit:contain"><p class="status">'+escapeHtml(file.name)+'</p></div>').join('');});"""
new_local=r"""form.elements.files.addEventListener('change',()=>{$('gldMediaLocalPreview').innerHTML=[...form.elements.files.files].map(file=>{const url=URL.createObjectURL(file);const preview=file.type.startsWith('video/')?'<video controls preload="metadata" src="'+url+'" style="width:100%;max-height:160px"></video>':file.type==='application/pdf'?'<a href="'+url+'" target="_blank" rel="noopener">Aperçu PDF</a>':'<img alt="Aperçu" src="'+url+'" style="width:100%;max-height:160px;object-fit:contain">';return '<div class="card">'+preview+'<p class="status">'+escapeHtml(file.name)+'</p></div>';}).join('');});"""
if old_local not in s: raise SystemExit('Content media local preview anchor missing')
s=once(s,old_local,new_local,'Content media local preview')
old_img=r"""'<div><img alt="Aperçu de la photo" src="'+escapeHtml(m.preview_url)+'" style="width:100%;max-height:220px;object-fit:contain;border-radius:8px;background:#f2f4f7"></div><div><b>Photo #'+Number(m.id)"""
new_img=r"""'<div>'+(m.mime_type?.startsWith('video/')?'<video controls preload="metadata" data-media-preview="'+Number(m.id)+'" style="width:100%;max-height:220px"></video>':m.mime_type==='application/pdf'?'<a data-media-preview="'+Number(m.id)+'" href="#" target="_blank" rel="noopener">Ouvrir le PDF</a>':'<img alt="Aperçu du média" data-media-preview="'+Number(m.id)+'" style="width:100%;max-height:220px;object-fit:contain;border-radius:8px;background:#f2f4f7">')+'</div><div><b>Média #'+Number(m.id)"""
s=once(s,old_img,new_img,'Content media list preview')
old_fetch=r"""for(const m of rows){const img=host.querySelector('img[src="'+CSS.escape(m.preview_url)+'"]');if(img){try{const response=await api(m.preview_url);if(!response.ok)throw new Error('Aperçu indisponible');img.src=URL.createObjectURL(await response.blob());}catch(_){img.alt='Aperçu indisponible';}}}"""
new_fetch=r"""for(const m of rows){const preview=host.querySelector('[data-media-preview="'+Number(m.id)+'"]');if(preview){try{const response=await api(m.preview_url);if(!response.ok)throw new Error('Aperçu indisponible');const url=URL.createObjectURL(await response.blob());if(preview.tagName==='A')preview.href=url;else preview.src=url;}catch(_){if(preview.tagName==='IMG')preview.alt='Aperçu indisponible';else if(preview.tagName==='A')preview.textContent='PDF indisponible';}}}"""
s=once(s,old_fetch,new_fetch,'Content media authenticated preview')
s=s.replace("Photo #","Média #").replace("Photo')","Média')")

scripts=re.findall(r"<script\b[^>]*>(.*?)</script>",s,re.S|re.I)
if len(scripts)!=1: raise SystemExit(f'Expected one inline dashboard script, found {len(scripts)}')
js=Path('/tmp/gld-unified-media-dashboard.js');js.write_text(scripts[0],encoding='utf-8')
subprocess.run(['node','--check',str(js)],check=True)
view.write_text(s,encoding='utf-8')
print('GLD media upload overlay: JPG/PNG/WebP, MP4/WebM and PDF; 15 MB per file.')
print('Resource and Gallery creation keeps the dedicated multi-file workflow.')
print('All uploads remain private until review; youth and testimony consent checks remain active.')
print('Dashboard JavaScript syntax OK.')
