from pathlib import Path
import sys

root = Path(sys.argv[1])
controller = root / "app/Http/Controllers/Api/V1/Collaboration/WorkspaceController.php"
routes = root / "routes/api.php"
view = root / "resources/views/dashboard.blade.php"

source = controller.read_text(encoding="utf-8")
marker = "public function uploadInternalChatAttachment("
if marker not in source:
    anchor = "    private function ensureMember(Request $request, CollaborationWorkspace $workspace): void\n"
    if anchor not in source:
        raise SystemExit("Workspace membership guard anchor missing; refusing attachment patch.")
    methods = r'''    public function uploadInternalChatAttachment(Request $request, CollaborationWorkspace $workspace)
    {
        $this->ensureMember($request, $workspace);
        abort_unless($workspace->status === 'active', 409, 'Cet espace est archivé.');
        $request->validate(['file' => ['required', 'file', 'max:20480']]);
        $file = $request->file('file');
        $mime = (string) $file->getMimeType();
        $allowed = [
            'image/jpeg', 'image/png', 'image/webp', 'image/gif',
            'application/pdf', 'audio/mpeg', 'audio/mp4', 'audio/ogg',
            'video/mp4', 'video/webm',
        ];
        abort_unless(in_array($mime, $allowed, true), 422, 'Format de fichier non autorisé.');
        $id = (string) \Illuminate\Support\Str::uuid();
        $directory = 'gld/chat/' . $workspace->id;
        $stored = \Illuminate\Support\Facades\Storage::disk('gld_media')->putFileAs($directory, $file, $id);
        abort_unless($stored, 500, 'Le fichier n’a pas pu être enregistré.');
        return response()->json([
            'id' => $id,
            'name' => \Illuminate\Support\Str::limit(basename($file->getClientOriginalName()), 180, ''),
            'mime_type' => $mime,
            'size' => (int) $file->getSize(),
        ], 201)->header('Cache-Control', 'no-store, private');
    }

    public function downloadInternalChatAttachment(Request $request, CollaborationWorkspace $workspace, string $attachment)
    {
        $this->ensureMember($request, $workspace);
        abort_unless($workspace->status === 'active', 404);
        abort_unless(\Illuminate\Support\Str::isUuid($attachment), 404);
        $path = 'gld/chat/' . $workspace->id . '/' . $attachment;
        $disk = \Illuminate\Support\Facades\Storage::disk('gld_media');
        abort_unless($disk->exists($path), 404);
        $name = basename((string) $request->query('name', 'fichier'));
        $name = preg_replace('/[\x00-\x1F\x7F"\\\\\/]+/u', '_', $name) ?: 'fichier';
        $name = \Illuminate\Support\Str::limit($name, 180, '');
        $mime = (string) $request->query('mime', 'application/octet-stream');
        $allowed = [
            'image/jpeg', 'image/png', 'image/webp', 'image/gif',
            'application/pdf', 'audio/mpeg', 'audio/mp4', 'audio/ogg',
            'video/mp4', 'video/webm',
        ];
        if (!in_array($mime, $allowed, true)) $mime = 'application/octet-stream';
        return $disk->response($path, $name, [
            'Content-Type' => $mime,
            'X-Content-Type-Options' => 'nosniff',
            'Cache-Control' => 'private, no-store',
            'Content-Security-Policy' => "default-src 'none'; sandbox",
        ]);
    }

'''
    source = source.replace(anchor, methods + anchor, 1)
    controller.write_text(source, encoding="utf-8")

route_source = routes.read_text(encoding="utf-8")
route_anchor = "        Route::get('/collaboration/workspaces/{workspace}/messages', [WorkspaceController::class, 'messages']);"
if "uploadInternalChatAttachment" not in route_source:
    if route_anchor not in route_source:
        raise SystemExit("Collaboration messages route anchor missing; refusing attachment routes.")
    extra = """
        Route::post('/collaboration/workspaces/{workspace}/attachments', [WorkspaceController::class, 'uploadInternalChatAttachment'])->middleware('throttle:30,1');
        Route::get('/collaboration/workspaces/{workspace}/attachments/{attachment}', [WorkspaceController::class, 'downloadInternalChatAttachment'])->whereUuid('attachment');
"""
    route_source = route_source.replace(route_anchor, route_anchor + extra, 1)
    routes.write_text(route_source, encoding="utf-8")

