from pathlib import Path
import sys
root=Path(sys.argv[1])
view=root/'resources/views/dashboard.blade.php'
s=view.read_text(encoding='utf-8')
if '/* GLD collaboration chat */' not in s:
 s=s.replace('</style>', """
 /* GLD collaboration chat */
 .gld-chat-layout{display:grid;grid-template-columns:minmax(220px,300px) minmax(0,1fr);gap:14px}
 .gld-chat-list,.gld-chat-panel{border:1px solid var(--border);border-radius:12px;background:#fff;padding:14px;min-width:0}
 .gld-chat-list button{display:block;text-align:left;width:100%;margin:6px 0;background:#f8fafc;color:var(--navy);border:1px solid var(--border)}
 .gld-chat-list button[aria-current=true]{background:var(--navy);color:#fff}
 .gld-chat-messages{height:min(52vh,520px);min-height:240px;overflow:auto;border:1px solid var(--border);border-radius:10px;padding:12px;background:#f8fafc}
 .gld-chat-message{max-width:88%;margin:8px 0;padding:10px 12px;background:#fff;border:1px solid var(--border);border-radius:10px;overflow-wrap:anywhere}
 .gld-chat-message small{display:block;color:var(--muted);margin-bottom:4px}
 .gld-chat-compose{display:flex;gap:8px;align-items:flex-end;margin-top:10px}
 .gld-chat-compose textarea{flex:1;min-height:70px;padding:10px;border:1px solid #d0d5dd;border-radius:8px;font:inherit}
 .gld-chat-compose button{width:auto;min-width:100px;margin:0}
 @media(max-width:720px){.gld-chat-layout{grid-template-columns:1fr}.gld-chat-list{max-height:230px;overflow:auto}.gld-chat-messages{height:42vh}}
 </style>""",1)
