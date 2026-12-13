from pathlib import Path
import re, sys

root = Path(sys.argv[1])
dashboard = root / "resources/views/dashboard.blade.php"
source = dashboard.read_text(encoding="utf-8")

# Add the testimony module only when its existing controller and route are present.
routes = (root / "routes/api.php").read_text(encoding="utf-8")
if "TestimonyController" not in routes or "testimonies" not in routes:
    raise SystemExit("Testimony module not activated: its existing API route is absent; refusing to expose a dead menu item.")

# The current lazy-module overlay renders one subsection at a time.
old = "const configs=moduleViews[m.key]||[];"
new = "const configs=(m.key==='testimonies'?[['Témoignages','/api/v1/admin/testimonies']]:(moduleViews[m.key]||[]));"
if old in source and new not in source:
    source = source.replace(old, new, 1)
elif new not in source:
    raise SystemExit("Testimony navigation insertion point not found.")

# Load the canonical country catalogue and turn free-text country fields into a select.
helper = r"""
async function installCountrySelect(path,host){
 const candidates=[...host.querySelectorAll('input,textarea,select')].filter(el=>/country|pays/i.test((el.name||'')+' '+(el.id||'')));
 if(!candidates.length)return;
 try{
  const response=await api('/api/v1/admin/organization/countries');
  const payload=await response.json();
  if(!response.ok)throw new Error(payload.message||'Liste des pays indisponible.');
  const countries=rowsFrom(payload).filter(c=>c&&((c.name||c.country_name||c.label)));
  if(!countries.length)return;
  for(const field of candidates){
   if(field.tagName==='SELECT')continue;
   const select=document.createElement('select');
   select.name=field.name;select.id=field.id;select.required=field.required;
   select.className=field.className;select.setAttribute('aria-label',field.getAttribute('aria-label')||'Pays');
   const key=(field.name||field.id||'').toLowerCase();
   const useId=key.includes('country_id');
   const current=String(field.value||'').trim().toLowerCase();
   const placeholder=document.createElement('option');placeholder.value='';placeholder.textContent='Sélectionner un pays';select.appendChild(placeholder);
   for(const country of countries){
    const name=String(country.name||country.country_name||country.label);
    const code=String(country.iso_code||country.iso2||country.code||'');
    const value=useId?String(country.id):(key.includes('code')?code:name);
    if(!value)continue;
    const option=document.createElement('option');option.value=value;option.textContent=name;
    if([name.toLowerCase(),code.toLowerCase(),String(country.id)].includes(current))option.selected=true;
    select.appendChild(option);
   }
   if(select.options.length>1)field.replaceWith(select);
  }
 }catch(error){console.warn('GLD country catalogue:',error.message);}
}
"""
if "async function installCountrySelect(path,host)" not in source:
    anchor = "async function openModule(index){"
    if anchor not in source: raise SystemExit("openModule insertion point not found.")
    source = source.replace(anchor, helper + "\n" + anchor, 1)

call = "renderCreateForm(path,host);"
if "renderCreateForm(path,host); await installCountrySelect(path,host);" not in source:
    if call not in source: raise SystemExit("Create-form country selector insertion point not found.")
    source = source.replace(call, "renderCreateForm(path,host); await installCountrySelect(path,host);", 1)

dashboard.write_text(source, encoding="utf-8")

# Add the testimony card to the same permission family as other editorial modules.
controller = root / "app/Http/Controllers/Api/V1/Admin/DashboardController.php"
s = controller.read_text(encoding="utf-8")
if "'key' => 'testimonies'" not in s:
    anchor = "['key' => 'communication', 'label' => 'Communication / actualités', 'permission' => 'communication.manage', 'endpoint' => '/api/v1/admin/news'],"
    if anchor not in s: raise SystemExit("Dashboard communication module anchor not found.")
    s = s.replace(anchor, anchor + "\n            ['key' => 'testimonies', 'label' => 'Témoignages', 'permission' => 'communication.manage', 'endpoint' => '/api/v1/admin/testimonies'],", 1)
controller.write_text(s, encoding="utf-8")

print("GLD country selector and testimony module installed.")
