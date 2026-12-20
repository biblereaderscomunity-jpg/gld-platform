from pathlib import Path
import html, re, subprocess

root = Path(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "/src/app")
vue = root / "resources/js/App.vue"
if not vue.is_file():
    raise SystemExit("App.vue absent: impossible de classer les rubriques sans source publique.")
source = vue.read_text(encoding="utf-8")
template = re.search(r"<template>(.*?)</template>", source, re.S)
if not template:
    raise SystemExit("Template Vue introuvable.")

page_by_section = {
    "accueil": "home", "vision": "about", "realisations": "gallery",
    "activites": "activities", "formations": "training", "missions": "missions",
    "projets": "projects", "applications": "applications", "ressources": "resources",
    "temoignages": "testimonies", "actualites": "news", "contact": "contact",
    "participer": "participation",
}
def extract_texts(fragment):
    result = []
    for raw in re.findall(r">([^<>]+)<", fragment):
        value = html.unescape(raw)
        value = re.sub(r"\{\{.*?\}\}", "", value, flags=re.S)
        value = " ".join(value.split())
        if 3 <= len(value) <= 600 and not re.fullmatch(r"[\W_]+", value) and value not in result:
            result.append(value)
    return result

pages = {}
for match in re.finditer(r"<section\b([^>]*)>(.*?)(?=<section\b|</main>)", template.group(1), re.S | re.I):
    attrs, body = match.group(1), match.group(2)
    ident = re.search(r"\bid\s*=\s*['\"]([^'\"]+)['\"]", attrs, re.I)
    section_id = ident.group(1).lower() if ident else ""
    page = page_by_section.get(section_id, "home")
    for text in extract_texts(body):
        pages.setdefault(text, [])
        if page not in pages[text]:
            pages[text].append(page)

# Include non-section static shell text as home content, without overwriting a section's classification.
for text in extract_texts(template.group(1)):
    pages.setdefault(text, ["home"])
if len(pages) < 30:
    raise SystemExit(f"Catalogue incomplet ({len(pages)} textes); aucune correction appliquée.")

def phpq(value):
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"

catalog = root / "app/Support/SiteContentCatalog.php"
catalog.parent.mkdir(parents=True, exist_ok=True)
all_values = ", ".join(phpq(x) for x in pages)
page_values = ", ".join(phpq(k) + " => [" + ", ".join(phpq(v) for v in values) + "]" for k, values in pages.items())
catalog.write_text(
    "<?php\nnamespace App\\Support;\nfinal class SiteContentCatalog {\n"
    " public static function all(): array { return [" + all_values + "]; }\n"
    " public static function pages(): array { return [" + page_values + "]; }\n"
    " public static function pageFor(string $source): ?string { return self::pages()[$source][0] ?? null; }\n"
    " public static function sourcesForPage(string $page): array { $out=[]; foreach (self::pages() as $source=>$pages) { if (in_array($page,$pages,true)) $out[]=$source; } return $out; }\n"
    "}\n",
    encoding="utf-8"
)

controller = root / "app/Http/Controllers/Api/V1/Admin/SiteContentController.php"
php = controller.read_text(encoding="utf-8")
old = "public function catalog() { return response()->json(['data'=>\\App\\Support\\SiteContentCatalog::all()]); }"
new = "public function catalog() { return response()->json(['data'=>\\App\\Support\\SiteContentCatalog::all(),'pages'=>\\App\\Support\\SiteContentCatalog::pages()]); }"
if php.count(old) != 1:
    raise SystemExit("Endpoint catalogue inattendu; refus d'une modification approximative.")
php = php.replace(old, new, 1)
old_filter = "->when($r->filled('page'),fn($q)=>$q->where('page',$r->string('page')))->orderBy('page')->orderBy('source_text')->paginate(100);"
new_filter = "->when($r->filled('page'),fn($q)=>$q->where(function($q)use($r){$page=(string)$r->string('page');$q->where('page',$page)->orWhereIn('source_text',\\App\\Support\\SiteContentCatalog::sourcesForPage($page));}))->orderBy('page')->orderBy('source_text')->paginate(500);"
if php.count(old_filter) != 1:
    raise SystemExit("Filtre de rubrique API introuvable ou ambigu.")
