from pathlib import Path
import re
import sys
import subprocess

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

anchor = "form.querySelector('.form-grid').appendChild(info);"
if "gldResourceEditMediaUpload" not in source:
    if source.count(anchor) != 1:
        raise SystemExit("GLD resource edit media: expected one attachment panel anchor.")
    addition = r"""
    const mediaTools=document.createElement('div');
    mediaTools.id='gldResourceEditMediaUpload';
    mediaTools.className='field';
    mediaTools.style.gridColumn='1/-1';
    mediaTools.innerHTML='<label>Ajouter des fichiers à cette ressource</label><input id="gldResourceEditMediaFiles" type="file" multiple accept="image/jpeg,image/png,image/webp,image/gif,application/pdf,audio/mpeg,audio/mp4,audio/ogg,video/mp4,video/webm"><small>Images, vidéos, audio et PDF · 10 fichiers maximum · 100 Mo par fichier.</small><div class="form-actions"><button type="button" id="gldResourceEditMediaSend">Transférer les fichiers</button></div><p id="gldResourceEditMediaStatus" class="status" role="status" aria-live="polite"></p>';
    form.querySelector('.form-grid').appendChild(mediaTools);

    const snapshot=()=>Array.from(form.elements).filter(el=>el.name && el.type!=='file' && !['submit','button'].includes(el.type)).map(el=>[el.name,el.type==='checkbox'||el.type==='radio'?String(el.checked):String(el.value??'')]).sort((a,b)=>(a[0]+'|'+a[1]).localeCompare(b[0]+'|'+b[1]));
    let originalSnapshot=null;
    queueMicrotask(()=>{originalSnapshot=JSON.stringify(snapshot());});

    // Guard the shared API fetch layer as well as form submission: an unchanged
    // published resource must not receive a metadata PATCH just to add files.
    window.__gldPublishedResourceSaveGuard={id:Number(record.id),status:record.status,record,form,snapshot,originalSnapshot:null};
    queueMicrotask(()=>{if(window.__gldPublishedResourceSaveGuard&&window.__gldPublishedResourceSaveGuard.form===form)window.__gldPublishedResourceSaveGuard.originalSnapshot=JSON.stringify(snapshot());});
    if(!window.__gldPublishedResourceFetchGuard){
      window.__gldPublishedResourceFetchGuard=true;
      const nativeFetch=window.fetch.bind(window);
      window.fetch=function(input,init){
        init=init||{};
        const url=typeof input==='string'?input:(input&&input.url)||'';
        const method=String(init.method||(input&&input.method)||'GET').toUpperCase();
        const guard=window.__gldPublishedResourceSaveGuard;
        if(guard&&guard.status==='published'&&['PATCH','PUT'].includes(method)&&url.split('?')[0]==='/api/v1/admin/resources/'+guard.id&&guard.originalSnapshot!==null&&JSON.stringify(guard.snapshot())===guard.originalSnapshot){
          const message='Les fichiers sont gérés séparément. Aucune information de la ressource n’a changé ; elle reste publiée.';
          const status=document.getElementById('gldResourceEditMediaStatus');
          if(status)status.textContent=message;
          if(typeof window.gldDashboardNotify==='function')window.gldDashboardNotify(message,'success');
          return Promise.resolve(new Response(JSON.stringify({message,resource:guard.record}),{status:200,headers:{'Content-Type':'application/json'}}));
        }
        return nativeFetch(input,init);
      };
    }
    form.addEventListener('submit',event=>{
      if(record.status==='published'&&originalSnapshot!==null&&JSON.stringify(snapshot())===originalSnapshot){
        event.preventDefault();event.stopImmediatePropagation();
        const status=document.getElementById('gldResourceEditMediaStatus');
        if(status)status.textContent='Aucune modification des informations à enregistrer. Les fichiers transférés sont déjà associés ; la ressource reste publiée.';
      }
    },true);

    const mediaSend=document.getElementById('gldResourceEditMediaSend');
    mediaSend.addEventListener('click',async()=>{
      const picker=document.getElementById('gldResourceEditMediaFiles');
      const status=document.getElementById('gldResourceEditMediaStatus');
      const files=picker.files;
      if(!files||!files.length){status.textContent='Sélectionnez au moins un fichier.';return;}
      if(files.length>10){status.textContent='Maximum 10 fichiers par transfert.';return;}
      if(Array.from(files).some(file=>file.size>100*1024*1024)){status.textContent='Chaque fichier doit faire 100 Mo maximum.';return;}
      mediaSend.disabled=true;status.textContent='Préparation du transfert…';
      try{
        const data=new FormData();Array.from(files).forEach(file=>data.append('files[]',file));
        const xhr=new XMLHttpRequest();
        const uploadResult=await new Promise((resolve,reject)=>{
          xhr.open('POST','/api/v1/admin/resources/'+Number(record.id)+'/files',true);
          xhr.setRequestHeader('Accept','application/json');
          xhr.setRequestHeader('Authorization','Bearer '+localStorage.getItem(tokenKey));
          xhr.timeout=600000;
          xhr.upload.onprogress=event=>{
            if(event.lengthComputable)status.textContent='Transfert en cours… '+Math.round(event.loaded/event.total*100)+' %';
          };
          xhr.onload=()=>{let body={};try{body=JSON.parse(xhr.responseText||'{}');}catch(_){};if(xhr.status>=200&&xhr.status<300)resolve(body);else reject(new Error(body.message||Object.values(body.errors||{}).flat().join(' ')||'Échec du transfert (HTTP '+xhr.status+').'));};
          xhr.onerror=()=>reject(new Error('Connexion interrompue pendant le transfert. Vérifiez le réseau et réessayez.'));
          xhr.ontimeout=()=>reject(new Error('Le transfert a dépassé 10 minutes. Réessayez avec une connexion plus stable ou un fichier plus petit.'));
          xhr.onabort=()=>reject(new Error('Transfert annulé.'));
          xhr.send(data);
        });
        status.textContent=(uploadResult.message||'Fichiers transférés.')+' '+(uploadResult.files||[]).length+' fichier(s) ajouté(s).';
        picker.value='';
        if(typeof window.gldDashboardNotify==='function')window.gldDashboardNotify('Fichiers associés à la ressource.','success');
      }catch(error){status.textContent=error.message||'Le transfert a échoué.';}
      finally{mediaSend.disabled=false;}
    });
"""
    source = source.replace(anchor, anchor + "\n" + addition, 1)

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit("GLD resource edit media: expected one dashboard script.")
check = Path("/tmp/gld-resource-edit-media.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD resource media upload uses XHR progress and published metadata save guard; JavaScript syntax OK.")
