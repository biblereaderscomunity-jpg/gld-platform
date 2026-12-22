from pathlib import Path
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
s = view.read_text(encoding="utf-8")
if "GLD-INTERNAL-CHAT-REBUILD-V1" in s:
    print("Standalone GLD chat already installed.")
    raise SystemExit(0)

css = r"""
/* GLD-INTERNAL-CHAT-REBUILD-V1 */
#gldInternalChatLauncher{position:fixed;right:20px;bottom:20px;z-index:99990;border:0;border-radius:999px;padding:14px 20px;background:#12385b;color:#fff;font-weight:700;box-shadow:0 8px 28px #0003;width:auto;cursor:pointer}
#gldInternalChatOverlay{position:fixed;inset:0;z-index:99991;background:#10182888;display:none;align-items:center;justify-content:center;padding:14px}
#gldInternalChatOverlay.gld-open{display:flex}
#gldInternalChatWindow{width:min(1100px,100%);height:min(820px,94dvh);background:#f8fafc;border-radius:18px;display:grid;grid-template-rows:auto 1fr;overflow:hidden;box-shadow:0 24px 80px #0005;color:#101828}
#gldInternalChatHeader{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 20px;background:#12385b;color:white}
#gldInternalChatHeader h2{margin:0;font-size:20px}
#gldInternalChatClose{width:auto;background:#fff;color:#12385b;border:0;padding:9px 14px}
#gldInternalChatBody{display:grid;grid-template-columns:280px minmax(0,1fr);min-height:0}
#gldInternalChatSidebar{padding:14px;border-right:1px solid #d0d5dd;overflow:auto;background:#fff}
#gldInternalChatMain{display:grid;grid-template-rows:auto minmax(0,1fr) auto;min-width:0;min-height:0;padding:14px;gap:10px}
#gldInternalChatSpaces{display:grid;gap:8px;margin-top:12px}
#gldInternalChatSpaces button{width:100%;text-align:left;background:#f2f4f7;color:#12385b;border:1px solid #d0d5dd}
#gldInternalChatSpaces button[aria-pressed=true]{background:#12385b;color:white}
#gldInternalChatMessages{overflow:auto;display:flex;flex-direction:column;gap:10px;padding:12px;border:1px solid #d0d5dd;border-radius:12px;background:white}
.gld-chat-bubble{max-width:min(780px,95%);padding:10px 13px;border:1px solid #e4e7ec;border-radius:12px;background:#f8fafc;overflow-wrap:anywhere}
.gld-chat-bubble strong{display:block;font-size:12px;color:#344054}
.gld-chat-bubble p{white-space:pre-wrap;margin:6px 0 0}
#gldInternalChatComposer{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px}
#gldInternalChatComposer textarea{width:100%;min-height:56px;max-height:130px;resize:vertical;border:1px solid #d0d5dd;border-radius:10px;padding:10px}
#gldInternalChatComposer button{width:auto;min-width:100px}
#gldInternalChatStatus{font-size:13px;color:#475467;min-height:20px}
#gldInternalChatCreate{margin-top:18px;padding-top:14px;border-top:1px solid #eaecf0}
#gldInternalChatCreate input,#gldInternalChatCreate textarea{width:100%;margin:5px 0 10px;padding:9px;border:1px solid #d0d5dd;border-radius:8px}
#gldInternalChatCreate button{width:100%}
@media(max-width:680px){
 #gldInternalChatLauncher{right:12px;bottom:12px}
 #gldInternalChatOverlay{padding:0}
 #gldInternalChatWindow{height:100dvh;border-radius:0}
 #gldInternalChatBody{grid-template-columns:118px minmax(0,1fr)}
 #gldInternalChatSidebar{padding:8px}
 #gldInternalChatMain{padding:8px}
 #gldInternalChatHeader{padding:12px}
 #gldInternalChatHeader h2{font-size:16px}
 #gldInternalChatComposer{grid-template-columns:minmax(0,1fr)}
 #gldInternalChatComposer button{width:100%}
}
"""
if "</style>" not in s:
    raise SystemExit("Dashboard style anchor not found.")