if 'GLD_INTERNAL_COLLAB_CHAT_V1' not in s:
 js = """
// GLD_INTERNAL_COLLAB_CHAT_V1
(function(){
 const originalOpenModule=window.openModule;
 let activeId=null, refreshHandle=null;
 const request=async(path,options={})=>{
  const headers={'Accept':'application/json',...(options.headers||{})};
  const token=localStorage.getItem(tokenKey);if(token)headers.Authorization='Bearer '+token;
  if(options.body)headers['Content-Type']='application/json';
  const response=await fetch(path,{...options,headers});
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.message||Object.values(data.errors||{}).flat().join(' ')||'Erreur '+response.status);
  return data;
 };
 const rows=p=>Array.isArray(p)?p:(Array.isArray(p?.data)?p.data:(Array.isArray(p?.data?.data)?p.data.data:[]));
 const date=v=>v?new Date(v).toLocaleString('fr-FR'):'';
 const note=(v,bad=false)=>{const e=$('gldChatNotice');if(e){e.textContent=v||'';e.style.color=bad?'#b42318':'#667085';}};
 function mount(){
  $('moduleView').classList.remove('hidden');
  $('moduleView').innerHTML='<div class="card"><div class="toolbar"><div><h2 style="margin:0">Collaboration GLD — Chat d’équipe</h2><p class="status">Échanges réservés aux membres actifs de chaque espace.</p></div><button id="gldChatBack" type="button" style="width:auto;margin:0">Retour</button></div><p id="gldChatNotice" class="status" role="status"></p><div class="gld-chat-layout"><aside class="gld-chat-list"><div class="toolbar"><strong>Mes espaces</strong><button id="gldChatReload" type="button" style="width:auto;margin:0">Actualiser</button></div><div id="gldChatWorkspaceList">Chargement…</div><details style="margin-top:14px"><summary>Créer un espace global</summary><form id="gldChatCreate" class="admin-form"><label>Nom</label><input name="name" maxlength="180" required><label>Description</label><textarea name="description" maxlength="5000"></textarea><button type="submit">Créer l’espace</button></form><p class="status">Nécessite l’autorisation de gestion de collaboration.</p></details></aside><section class="gld-chat-panel"><div id="gldChatHead"><h3>Choisissez un espace</h3></div><div id="gldChatMessages" class="gld-chat-messages" aria-live="polite">Sélectionnez un espace.</div><form id="gldChatCompose" class="gld-chat-compose"><textarea name="message" maxlength="5000" placeholder="Écrire un message…" required disabled></textarea><button type="submit" disabled>Envoyer</button></form></section></div></div>';
  $('gldChatBack').onclick=()=>{if(refreshHandle)clearInterval(refreshHandle);refreshHandle=null;originalOpenModule?.(0);};
  $('gldChatReload').onclick=loadSpaces;$('gldChatCreate').onsubmit=createSpace;$('gldChatCompose').onsubmit=send;
 }
 async function loadSpaces(){
  const host=$('gldChatWorkspaceList');if(!host)return;host.textContent='Chargement…';note('');
  try{
   const list=rows(await request('/api/v1/collaboration/workspaces'));
   if(!list.length){host.textContent='Aucun espace actif ne vous est attribué.';return;}
   host.replaceChildren();
   list.forEach(w=>{const b=document.createElement('button');b.type='button';b.textContent=w.name||('Espace #'+w.id);b.setAttribute('aria-current',String(w.id)===String(activeId)?'true':'false');b.onclick=()=>selectSpace(w.id);host.appendChild(b);});
   if(activeId&&list.some(w=>String(w.id)===String(activeId)))await selectSpace(activeId);else await selectSpace(list[0].id);
  }catch(e){host.textContent=e.message;note(e.message,true);}
 }
 async function selectSpace(id){
  activeId=id;
  try{
   const w=await request('/api/v1/collaboration/workspaces/'+id);
   $('gldChatHead').innerHTML='<h3>'+escapeHtml(w.name)+'</h3><p class="status">'+escapeHtml(w.description||'')+'</p><p class="status">'+(w.active_members_count||0)+' membre(s) actif(s)</p>';
   $('gldChatCompose').elements.message.disabled=false;$('gldChatCompose').querySelector('button').disabled=false;
   [...$('gldChatWorkspaceList').querySelectorAll('button')].forEach(b=>b.setAttribute('aria-current',b.textContent===w.name?'true':'false'));
   await loadMessages();note('');
  }catch(e){note(e.message,true);}
 }
 async function loadMessages(){
  if(!activeId)return;const host=$('gldChatMessages');
  try{
   const payload=await request('/api/v1/collaboration/workspaces/'+activeId+'/messages');
   const list=rows(payload).slice().reverse();host.replaceChildren();
   if(!list.length){host.textContent='Aucun message. Commencez la conversation.';return;}
   list.forEach(m=>{const a=document.createElement('article');a.className='gld-chat-message';a.innerHTML='<small>'+escapeHtml(m.author?.name||'Membre GLD')+' · '+escapeHtml(date(m.created_at))+'</small><div>'+escapeHtml(m.message)+'</div>';host.appendChild(a);});
   host.scrollTop=host.scrollHeight;
  }catch(e){host.textContent=e.message;note(e.message,true);}
 }
 async function send(e){
  e.preventDefault();const form=e.currentTarget,field=form.elements.message,value=field.value.trim();if(!value||!activeId)return;
  const b=form.querySelector('button');b.disabled=true;
  try{await request('/api/v1/collaboration/workspaces/'+activeId+'/messages',{method:'POST',body:JSON.stringify({message:value})});field.value='';await loadMessages();}
  catch(err){note(err.message,true);}finally{b.disabled=false;field.focus();}
 }
 async function createSpace(e){
  e.preventDefault();const form=e.currentTarget,data=Object.fromEntries(new FormData(form).entries());
  try{const w=await request('/api/v1/admin/collaboration/workspaces',{method:'POST',body:JSON.stringify({...data,scope_type:'global'})});form.reset();note('Espace créé.');activeId=w.id;await loadSpaces();}
  catch(err){note(err.message,true);}
 }
 window.openModule=async function(index){
  const m=window.gldModules?.[index];
  if((m?.key||'').toLowerCase()==='collaboration'){
   if(refreshHandle)clearInterval(refreshHandle);mount();await loadSpaces();
   refreshHandle=setInterval(()=>{if(activeId)loadMessages();},20000);return;
  }
  if(refreshHandle)clearInterval(refreshHandle);refreshHandle=null;
  return originalOpenModule?.(index);
 };
})();
"""
 s=s.replace('</script>',js+'\n</script>',1)
view.write_text(s,encoding='utf-8')
print('GLD collaboration chat interface installed.')
