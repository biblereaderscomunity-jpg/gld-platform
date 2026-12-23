from pathlib import Path
import re

root = Path("/src/app")
logo = "/images/gld-logo.svg"

def inject(path, marker, label):
    if not path.is_file():
        print(f"GLD BRAND: {label} view not found; skipped.")
        return False
    source = path.read_text(encoding="utf-8")
    if marker in source:
        print(f"GLD BRAND: {label} already branded.")
        return True
    img = f"""<a class="gld-brand-logo" href="/" aria-label="God's Life Demonstration"><img :src="'{logo}'" alt="God's Life Demonstration — Annonce, Transformation, Mission"></a>"""
    style = """
<style>
.gld-brand-logo{display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto;max-width:min(190px,34vw);margin:8px 16px;text-decoration:none}
.gld-brand-logo img{display:block;width:100%;max-height:104px;object-fit:contain}
@media(max-width:640px){.gld-brand-logo{max-width:138px;margin:6px 10px}.gld-brand-logo img{max-height:76px}}
</style>
"""
    # Place the identity at the beginning of the primary header; fall back to the first nav.
    match = re.search(r"<header\b[^>]*>", source, flags=re.I)
    if not match:
        match = re.search(r"<nav\b[^>]*>", source, flags=re.I)
    if not match:
        print(f"GLD BRAND: no safe header/nav anchor in {label}; skipped.")
        return False
    source = source[:match.end()] + "\n<!-- " + marker + " -->\n" + style + img + "\n" + source[match.end():]
    path.write_text(source, encoding="utf-8")
    print(f"GLD BRAND: inserted logo in {label}.")
    return True

inject(root / "resources/js/App.vue", "GLD_OFFICIAL_VECTOR_BRAND_PUBLIC_V1", "public homepage")
inject(root / "resources/views/dashboard.blade.php", "GLD_OFFICIAL_VECTOR_BRAND_ADMIN_V1", "admin dashboard")