s = view.read_text(encoding="utf-8")
if "id=\"gldInternalChatCall\"" not in s:
    old = '<div id="gldInternalChatMessages">Vos conversations apparaîtront ici.</div><form id="gldInternalChatComposer">'
    new = '<div id="gldInternalChatMessages">Vos conversations apparaîtront ici.</div><section id="gldInternalChatCall"><div class="gld-ic-call-head"><strong>Appel audio / vidéo</strong><span id="gldInternalCallStatus">Aucun appel en cours</span></div><div class="gld-ic-call-actions"><button type="button" id="gldInternalCallAudio">Appel audio</button><button type="button" id="gldInternalCallVideo">Appel vidéo</button><button type="button" id="gldInternalCallMic" disabled>Couper micro</button><button type="button" id="gldInternalCallCamera" disabled>Couper caméra</button><button type="button" id="gldInternalCallLeave" disabled>Quitter</button></div><div id="gldInternalCallPeople"></div></section><form id="gldInternalChatComposer">'
    if old not in s:
        raise SystemExit("Standalone chat messages HTML anchor missing.")
    s = s.replace(old, new, 1)

if 'id="gldInternalChatFiles"' not in s:
    old = '<textarea id="gldInternalChatText" maxlength="5000" placeholder="Écrire un message…" required></textarea><button type="submit">Envoyer</button>'
    new = '<textarea id="gldInternalChatText" maxlength="5000" placeholder="Écrire un message…"></textarea><label class="gld-ic-file-label" for="gldInternalChatFiles">📎 Joindre fichiers / images</label><input id="gldInternalChatFiles" type="file" multiple accept="image/jpeg,image/png,image/webp,image/gif,application/pdf,audio/mpeg,audio/mp4,audio/ogg,video/mp4,video/webm"><small>5 fichiers maximum · 20 Mo par fichier</small><button type="submit">Envoyer</button>'
    if old not in s:
        raise SystemExit("Standalone chat composer HTML anchor missing.")
    s = s.replace(old, new, 1)

css = r"""
#gldInternalChatCall{border:1px solid #d0d5dd;border-radius:10px;background:#fff;padding:10px}
.gld-ic-call-head,.gld-ic-call-actions{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
#gldInternalCallStatus{font-size:12px;color:#475467}
.gld-ic-call-actions{justify-content:flex-start;margin-top:8px}
.gld-ic-call-actions button{width:auto;padding:8px 11px}
.gld-ic-call-actions button:disabled{opacity:.45}
#gldInternalCallPeople{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin-top:10px}
.gld-ic-call-person{border:1px solid #d0d5dd;border-radius:9px;padding:8px;min-width:0}
.gld-ic-call-person video{width:100%;height:220px;object-fit:contain;background:#111;border-radius:7px}
#gldInternalChatComposer{grid-template-columns:minmax(0,1fr) auto;align-items:center}
#gldInternalChatFiles{max-width:100%;font-size:12px}
.gld-ic-file-label{font-size:13px;font-weight:600;color:#12385b;cursor:pointer}
.gld-chat-bubble img{display:block;max-width:min(360px,100%);max-height:280px;object-fit:contain;margin-top:8px;border-radius:8px}
.gld-chat-attachment{display:block;margin-top:8px;padding:8px;border:1px solid #d0d5dd;border-radius:8px;background:#fff;overflow-wrap:anywhere}
@media(max-width:680px){#gldInternalChatComposer{grid-template-columns:minmax(0,1fr)}#gldInternalChatComposer button{width:100%}.gld-ic-call-actions button{flex:1 1 40%}}
"""
if "/* GLD-INTERNAL-CHAT-MEDIA-V1 */" not in s:
    if "</style>" not in s:
        raise SystemExit("Dashboard style closing anchor missing.")
    s = s.replace("</style>", "/* GLD-INTERNAL-CHAT-MEDIA-V1 */\n" + css + "\n</style>", 1)

