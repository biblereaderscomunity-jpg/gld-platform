from pathlib import Path
import re

root = Path("/src/app")
app = root / "resources/js/App.vue"
css = root / "resources/css/app.css"

if not app.is_file() or not css.is_file():
    raise SystemExit("GLD central navigation: Vue application or stylesheet not found; refusing deployment patch.")

source = app.read_text(encoding="utf-8")
style = css.read_text(encoding="utf-8")
marker = "GLD_CENTRAL_SECTION_SWITCH_V1"

if marker in source and marker in style:
    print("GLD central section navigation already installed.")
    raise SystemExit(0)
if marker in source or marker in style:
    raise SystemExit("Incomplete GLD central navigation patch; refusing a partial re-patch.")

api_anchor = "const api = '/api/v1/public/contact-requests';"
if source.count(api_anchor) != 1:
    raise SystemExit("GLD central navigation: expected API initialization anchor exactly once.")

state = """
// GLD_CENTRAL_SECTION_SWITCH_V1
const activeSection = ref('accueil');
const allowedSections = ['accueil', 'vision', 'activites', 'formations', 'missions', 'projets', 'applications', 'ressources', 'temoignages', 'actualites', 'contact', 'participer'];

function syncSectionFromHash() {
  const section = window.location.hash.replace(/^#/, '');
  if (allowedSections.includes(section)) activeSection.value = section;
}

function selectSection(section) {
  if (!allowedSections.includes(section)) return;
  activeSection.value = section;
  const hash = '#' + section;
  if (window.location.hash !== hash) window.history.pushState({ gldSection: section }, '', hash);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
"""
source = source.replace(api_anchor, api_anchor + "\n" + state, 1)

nav = {
    "Accueil": "accueil",
    "À propos": "vision",
    "Activités": "activites",
    "Formations": "formations",
    "Missions": "missions",
    "Projets": "projets",
    "Applications": "applications",
    "Ressources": "ressources",
    "Témoignages": "temoignages",
    "Actualités": "actualites",
    "Contact": "contact",
}
for label, key in nav.items():
    old = f'<a href="#{ "vision" if key == "vision" else key }">{label}</a>'
    new = (
        f'<a href="#{ "vision" if key == "vision" else key }" '
        f':class="{{ \'is-active\': activeSection === \'{key}\' }}" '
        f':aria-current="activeSection === \'{key}\' ? \'page\' : null" '
        f'@click.prevent="selectSection(\'{key}\')">{label}</a>'
    )
    if source.count(old) != 1:
        raise SystemExit(f"GLD central navigation: expected one menu link for {label}.")
    source = source.replace(old, new, 1)

cta_old = '<a href="#participer" class="nav-cta">Participer</a>'
cta_new = """<details class="gld-participate-menu"><summary>Participer</summary><div class="gld-participate-submenu">
<a href="/contribuer#proposer">Proposer une idée / s’engager</a>
<a href="/contribuer#contribution-financiere">Participer financièrement</a>
<a href="/transfer">Applications de transfert</a>
<a href="/transfer#prestataires">Prestataires et applications</a>
</div></details>"""
if source.count(cta_old) != 1:
    raise SystemExit("GLD central navigation: participation menu action not found exactly once.")
source = source.replace(cta_old, cta_new, 1)
cta_new = '<a href="#participer" class="nav-cta" @click.prevent="selectSection(\'participer\')">Participer</a>'
if source.count(cta_old) != 1:
    raise SystemExit("GLD central navigation: participation menu action not found exactly once.")
source = source.replace(cta_old, cta_new, 1)

brand_old = '<a class="brand" href="#accueil">'
brand_new = '<a class="brand" href="#accueil" @click.prevent="selectSection(\'accueil\')">'
if source.count(brand_old) != 1:
    raise SystemExit("GLD central navigation: brand home link not found exactly once.")
source = source.replace(brand_old, brand_new, 1)

