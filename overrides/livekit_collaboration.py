from pathlib import Path
import sys

root = Path(sys.argv[1])
routes = root / 'routes/api.php'
controller = root / 'app/Http/Controllers/Api/V1/Collaboration/WorkspaceController.php'
view = root / 'resources/views/dashboard.blade.php'
services = root / 'config/services.php'

cfg = services.read_text()
if "'livekit' => [" not in cfg:
    if 'return [' not in cfg: raise SystemExit('services.php config array anchor missing')
    cfg = cfg.replace('return [', """return [
    'livekit' => [
        'url' => env('LIVEKIT_URL'),
        'key' => env('LIVEKIT_API_KEY'),
        'secret' => env('LIVEKIT_API_SECRET'),
    ],""", 1)
    services.write_text(cfg)

s = routes.read_text()
route = "        Route::post('/collaboration/workspaces/{workspace}/livekit-token', [WorkspaceController::class, 'livekitToken'])->middleware('throttle:10,1');"
if route not in s:
    anchor = "        Route::get('/collaboration/workspaces/{workspace}/messages', [WorkspaceController::class, 'messages']);"
    if anchor not in s: raise SystemExit('API collaboration route anchor missing')
    routes.write_text(s.replace(anchor, anchor + "\n" + route, 1))

s = controller.read_text()
if 'public function livekitToken(' not in s:
    anchor = '    private function ensureMember(Request $request, CollaborationWorkspace $workspace): void\n'
    method = r'''    public function livekitToken(Request $request, CollaborationWorkspace $workspace)
    {
        $this->ensureMember($request, $workspace);
        abort_unless($workspace->status === 'active', 409, 'Cet espace est archivé.');

        $apiKey = (string) config('services.livekit.key', '');
        $apiSecret = (string) config('services.livekit.secret', '');
        $serverUrl = (string) config('services.livekit.url', '');
        abort_if($apiKey === '' || $apiSecret === '' || $serverUrl === '', 503,
            'Le service d’appel audio/vidéo n’est pas encore configuré.');

        $user = $request->user();
        $now = time();
        $roomName = 'gld-collaboration-' . $workspace->id;
        $claims = [
            'iss' => $apiKey,
            'sub' => 'gld-user-' . $user->id,
            'nbf' => $now - 60,
            'exp' => $now + 3600,
            'name' => (string) $user->name,
            'video' => [
                'roomJoin' => true, 'room' => $roomName,
                'canPublish' => true, 'canSubscribe' => true, 'canPublishData' => true,
            ],
        ];
        $encode = static fn (string $value): string => rtrim(strtr(base64_encode($value), '+/', '-_'), '=');
        $unsigned = $encode(json_encode(['alg' => 'HS256', 'typ' => 'JWT'], JSON_THROW_ON_ERROR)) . '.'
            . $encode(json_encode($claims, JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));
        $signature = $encode(hash_hmac('sha256', $unsigned, $apiSecret, true));

        // Verify the configured LiveKit URL/key/secret pair server-side without exposing credentials.
        $probeClaims = [
            'iss' => $apiKey, 'sub' => 'gld-server-probe',
            'nbf' => $now - 60, 'exp' => $now + 60,
            'video' => ['roomList' => true],
        ];
        $probeUnsigned = $encode(json_encode(['alg' => 'HS256', 'typ' => 'JWT'], JSON_THROW_ON_ERROR)) . '.'
            . $encode(json_encode($probeClaims, JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));
        $probeToken = $probeUnsigned . '.' . $encode(hash_hmac('sha256', $probeUnsigned, $apiSecret, true));
        $httpUrl = preg_replace('/^wss:/i', 'https:', $serverUrl);
        try {
            $probe = \Illuminate\Support\Facades\Http::timeout(8)->acceptJson()
                ->withToken($probeToken)
                ->post(rtrim($httpUrl, '/') . '/twirp/livekit.RoomService/ListRooms', ['names' => [$roomName]]);
            if ($probe->status() === 401) {
                \Illuminate\Support\Facades\Log::warning('LiveKit credential probe rejected: HTTP 401');
                return response()->json([
                    'message' => 'LiveKit refuse la clé ou le secret configuré. Vérifier la paire API du même projet.',
                    'diagnostic' => 'LIVEKIT_CREDENTIALS_REJECTED',
                ], 502);
            }
        } catch (\Throwable $exception) {
            \Illuminate\Support\Facades\Log::warning('LiveKit credential probe failed: ' . get_class($exception));
            return response()->json([
                'message' => 'Le serveur GLD ne parvient pas à joindre le serveur LiveKit configuré.',
                'diagnostic' => 'LIVEKIT_SERVER_UNREACHABLE',
            ], 502);
        }

        return response()->json([
            'server_url' => $serverUrl, 'token' => $unsigned . '.' . $signature,
            'room' => $roomName, 'expires_in' => 3600,
        ])->header('Cache-Control', 'no-store, private');
    }

'''
    if anchor not in s: raise SystemExit('Controller insertion anchor missing')
    controller.write_text(s.replace(anchor, method + anchor, 1))