js_anchor = " $('gldInternalChatRefresh').addEventListener('click',refresh);"
if "function joinInternalChatCall(withVideo)" not in s:
    js = r'''
 const callStatus=$('gldInternalCallStatus'),callPeople=$('gldInternalCallPeople');
 let internalCallRoom=null,internalSdkPromise=null;
 const callSay=(v,bad=false)=>{callStatus.textContent=v;callStatus.style.color=bad?'#b42318':'';};
 const callButtons=joined=>{['gldInternalCallMic','gldInternalCallCamera','gldInternalCallLeave'].forEach(id=>$(id).disabled=!joined);$('gldInternalCallAudio').disabled=joined;$('gldInternalCallVideo').disabled=joined;};
 const loadInternalLiveKit=()=>{
  if(window.LivekitClient)return Promise.resolve(window.LivekitClient);
  if(!internalSdkPromise)internalSdkPromise=new Promise((resolve,reject)=>{const sc=document.createElement('script');sc.src='https://cdn.jsdelivr.net/npm/livekit-client@2.26.3/dist/livekit-client.umd.min.js';sc.async=true;sc.onload=()=>window.LivekitClient?resolve(window.LivekitClient):reject(new Error('SDK LiveKit indisponible.'));sc.onerror=()=>reject(new Error('Impossible de charger le service d’appel.'));document.head.appendChild(sc);});
  return internalSdkPromise;
 };
 const callTile=(p)=>{let el=callPeople.querySelector('[data-peer="'+CSS.escape(p.identity)+'"]');if(!el){el=document.createElement('div');el.className='gld-ic-call-person';el.dataset.peer=p.identity;const name=document.createElement('strong');name.textContent=p.name||p.identity;el.append(name);callPeople.append(el);}return el;};
 const callAttach=(track,p)=>{const host=callTile(p);const media=track.attach();if(track.kind==='video'){media.autoplay=true;media.playsInline=true;host.querySelectorAll('video').forEach(x=>x.remove());host.append(media);}else{media.autoplay=true;media.style.display='none';host.append(media);}};
 async function joinInternalChatCall(withVideo){
  if(!active||internalCallRoom)return;
  $('gldInternalCallAudio').disabled=true;$('gldInternalCallVideo').disabled=true;callSay('Connexion à l’appel…');
  try{
   const sdk=await loadInternalLiveKit();
   const credentials=await request('/api/v1/collaboration/workspaces/'+active+'/livekit-token',{method:'POST',body:JSON.stringify({})});
   const room=new sdk.Room({adaptiveStream:true,dynacast:true});internalCallRoom=room;
   room.on(sdk.RoomEvent.TrackSubscribed,(track,pub,participant)=>callAttach(track,participant));
   room.on(sdk.RoomEvent.TrackUnsubscribed,track=>track.detach().forEach(el=>el.remove()));
   room.on(sdk.RoomEvent.ParticipantConnected,p=>callTile(p));
   room.on(sdk.RoomEvent.ParticipantDisconnected,p=>callPeople.querySelector('[data-peer="'+CSS.escape(p.identity)+'"]')?.remove());
   room.on(sdk.RoomEvent.Disconnected,()=>{if(internalCallRoom===room){internalCallRoom=null;callPeople.replaceChildren();callButtons(false);callSay('Appel terminé.');}});
   await room.connect(credentials.server_url,credentials.token);
   if(withVideo)await room.localParticipant.enableCameraAndMicrophone();else await room.localParticipant.setMicrophoneEnabled(true);
   callTile({identity:room.localParticipant.identity,name:room.localParticipant.name||'Vous'});
   room.localParticipant.trackPublications.forEach(pub=>{if(pub.track)callAttach(pub.track,room.localParticipant);});
   room.remoteParticipants.forEach(p=>{callTile(p);p.trackPublications.forEach(pub=>{if(pub.track)callAttach(pub.track,p);});});
   callButtons(true);$('gldInternalCallMic').textContent='Couper micro';$('gldInternalCallCamera').textContent=withVideo?'Couper caméra':'Activer caméra';
   callSay((withVideo?'Audio et vidéo':'Audio')+' connecté. '+room.remoteParticipants.size+' autre(s) participant(s).');
  }catch(e){if(internalCallRoom){try{await internalCallRoom.disconnect();}catch(_){}internalCallRoom=null;}callButtons(false);callSay(e.message||'Échec de connexion.',true);}
 }
 $('gldInternalCallAudio').addEventListener('click',()=>joinInternalChatCall(false));
 $('gldInternalCallVideo').addEventListener('click',()=>joinInternalChatCall(true));
 $('gldInternalCallMic').addEventListener('click',async()=>{if(!internalCallRoom)return;const on=!internalCallRoom.localParticipant.isMicrophoneEnabled;await internalCallRoom.localParticipant.setMicrophoneEnabled(on);$('gldInternalCallMic').textContent=on?'Couper micro':'Activer micro';});
 $('gldInternalCallCamera').addEventListener('click',async()=>{if(!internalCallRoom)return;const on=!internalCallRoom.localParticipant.isCameraEnabled;await internalCallRoom.localParticipant.setCameraEnabled(on);$('gldInternalCallCamera').textContent=on?'Couper caméra':'Activer caméra';});
 $('gldInternalCallLeave').addEventListener('click',async()=>{if(internalCallRoom){const room=internalCallRoom;internalCallRoom=null;await room.disconnect();}callPeople.replaceChildren();callButtons(false);callSay('Vous avez quitté l’appel.');});
 function decodeInternalAttachment(encoded){try{return JSON.parse(decodeURIComponent(escape(atob(encoded.replace(/-/g,'+').replace(/_/g,'/')))));}catch(_){return null;}}
 function attachmentUrl(meta){return '/api/v1/collaboration/workspaces/'+active+'/attachments/'+encodeURIComponent(meta.id)+'?name='+encodeURIComponent(meta.name||'fichier')+'&mime='+encodeURIComponent(meta.mime_type||'application/octet-stream');}
 async function fetchAttachmentBlob(url){const response=await fetch(url,{headers:{'Accept':'application/octet-stream','Authorization':'Bearer '+localStorage.getItem(tokenKey)}});if(!response.ok)throw new Error('Impossible de charger la pièce jointe ('+response.status+').');return response.blob();}
 function renderInternalMessage(host,m){
  const article=document.createElement('article');article.className='gld-chat-bubble';
  const who=document.createElement('strong');who.textContent=m.author?.name||m.user?.name||'Membre GLD';
  const raw=String(m.message||m.body||'');const matches=[...raw.matchAll(/\[\[GLD_ATTACHMENT_V1:([A-Za-z0-9_-]+)\]\]/g)];
  const clean=raw.replace(/\[\[GLD_ATTACHMENT_V1:[A-Za-z0-9_-]+\]\]/g,'').trim();
  const body=document.createElement('p');body.textContent=clean;article.append(who);if(clean)article.append(body);
  matches.forEach(match=>{const meta=decodeInternalAttachment(match[1]);if(!meta||!meta.id)return;const url=attachmentUrl(meta);if(String(meta.mime_type||'').startsWith('image/')){const img=document.createElement('img');img.alt=meta.name||'Image jointe';img.loading='lazy';fetchAttachmentBlob(url).then(blob=>{img.src=URL.createObjectURL(blob);}).catch(()=>{img.alt='Image indisponible';});article.append(img);}const link=document.createElement('a');link.className='gld-chat-attachment';link.href='#';link.textContent='📎 '+(meta.name||'Pièce jointe')+' · '+Math.max(1,Math.round((Number(meta.size)||0)/1024))+' Ko';link.addEventListener('click',async ev=>{ev.preventDefault();try{const blob=await fetchAttachmentBlob(url);const objectUrl=URL.createObjectURL(blob);const a=document.createElement('a');a.href=objectUrl;a.download=meta.name||'fichier';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(objectUrl),30000);}catch(err){status(err.message);}});article.append(link);});
  const time=document.createElement('small');time.textContent=m.created_at?new Date(m.created_at).toLocaleString('fr-FR'):'';article.append(time);host.append(article);
 }
 const originalLoadMessages=loadMessages;
 loadMessages=async function(){
  if(!active)return;
  $('gldInternalChatMessages').textContent='Chargement des messages…';
  try{const data=rows(await request('/api/v1/collaboration/workspaces/'+active+'/messages'));const host=$('gldInternalChatMessages');host.replaceChildren();if(!data.length){host.textContent='Aucun message pour le moment.';return;}data.forEach(m=>renderInternalMessage(host,m));host.scrollTop=host.scrollHeight;}
  catch(e){$('gldInternalChatMessages').textContent=e.message;status(e.message);}
 };
 const originalComposer=$('gldInternalChatComposer');
 originalComposer.addEventListener('submit',async e=>{
  e.preventDefault();e.stopImmediatePropagation();if(!active){status('Choisissez d’abord un espace.');return;}
  const field=$('gldInternalChatText'),fileField=$('gldInternalChatFiles'),caption=field.value.trim(),files=Array.from(fileField.files||[]);
  if(!caption&&!files.length){status('Écrivez un message ou choisissez un fichier.');return;}
  if(files.length>5){status('Maximum 5 fichiers par message.');return;}
  const button=e.submitter;button.disabled=true;
  try{
   const markers=[];
   for(const file of files){
    const fd=new FormData();fd.append('file',file);
    const response=await fetch('/api/v1/collaboration/workspaces/'+active+'/attachments',{method:'POST',headers:{'Accept':'application/json','Authorization':'Bearer '+localStorage.getItem(tokenKey)},body:fd});
    const uploaded=await response.json().catch(()=>({}));
    if(!response.ok)throw new Error(uploaded.message||Object.values(uploaded.errors||{}).flat().join(' ')||'Échec du transfert ('+response.status+').');
    const meta={id:uploaded.id,name:uploaded.name,mime_type:uploaded.mime_type,size:uploaded.size};
    const encoded=btoa(unescape(encodeURIComponent(JSON.stringify(meta)))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
    markers.push('[[GLD_ATTACHMENT_V1:'+encoded+']]');
   }
   await request('/api/v1/collaboration/workspaces/'+active+'/messages',{method:'POST',body:JSON.stringify({message:[caption,...markers].filter(Boolean).join('\n')})});
   field.value='';fileField.value='';await loadMessages();status('Message envoyé avec '+files.length+' pièce(s) jointe(s).');
  }catch(err){status(err.message);}finally{button.disabled=false;}
 });
'''
    if js_anchor not in s:
        raise SystemExit("Standalone chat JS insertion anchor missing.")
    s = s.replace(js_anchor, js + "\n" + js_anchor, 1)