s = s.replace("</style>", css + "\n</style>", 1)

js = r"""
/* GLD-INTERNAL-CHAT-REBUILD-V1 */
(function(){
 if(window.__gldInternalChatV1) return;
 window.__gldInternalChatV1=true;
 const launcher=document.createElement('button');
 launcher.id='gldInternalChatLauncher';launcher.type='button';launcher.textContent='✉ Chat interne GLD';
 const overlay=document.createElement('div');overlay.id='gldInternalChatOverlay';
 overlay.innerHTML='<section id="gldInternalChatWindow" role="dialog" aria-modal="true" aria-label="Chat interne GLD"><header id="gldInternalChatHeader"><h2>Chat interne GLD</h2><button id="gldInternalChatClose" type="button">Fermer ✕</button></header><div id="gldInternalChatBody"><aside id="gldInternalChatSidebar"><strong>Mes espaces</strong><button id="gldInternalChatRefresh" type="button" style="width:100%;margin-top:10px">Actualiser</button><div id="gldInternalChatSpaces">Chargement…</div><form id="gldInternalChatCreate"><strong>Créer un espace</strong><input name="name" maxlength="180" placeholder="Nom de l’espace" required><textarea name="description" maxlength="3000" placeholder="Description"></textarea><button type="submit">Créer</button></form></aside><main id="gldInternalChatMain"><div><strong id="gldInternalChatTitle">Choisissez un espace</strong><div id="gldInternalChatStatus" role="status"></div></div><div id="gldInternalChatMessages">Vos conversations apparaîtront ici.</div><form id="gldInternalChatComposer"><textarea id="gldInternalChatText" maxlength="5000" placeholder="Écrire un message…" required></textarea><button type="submit">Envoyer</button></form></main></div></section>';
 document.body.append(launcher,overlay);
 const $=id=>document.getElementById(id);
 let active=null,spaces=[];
 const status=(v)=>$('gldInternalChatStatus').textContent=v||'';
 async function request(path,opts){
   const r=await api(path,opts||{});const d=await r.json().catch(()=>({}));
   if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Erreur HTTP '+r.status);
   return d;
 }
 function rows(d){if(Array.isArray(d))return d;if(Array.isArray(d.data))return d.data;if(Array.isArray(d.workspaces))return d.workspaces;if(Array.isArray(d.messages))return d.messages;if(Array.isArray(d.items))return d.items;return [];}
 function open(){overlay.classList.add('gld-open');document.body.style.overflow='hidden';refresh();}
 function close(){overlay.classList.remove('gld-open');document.body.style.overflow='';}
 launcher.addEventListener('click',open);$('gldInternalChatClose').addEventListener('click',close);
 overlay.addEventListener('click',e=>{if(e.target===overlay)close();});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&overlay.classList.contains('gld-open'))close();});
 async function refresh(){
  $('gldInternalChatSpaces').textContent='Chargement…';
  try{
   spaces=rows(await request('/api/v1/collaboration/workspaces'));
   $('gldInternalChatSpaces').replaceChildren();
   if(!spaces.length){$('gldInternalChatSpaces').textContent='Aucun espace disponible pour ce compte.';return;}
   spaces.forEach(w=>{const b=document.createElement('button');b.type='button';b.textContent=w.name||('Espace #'+w.id);b.setAttribute('aria-pressed',String(Number(active)===Number(w.id)));b.addEventListener('click',()=>selectSpace(w.id));$('gldInternalChatSpaces').append(b);});
   if(active&&spaces.some(w=>Number(w.id)===Number(active)))await loadMessages();
  }catch(e){$('gldInternalChatSpaces').textContent=e.message;status(e.message);}
 }
 async function selectSpace(id){
  active=Number(id);$('gldInternalChatTitle').textContent=(spaces.find(w=>Number(w.id)===active)||{}).name||'Conversation';
  [...$('gldInternalChatSpaces').children].forEach(b=>b.setAttribute('aria-pressed',String(b.textContent===$('gldInternalChatTitle').textContent)));
  await loadMessages();
 }
 async function loadMessages(){
  if(!active)return;
  $('gldInternalChatMessages').textContent='Chargement des messages…';
  try{
   const data=rows(await request('/api/v1/collaboration/workspaces/'+active+'/messages'));
   const host=$('gldInternalChatMessages');host.replaceChildren();
   if(!data.length){host.textContent='Aucun message pour le moment.';return;}
   data.forEach(m=>{const article=document.createElement('article');article.className='gld-chat-bubble';const who=document.createElement('strong');who.textContent=m.author?.name||m.user?.name||'Membre GLD';const body=document.createElement('p');body.textContent=m.message||m.body||'';const time=document.createElement('small');time.textContent=m.created_at?new Date(m.created_at).toLocaleString('fr-FR'):'';article.append(who,body,time);host.append(article);});
   host.scrollTop=host.scrollHeight;
  }catch(e){$('gldInternalChatMessages').textContent=e.message;status(e.message);}
 }
 $('gldInternalChatRefresh').addEventListener('click',refresh);
 $('gldInternalChatCreate').addEventListener('submit',async e=>{
  e.preventDefault();const f=e.currentTarget;const data=Object.fromEntries(new FormData(f).entries());
  try{const w=await request('/api/v1/admin/collaboration/workspaces',{method:'POST',body:JSON.stringify({...data,scope_type:'global'})});f.reset();status('Espace créé.');await refresh();if(w.id)await selectSpace(w.id);}
  catch(err){status(err.message);}
 });
 $('gldInternalChatComposer').addEventListener('submit',async e=>{
  e.preventDefault();if(!active){status('Choisissez d’abord un espace.');return;}
  const field=$('gldInternalChatText'),message=field.value.trim();if(!message)return;
  const b=e.submitter;b.disabled=true;
  try{await request('/api/v1/collaboration/workspaces/'+active+'/messages',{method:'POST',body:JSON.stringify({message})});field.value='';await loadMessages();status('Message envoyé.');}
  catch(err){status(err.message);}finally{b.disabled=false;}
 });
})();
(function(){
 const labels=['Collaboration interne','Espaces de collaboration'];
 function isOldChat(el){
  if(!el || !el.matches || !el.matches('a,button,[role="button"],[role="menuitem"]')) return false;
  const t=(el.innerText||el.textContent||'').replace(/\\s+/g,' ').trim();
  return labels.some(x=>t===x || t.startsWith(x+' '));
 }
 function rename(){
  document.querySelectorAll('a,button,[role="button"],[role="menuitem"]').forEach(el=>{
   if(!isOldChat(el) || el.dataset.gldChatReplaced==='1') return;
   const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
   let node,changed=false;
   while((node=walker.nextNode())){
    const old=node.nodeValue;
    for(const label of labels){
     if(old.includes(label)){node.nodeValue=old.replace(label,'Chat interne GLD');changed=true;break;}
    }
   }
   if(changed) el.dataset.gldChatReplaced='1';
  });
 }
 rename();
 const observer=new MutationObserver(rename);
 observer.observe(document.body,{childList:true,subtree:true,characterData:true});
 document.addEventListener('click',function(event){
  const el=event.target.closest('a,button,[role="button"],[role="menuitem"]');
  if(!el || (el.dataset.gldChatReplaced!=='1' && !isOldChat(el))) return;
  event.preventDefault();event.stopImmediatePropagation();
  const launcher=document.getElementById('gldInternalChatLauncher');
  if(launcher) launcher.click();
 },true);
})();
"""
if s.count("</script>") < 1:
    raise SystemExit("Dashboard script anchor not found.")
# Insert before the final script close so the dashboard's api() helper is already defined.
pos=s.rfind("</script>")
s=s[:pos]+js+"\n"+s[pos:]
view.write_text(s,encoding="utf-8")
print("Standalone internal chat launcher installed.")