php = php.replace(old_filter, new_filter, 1)
needle = "$d=$r->validate(['page'=>['required','string','max:80','regex:/^[a-z0-9_-]+$/'],'source_text'=>['required','string','max:600'],'locale'=>['required','string','regex:/^[a-z]{2}(-[A-Z]{2})?$/','max:10'],'content_value'=>['required','string','max:5000']]); return DB::transaction"
replacement = "$d=$r->validate(['page'=>['required','string','max:80','regex:/^[a-z0-9_-]+$/'],'source_text'=>['required','string','max:600'],'locale'=>['required','string','regex:/^[a-z]{2}(-[A-Z]{2})?$/','max:10'],'content_value'=>['required','string','max:5000']]); $d['page']=\\App\\Support\\SiteContentCatalog::pageFor($d['source_text']) ?? $d['page']; return DB::transaction"
if php.count(needle) != 1:
    raise SystemExit("Point d'entrée de sauvegarde introuvable ou ambigu.")
controller.write_text(php.replace(needle, replacement, 1), encoding="utf-8")

view = root / "resources/views/dashboard.blade.php"
ui = view.read_text(encoding="utf-8")
replacements = [
    ('<option value="contact">Contact</option></select>', '<option value="contact">Contact</option><option value="participation">Participation</option></select>'),
    ('let rows=[],catalog=[],saveTimer=null,saveBusy=false,selected=null;', "let rows=[],catalog=[],catalogPages={},editingLocale=$('gldCmsLocale').value,saveTimer=null,saveBusy=false,selected=null;"),
    ("function clearEditor(){selected=null;form.reset();form.elements.source_text.readOnly=false;saveStatus.textContent='Nouveau texte';}", "function clearEditor(){selected=null;editingLocale=$('gldCmsLocale').value;form.reset();form.elements.source_text.readOnly=false;saveStatus.textContent='Nouveau texte';}"),
    ("function choose(x){selected=x;$('gldCmsSourcePicker').value=x.source_text;", "function choose(x){selected=x;editingLocale=x.locale||$('gldCmsLocale').value;$('gldCmsSourcePicker').value=x.source_text;"),
    ("locale:$('gldCmsLocale').value,source_text,content_value", "locale:editingLocale,source_text,content_value"),
    ("async function loadCatalog(){try{const c=await call('/api/v1/admin/site-contents/catalog');catalog=c.data||[];$('gldCmsSourcePicker').innerHTML='<option value=\"\">Choisir un texte du catalogue…</option>'+catalog.map(t=>'<option value=\"'+escapeHtml(t)+'\">'+escapeHtml(t.length>100?t.slice(0,100)+'…':t)+'</option>').join('');}catch(e){$('gldCmsImportStatus').textContent=e.message;}}",
     "function renderSourcePicker(){const page=$('gldCmsPage').value;const items=catalog.filter(t=>!page||(catalogPages[t]||[]).includes(page));$('gldCmsSourcePicker').innerHTML='<option value=\"\">Choisir un texte du catalogue…</option>'+items.map(t=>'<option value=\"'+escapeHtml(t)+'\">'+escapeHtml(t.length>100?t.slice(0,100)+'…':t)+'</option>').join('');}\n async function loadCatalog(){try{const c=await call('/api/v1/admin/site-contents/catalog');catalog=c.data||[];catalogPages=c.pages||{};renderSourcePicker();}catch(e){$('gldCmsImportStatus').textContent=e.message;}}"),
    ("{page:'home',locale:'fr',source_text,content_value:source_text}", "{page:(catalogPages[source_text]||['home'])[0],locale:'fr',source_text,content_value:source_text}"),
    ("$('gldCmsPage').onchange=async()=>{clearTimeout(saveTimer);await saveDraft(false);await load();};", "$('gldCmsPage').onchange=async()=>{clearTimeout(saveTimer);await saveDraft(false);renderSourcePicker();$('gldCmsSourcePicker').value='';await load();};"),
]
scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", ui, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Nombre de scripts dashboard inattendu: {len(scripts)}")
tmp = Path("/tmp/gld-cms-all-sections.js")
tmp.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(tmp)], check=True)
view.write_text(ui, encoding="utf-8")
print(f"CMS multi-rubriques corrigé: {len(pages)} textes classés dans {len({page for assigned in pages.values() for page in assigned})} rubriques.")