primary_old = '<a class="primary-link" href="#participer">'
primary_new = '<a class="primary-link" href="#participer" @click.prevent="selectSection(\'participer\')">'
if source.count(primary_old) != 2:
    raise SystemExit("GLD central navigation: expected two participation calls to action.")
source = source.replace(primary_old, primary_new)

sections = {
    'accueil': '<section id="accueil" class="hero">',
    'vision': '<section id="vision" class="intro-section">',
    'realisations': '<section id="realisations" class="gallery-section">',
    'activites': '<section id="activites" class="catalog-section">',
    'formations': '<section id="formations" class="catalog-section muted-section">',
    'missions': '<section id="missions" class="catalog-section">',
    'projets': '<section id="projets" class="catalog-section muted-section">',
    'applications': '<section id="applications" class="catalog-section">',
    'ressources': '<section id="ressources" class="catalog-section muted-section">',
    'temoignages': '<section id="temoignages" class="catalog-section">',
    'actualites': '<section id="actualites" class="catalog-section muted-section">',
    'contact': '<section id="contact" class="catalog-section contact-intro">',
    'participer': '<section id="participer" class="participate-section">',
}
for section, opening in sections.items():
    if source.count(opening) != 1:
        raise SystemExit(f"GLD central navigation: section opening not found exactly once: {section}.")
    source = source.replace(opening, opening[:-1] + f' v-show="activeSection === \'{ "activites" if section == "realisations" else section }\'">', 1)

chat_opening = '<section class="chat-section">'
if source.count(chat_opening) != 1:
    raise SystemExit("GLD central navigation: participation conversation section not found exactly once.")
source = source.replace(chat_opening, '<section class="chat-section" v-show="activeSection === \'participer\'">', 1)

mounted = "onMounted(() => {\n  loadGallery();"
if source.count(mounted) != 1:
    raise SystemExit("GLD central navigation: Vue mount hook anchor not found exactly once.")
source = source.replace(
    mounted,
    "onMounted(() => {\n  syncSectionFromHash();\n  window.addEventListener('popstate', syncSectionFromHash);\n  window.addEventListener('hashchange', syncSectionFromHash);\n  loadGallery();",
    1,
)

style += """

/* GLD_CENTRAL_SECTION_SWITCH_V1 */
.topbar nav a.is-active:not(.nav-cta){
  color:#10243A;
  font-weight:700;
  border-bottom:2px solid #C5A15A;
}
.topbar nav a.nav-cta{
  background:#10243A;
  color:#fff;
  border-bottom:0;
}
.topbar nav .gld-participate-menu{position:relative;display:inline-block}
.topbar nav .gld-participate-menu summary{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:9px 15px;border-radius:7px;background:#10243A;color:#fff;font-weight:700;cursor:pointer;list-style:none}
.topbar nav .gld-participate-menu summary::-webkit-details-marker{display:none}
.topbar nav .gld-participate-menu summary:after{content:"▾";margin-left:8px}
.topbar nav .gld-participate-submenu{position:absolute;z-index:1000;right:0;top:calc(100% + 6px);min-width:250px;padding:7px;background:#fff;border:1px solid #e4e9f1;border-radius:10px;box-shadow:0 12px 28px rgba(15,38,59,.16);display:grid;gap:3px}
.topbar nav .gld-participate-submenu a{display:block!important;padding:10px 12px;color:#24364b!important;background:#fff!important;border:0!important;border-radius:7px;text-decoration:none}
.topbar nav .gld-participate-submenu a:hover{background:#f5f7fa!important}

@media(max-width:700px){
  .topbar nav{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;max-width:100%}
  .topbar nav a{display:inline-flex!important;align-items:center;min-height:42px;padding:8px 7px;white-space:normal}
}
"""

app.write_text(source, encoding="utf-8")
css.write_text(style, encoding="utf-8")
print("GLD central navigation installed: one selected section is visible; all other sections remain in the Vue page and retain their state.")
