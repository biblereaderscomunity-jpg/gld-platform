from pathlib import Path
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

anchor = " if(!m){console.warn('GLD module not found for navigation value:',index);return;}"
if "openGldTeamChat(m)" not in source:
    if anchor not in source:
        raise SystemExit("Collaboration module hook not found; refusing patch.")
    source = source.replace(anchor, anchor + "\n if(/collab/i.test(String(m.key||'')+' '+String(m.label||''))){await openGldTeamChat(m);return;}", 1)

js_anchor = "async function openModule(index){"
js = r'''
async function openGldTeamChat(){
 $('moduleView').classList.remove('hidden');
 $('moduleView').innerHTML='<div class="card"><div class="toolbar"><div><h2 style="margin:0">Collaboration GLD — Chat d’équipe</h2><p class="status">Conversations privées réservées aux membres actifs.</p></div><button type="button" id="gldChatBack" style="width:auto">Retour</button></div><div id="gldChatNotice" class="status" aria-live="polite"></div><div class="gld-chat-layout"><aside class="gld-chat-side"><div class="toolbar"><strong>Mes espaces</strong><div><button type="button" id="gldChatRefresh" style="width:auto">Actualiser</button> </div></div><div id="gldChatSpaces">Chargement…</div><details style="margin-top:12px"><summary>Créer un espace global</summary><form id="gldChatCreate" class="admin-form"><label>Nom de l’espace</label><input name="name" maxlength="180" required><label>Description</label><textarea name="description" maxlength="5000"></textarea><button type="submit">Créer l’espace</button></form><p class="status">Réservé aux comptes autorisés à gérer la collaboration.</p></details></aside><section class="gld-chat-main"><div id="gldChatEmpty" class="gld-chat-empty">Choisissez un espace pour afficher les messages.</div><div id="gldChatPanel" hidden><h3 id="gldChatTitle"></h3><div id="gldChatMessages" class="gld-chat-messages" aria-live="polite"></div><form id="gldChatAddMember" class="admin-form"><label>Ajouter un collaborateur — identifiant utilisateur</label><div class="form-grid"><input name="user_id" type="number" min="1" placeholder="ID utilisateur" required><select name="role"><option value="member">Membre</option><option value="coordinator">Coordinateur</option></select></div><button type="submit">Ajouter au groupe</button></form><form id="gldChatSend"><label for="gldChatText">Votre message</label><textarea id="gldChatText" maxlength="5000" required></textarea><button type="submit" style="width:auto">Envoyer</button></form></div></section></div></div>';
 $('gldChatBack').addEventListener('click',closeModule);
 const notice=$('gldChatNotice'),spaces=$('gldChatSpaces'),panel=$('gldChatPanel'),empty=$('gldChatEmpty');
 let activeId=null;
 const call=async(path,opts={})=>{const r=await api(path,opts);const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Erreur HTTP '+r.status);return d;};
 const say=(s,bad=false)=>{notice.textContent=s||'';notice.className=bad?'error':'status';};
 async function refreshSpaces(){
  try{const data=rowsFrom(await call('/api/v1/collaboration/workspaces'));spaces.replaceChildren();
   if(!data.length){spaces.textContent='Aucun espace actif ne vous est attribué.';return;}
   data.forEach(w=>{const b=document.createElement('button');b.type='button';b.className='gld-chat-space';b.textContent=w.name||('Espace #'+w.id);b.setAttribute('aria-pressed',String(Number(w.id)===Number(activeId)));b.addEventListener('click',()=>openSpace(w.id));spaces.appendChild(b);});
  }catch(e){spaces.textContent=e.message;say(e.message,true);}
 }
 async function loadMessages(){
  const host=$('gldChatMessages');host.textContent='Chargement…';
  try{const payload=await call('/api/v1/collaboration/workspaces/'+activeId+'/messages');const messages=rowsFrom(payload).slice().reverse();host.replaceChildren();
   if(!messages.length){host.textContent='Aucun message. Vous pouvez commencer la conversation.';return;}
   messages.forEach(m=>{const item=document.createElement('article');item.className='gld-chat-message';const author=document.createElement('strong');author.textContent=m.author?.name||'Membre GLD';const time=document.createElement('time');time.textContent=m.created_at?new Date(m.created_at).toLocaleString('fr-FR'):'';const body=document.createElement('p');body.textContent=m.message||'';item.append(author,time,body);host.appendChild(item);});host.scrollTop=host.scrollHeight;
  }catch(e){host.textContent=e.message;say(e.message,true);}
 }
 async function openSpace(id){
  activeId=Number(id);await refreshSpaces();empty.hidden=true;panel.hidden=false;
  try{const w=await call('/api/v1/collaboration/workspaces/'+activeId);$('gldChatTitle').textContent=w.name||'Espace de collaboration';await loadMessages();say('Espace ouvert.');}
  catch(e){panel.hidden=true;empty.hidden=false;empty.textContent=e.message;say(e.message,true);}
 }
 $('gldChatRefresh').addEventListener('click',refreshSpaces);
 $('gldChatCreate').addEventListener('submit',async e=>{e.preventDefault();const form=e.currentTarget;const data=Object.fromEntries(new FormData(form).entries());try{const w=await call('/api/v1/admin/collaboration/workspaces',{method:'POST',body:JSON.stringify({...data,scope_type:'global'})});form.reset();say('Espace créé.');await refreshSpaces();if(w.id)await openSpace(w.id);}catch(error){say(error.message,true);}});
 $('gldChatAddMember').addEventListener('submit',async e=>{e.preventDefault();if(!activeId)return;const form=e.currentTarget;const data=Object.fromEntries(new FormData(form).entries());data.user_id=Number(data.user_id);try{await call('/api/v1/admin/collaboration/workspaces/'+activeId+'/members',{method:'POST',body:JSON.stringify(data)});form.reset();say('Collaborateur ajouté.');}catch(error){say(error.message,true);}});

 $('gldChatSend').addEventListener('submit',async e=>{e.preventDefault();const field=$('gldChatText'),message=field.value.trim();if(!activeId||!message)return;const button=e.submitter;button.disabled=true;
  try{await call('/api/v1/collaboration/workspaces/'+activeId+'/messages',{method:'POST',body:JSON.stringify({message})});field.value='';await loadMessages();say('Message envoyé.');}
  catch(error){say(error.message,true);}finally{button.disabled=false;}
 });
 $('moduleView').scrollIntoView({behavior:'smooth',block:'start'});await refreshSpaces();
}
'''
if "async function openGldTeamChat()" not in source:
    if js_anchor not in source:
        raise SystemExit("Dashboard module handler missing; refusing patch.")
    source = source.replace(js_anchor, js + "\nwindow.openGldTeamChat = openGldTeamChat;\nif (window.location.hash === '#collaboration') { setTimeout(function(){ void window.openGldTeamChat(); }, 0); }\n" + js_anchor, 1)