s = view.read_text()
html_anchor = '<h3 id="gldChatTitle"></h3><div id="gldChatMessages"'
html = '<h3 id="gldChatTitle"></h3><section id="gldCallBox" class="gld-call-box"><div class="gld-call-head"><strong>Appel audio / vidéo</strong><span id="gldCallStatus" role="status">Aucun appel en cours</span></div><div class="gld-call-actions"><button type="button" id="gldCallAudio">Rejoindre en audio</button><button type="button" id="gldCallVideo">Rejoindre en vidéo</button><button type="button" id="gldCallMic" disabled>Couper le micro</button><button type="button" id="gldCallCamera" disabled>Couper la caméra</button><button type="button" id="gldCallLeave" disabled>Quitter l’appel</button></div><div id="gldCallParticipants" class="gld-call-participants" aria-live="polite"></div></section><div id="gldChatMessages"'
if 'id="gldCallBox"' not in s:
    if html_anchor not in s: raise SystemExit('Chat panel HTML anchor missing')
    s = s.replace(html_anchor, html, 1)

s = s.replace("$('gldChatBack').addEventListener('click',closeModule);", "$('gldChatBack').addEventListener('click',async()=>{if(gldCallRoom){const room=gldCallRoom;gldCallRoom=null;await room.disconnect();}closeModule();});")
s = s.replace("activeId=Number(id);await refreshSpaces();", "if(gldCallRoom && activeId!==Number(id)){const room=gldCallRoom;gldCallRoom=null;await room.disconnect();callGrid.replaceChildren();callBox.classList.remove('gld-call-active');syncCallButtons(false);setCallStatus('Appel terminé.');}activeId=Number(id);await refreshSpaces();")

