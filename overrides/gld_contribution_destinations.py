from pathlib import Path

root = Path('/src/app')
view = root / 'resources/views/gld-contributions.blade.php'
if not view.exists():
    raise SystemExit('GLD contributions view missing; refusing to patch.')

source = view.read_text(encoding='utf-8')
old = '<select id="destination"><option value="Fonds général GLD">Fonds général GLD</option><option value="Missions GLD">Missions GLD</option><option value="Projets GLD">Projets GLD</option><option value="Formations GLD">Formations GLD</option></select>'
new = '<select id="destination"><option value="fund:general">Fonds général GLD</option><option disabled>Chargement des missions, projets et formations publiés…</option></select>'
if old in source:
    source = source.replace(old, new, 1)
elif new not in source:
    raise SystemExit('GLD contribution destination selector anchor missing.')

anchor = '[amount,dest,country,currency].forEach(x=>x.addEventListener(\'input\',update));[dest,country,currency].forEach(x=>x.addEventListener(\'change\',update));update();'
inject = r"""[amount,dest,country,currency].forEach(x=>x.addEventListener('input',update));[dest,country,currency].forEach(x=>x.addEventListener('change',update));
async function loadPublishedDestinations(){
 const feeds=[
  {url:'/api/v1/public/missions',label:'Missions'},
  {url:'/api/v1/public/projects',label:'Projets'},
  {url:'/api/v1/public/courses',label:'Formations'}
 ];
 const groups=[];
 function rows(payload){if(Array.isArray(payload))return payload;if(Array.isArray(payload.data))return payload.data;if(payload.data&&Array.isArray(payload.data.data))return payload.data.data;if(Array.isArray(payload.items))return payload.items;return [];}
 function title(x){return x.title||x.name||x.mission_name||x.project_name||x.course_name||x.label||'';}
 for(const feed of feeds){
  try{
   const response=await fetch(feed.url,{headers:{Accept:'application/json'}});
   if(!response.ok)continue;
   const payload=await response.json();
   const items=rows(payload).filter(x=>x&&title(x));
   if(items.length)groups.push({label:feed.label,items});
  }catch(error){console.warn('Catalogue public GLD indisponible:',feed.label,error);}
 }
 while(dest.options.length>1)dest.remove(1);
 for(const group of groups){
  const optgroup=document.createElement('optgroup');optgroup.label=group.label;
  for(const item of group.items){
   const id=item.id??item.slug??item.code;
   if(id===undefined||id===null)continue;
   const option=document.createElement('option');
   option.value=feedValue(group.label,id);
   option.textContent=title(item);
   optgroup.appendChild(option);
  }
  if(optgroup.children.length)dest.appendChild(optgroup);
 }
 if(!groups.length){
  const option=document.createElement('option');option.disabled=true;option.textContent='Aucune mission, aucun projet ou formation publiés pour le moment';dest.appendChild(option);
 }
 update();
}
function feedValue(label,id){return label.toLowerCase()+':'+String(id);}
loadPublishedDestinations();update();"""
if anchor in source:
    source=source.replace(anchor,inject,1)
elif 'async function loadPublishedDestinations()' not in source:
    raise SystemExit('GLD contribution JavaScript anchor missing.')
view.write_text(source,encoding='utf-8')
print('Published mission, project and course destinations wired to the public catalogue APIs.')