view.write_text(s, encoding="utf-8")

# Final layout repair: the chat main panel has four children (heading, messages,
# call controls, composer). Give each a dedicated grid row and prevent overlap.
s = view.read_text(encoding="utf-8")
layout_css = r"""
/* GLD-INTERNAL-CHAT-LAYOUT-FIX-V1 */
#gldInternalChatWindow, #gldInternalChatBody, #gldInternalChatMain { box-sizing:border-box; min-width:0; min-height:0; }
#gldInternalChatBody { height:100%; overflow:hidden; }
#gldInternalChatMain {
  grid-template-rows:auto minmax(110px,1fr) auto auto !important;
  min-height:0 !important; overflow:hidden !important;
}
#gldInternalChatMessages {
  min-height:0 !important; max-height:100%; overflow-y:auto !important;
  display:flex !important; flex-direction:column !important; align-items:stretch !important;
  gap:12px !important; padding:12px !important;
}
#gldInternalChatMessages > .gld-chat-bubble {
  position:relative !important; display:block !important; flex:0 0 auto !important;
  align-self:flex-start !important; width:fit-content !important; max-width:95% !important;
  min-width:0 !important; box-sizing:border-box !important; line-height:1.45 !important;
  margin:0 !important; float:none !important; clear:both !important;
}
#gldInternalChatMessages .gld-chat-bubble p {
  display:block !important; position:static !important; white-space:pre-wrap !important;
  overflow-wrap:anywhere !important; word-break:break-word !important; margin:6px 0 !important;
}
#gldInternalChatCall { position:relative !important; min-width:0 !important; max-width:100% !important; }
#gldInternalChatComposer { position:relative !important; min-width:0 !important; margin:0 !important; }
#gldInternalChatComposer textarea { min-width:0 !important; max-width:100% !important; box-sizing:border-box !important; }
@media(max-width:680px) {
  #gldInternalChatWindow { height:100dvh !important; max-height:100dvh !important; }
  #gldInternalChatBody { grid-template-columns:112px minmax(0,1fr) !important; }
  #gldInternalChatMain { grid-template-rows:auto minmax(90px,1fr) auto auto !important; padding:8px !important; gap:8px !important; }
  #gldInternalChatMessages { padding:8px !important; }
  #gldInternalChatMessages > .gld-chat-bubble { max-width:100% !important; }
}
"""
style_marker = "GLD-INTERNAL-CHAT-LAYOUT-FIX-V1"
if style_marker not in s:
    style_tag = "<style>\\n" + layout_css + "\\n</style>\\n"
    if "</head>" in s:
        s = s.replace("</head>", style_tag + "</head>", 1)
    elif "</style>" in s:
        s = s.replace("</style>", layout_css + "\\n</style>", 1)
    else:
        raise SystemExit("No safe dashboard style insertion point found.")
    view.write_text(s, encoding="utf-8")
print("GLD internal chat layout repaired: independent message, call and composer rows.")