js_anchor = " $('gldChatRefresh').addEventListener('click',refreshSpaces);"
js = r''' const callBox=$('gldCallBox'),callStatus=$('gldCallStatus'),callGrid=$('gldCallParticipants');
 let gldCallRoom=null,gldCallSdkPromise=null;
 const setCallStatus=(message,bad=false)=>{callStatus.textContent=message;callStatus.style.color=bad?'#b42318':'';};
 const loadLiveKitSdk=()=>{
  if(window.LivekitClient)return Promise.resolve(window.LivekitClient);
  if(!gldCallSdkPromise)gldCallSdkPromise=new Promise((resolve,reject)=>{const script=document.createElement('script');script.src='https://cdn.jsdelivr.net/npm/livekit-client@2.26.3/dist/livekit-client.umd.min.js';script.async=true;script.onload=()=>window.LivekitClient?resolve(window.LivekitClient):reject(new Error('SDK LiveKit indisponible.'));script.onerror=()=>reject(new Error('Impossible de charger le service d’appel.'));document.head.appendChild(script);});
  return gldCallSdkPromise;
 };
 const participantTile=(identity,name)=>{let tile=callGrid.querySelector('[data-participant="'+CSS.escape(identity)+'"]');if(!tile){tile=document.createElement('div');tile.className='gld-call-tile';tile.dataset.participant=identity;const label=document.createElement('strong');label.textContent=name||identity;const media=document.createElement('div');media.className='gld-call-media';tile.append(label,media);callGrid.appendChild(tile);}return tile.querySelector('.gld-call-media');};
 const attachCallTrack=(track,participant)=>{const host=participantTile(participant.identity,participant.name);if(track.kind==='video'){const el=track.attach();el.autoplay=true;el.playsInline=true;host.querySelectorAll('video').forEach(x=>x.remove());host.appendChild(el);}else if(track.kind==='audio'){const el=track.attach();el.autoplay=true;el.style.display='none';host.appendChild(el);}};
 const removeCallTrack=track=>{track.detach().forEach(el=>el.remove());};
 const renderLocalTracks=()=>{if(!gldCallRoom)return;participantTile(gldCallRoom.localParticipant.identity,gldCallRoom.localParticipant.name||'Vous');gldCallRoom.localParticipant.trackPublications.forEach(pub=>{if(pub.track)attachCallTrack(pub.track,gldCallRoom.localParticipant);});};
 const syncCallButtons=joined=>{['gldCallMic','gldCallCamera','gldCallLeave'].forEach(id=>$(id).disabled=!joined);$('gldCallAudio').disabled=joined;$('gldCallVideo').disabled=joined;};
 async function joinGldCall(withVideo){
  if(!activeId||gldCallRoom)return;
  $('gldCallAudio').disabled=true;$('gldCallVideo').disabled=true;setCallStatus('Connexion à l’appel…');
  try{
   const sdk=await loadLiveKitSdk();
   const credentials=await call('/api/v1/collaboration/workspaces/'+activeId+'/livekit-token',{method:'POST',body:JSON.stringify({})});
   const room=new sdk.Room({adaptiveStream:true,dynacast:true});gldCallRoom=room;
   room.on(sdk.RoomEvent.TrackSubscribed,(track,publication,participant)=>attachCallTrack(track,participant));
   room.on(sdk.RoomEvent.TrackUnsubscribed,track=>removeCallTrack(track));
   room.on(sdk.RoomEvent.ParticipantConnected,participant=>{participantTile(participant.identity,participant.name);});
   room.on(sdk.RoomEvent.ParticipantDisconnected,participant=>{const tile=callGrid.querySelector('[data-participant="'+CSS.escape(participant.identity)+'"]');if(tile)tile.remove();});
   room.on(sdk.RoomEvent.Disconnected,()=>{if(gldCallRoom===room){gldCallRoom=null;callBox.classList.remove('gld-call-active');callGrid.replaceChildren();callBox.classList.remove('gld-call-active');syncCallButtons(false);setCallStatus('Appel terminé.');}});
   await room.connect(credentials.server_url,credentials.token);
   if(withVideo)await room.localParticipant.enableCameraAndMicrophone();else await room.localParticipant.setMicrophoneEnabled(true);
   renderLocalTracks();callBox.classList.add('gld-call-active');syncCallButtons(true);$('gldCallMic').textContent='Couper le micro';$('gldCallCamera').textContent=withVideo?'Couper la caméra':'Activer la caméra';setCallStatus((withVideo?'Vidéo et audio connectés':'Audio connecté — caméra désactivée')+' · '+room.remoteParticipants.size+' autre(s) participant(s).');
   room.remoteParticipants.forEach(p=>{participantTile(p.identity,p.name);p.trackPublications.forEach(pub=>{if(pub.track)attachCallTrack(pub.track,p);});});
  }catch(error){if(gldCallRoom){try{await gldCallRoom.disconnect();}catch(_){}gldCallRoom=null;}callBox.classList.remove('gld-call-active');syncCallButtons(false);setCallStatus(error.message||'Échec de connexion.',true);}
 }
 $('gldCallAudio').addEventListener('click',()=>joinGldCall(false));
 $('gldCallVideo').addEventListener('click',()=>joinGldCall(true));
 $('gldCallMic').addEventListener('click',async()=>{if(!gldCallRoom)return;const enabled=!gldCallRoom.localParticipant.isMicrophoneEnabled;await gldCallRoom.localParticipant.setMicrophoneEnabled(enabled);$('gldCallMic').textContent=enabled?'Couper le micro':'Activer le micro';});
 $('gldCallCamera').addEventListener('click',async()=>{if(!gldCallRoom)return;const enabled=!gldCallRoom.localParticipant.isCameraEnabled;await gldCallRoom.localParticipant.setCameraEnabled(enabled);$('gldCallCamera').textContent=enabled?'Couper la caméra':'Activer la caméra';});
 $('gldCallLeave').addEventListener('click',async()=>{if(gldCallRoom){const room=gldCallRoom;gldCallRoom=null;await room.disconnect();}callBox.classList.remove('gld-call-active');callGrid.replaceChildren();syncCallButtons(false);setCallStatus('Vous avez quitté l’appel.');$('gldCallMic').textContent='Couper le micro';$('gldCallCamera').textContent='Couper la caméra';});
'''
if 'function joinGldCall(withVideo)' not in s:
    if js_anchor not in s: raise SystemExit('Chat refresh JS anchor missing')
    s = s.replace(js_anchor, js + '\n' + js_anchor, 1)