css = r'''        /* GLD team chat */
        .gld-chat-layout{display:grid;grid-template-columns:minmax(210px,280px) minmax(0,1fr);gap:14px}
        .gld-chat-side,.gld-chat-main{min-width:0;padding:14px;border:1px solid var(--border);border-radius:12px;background:#fff}
        .gld-chat-space{margin:4px 0;text-align:left;background:#f8fafc;color:var(--navy);border:1px solid var(--border)}
        .gld-chat-space[aria-pressed="true"]{background:var(--navy);color:#fff}
        .gld-chat-empty{text-align:center;padding:44px 10px;color:var(--muted)}
        .gld-chat-messages{display:flex;flex-direction:column;gap:9px;max-height:440px;overflow:auto;padding:10px;background:#f8fafc;border:1px solid var(--border);border-radius:10px}
        .gld-chat-message{padding:10px 12px;background:#fff;border:1px solid var(--border);border-radius:10px;overflow-wrap:anywhere}
        .gld-chat-message time{display:block;font-size:11px;color:var(--muted)}
        .gld-chat-message p{white-space:pre-wrap;margin:7px 0 0}
        #gldChatSend{margin-top:12px}#gldChatSend textarea{width:100%;min-height:78px;padding:10px;border:1px solid #d0d5dd;border-radius:8px}
        @media(max-width:700px){.gld-chat-layout{grid-template-columns:1fr}}
'''
if "/* GLD team chat */" not in source:
    if "</style>" not in source:
        raise SystemExit("Dashboard style end missing.")
    source = source.replace("</style>", css + "\n    </style>", 1)

# Fallback delegation catches the dashboard navigation control even when its click
# is handled outside openModule() or the module key is not exposed on the element.
listener = r"""
/* gld-collaboration-click-delegate */
document.addEventListener('click', function(event) {
 let node = event.target instanceof Element ? event.target : null;
 let target = null;
 for (let depth = 0; node && depth < 8; depth++, node = node.parentElement) {
  if (node.id === 'moduleView' || node === document.body) break;
  const label = String(node.innerText || node.textContent || '').replace(/\\s+/g, ' ').trim();
  const descriptor = [label, node.getAttribute('aria-label'), node.getAttribute('data-module-key'), node.getAttribute('data-module'), node.id, typeof node.className === 'string' ? node.className : ''].join(' ');
  if (/collab/i.test(descriptor) && label.length > 0 && label.length < 100) { target = node; break; }
 }
 if (!target || target.closest('#moduleView')) return;
 event.preventDefault();
 event.stopImmediatePropagation();
 if (typeof window.openGldTeamChat === 'function') void window.openGldTeamChat();
}, true);
"""
if "gld-collaboration-click-delegate" not in source:
    if source.count("</script>") != 1:
        raise SystemExit("Dashboard script boundary not unique; refusing delegated click patch.")
    source = source.replace("</script>", listener + "\n</script>", 1)
view.write_text(source, encoding="utf-8")
print("GLD team chat interface installed.")