css = r'''        .gld-call-box{margin:12px 0 16px;padding:12px;border:1px solid var(--border);border-radius:12px;background:#f8fafc}
        .gld-call-head,.gld-call-actions{display:flex;gap:8px;align-items:center;justify-content:space-between;flex-wrap:wrap}
        #gldCallStatus{font-size:12px;color:var(--muted)}.gld-call-actions{justify-content:flex-start;margin-top:10px}
        .gld-call-actions button{width:auto;padding:8px 11px;font-size:12px}.gld-call-actions button:disabled{opacity:.45;cursor:not-allowed}
        .gld-call-participants{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-top:14px}
        .gld-call-tile{min-width:0;padding:10px;border:1px solid var(--border);border-radius:12px;background:#fff;overflow:hidden}
        .gld-call-tile strong{display:block;font-size:13px;margin-bottom:8px}.gld-call-media video{display:block;width:100%;height:clamp(180px,32vh,420px);object-fit:contain;border-radius:8px;background:#111}
        .gld-call-box.gld-call-active{position:fixed;inset:12px;z-index:99999;margin:0;padding:clamp(12px,2vw,24px);display:flex;flex-direction:column;max-height:calc(100dvh - 24px);overflow:hidden;background:#fff;border:1px solid #cbd5e1;border-radius:18px;box-shadow:0 20px 80px rgba(0,0,0,.35)}
        .gld-call-active .gld-call-head{flex:0 0 auto}.gld-call-active .gld-call-actions{flex:0 0 auto}
        .gld-call-active .gld-call-participants{flex:1 1 auto;min-height:0;overflow:auto;align-content:start;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr))}
        .gld-call-active .gld-call-tile{min-height:180px}.gld-call-active .gld-call-media video{height:clamp(220px,48vh,560px)}
        @media(max-width:600px){.gld-call-actions button{flex:1 1 42%}.gld-call-participants{grid-template-columns:repeat(2,minmax(0,1fr))}.gld-call-box.gld-call-active{inset:0;max-height:100dvh;border-radius:0;padding:calc(12px + env(safe-area-inset-top)) 12px calc(12px + env(safe-area-inset-bottom))}.gld-call-active .gld-call-participants{grid-template-columns:1fr}.gld-call-active .gld-call-media video{height:34vh}}
'''
if '/* GLD LiveKit calls */' not in s:
    if '</style>' not in s: raise SystemExit('Dashboard style close missing')
    s = s.replace('</style>', css + '\n        /* GLD LiveKit calls */\n    </style>', 1)
view.write_text(s)
print('GLD LiveKit call integration overlay applied.')
