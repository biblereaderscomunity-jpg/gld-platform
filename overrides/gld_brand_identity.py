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

    # Vue templates need a runtime-bound URL so Vite does not try to resolve
    # the public URL as a source import. Blade templates use a normal src.
    src_attr = f':src="'{logo}'"' if path.suffix == ".vue" else f'src="{logo}"'
    img = (
        f'<a class="gld-brand-logo" href="/" aria-label="God\'s Life Demonstration" '
        f'style="display:inline-flex;align-items:center;justify-content:center;'
        f'flex:0 0 auto;width:min(190px,34vw);max-width:190px;margin:8px 16px;'
        f'text-decoration:none">'
        f'<img {src_attr} alt="God\'s Life Demonstration — Annonce, Transformation, Mission" '
        f'style="display:block;width:100%;max-height:104px;object-fit:contain"></a>'
    )

    # Insert only at an actual header/nav opening tag; no global layout rewrite.
    match = re.search(r"<header\\b[^>]*>", source, flags=re.I)
    if not match:
        match = re.search(r"<nav\\b[^>]*>", source, flags=re.I)
    if not match:
        print(f"GLD BRAND: no safe header/nav anchor in {label}; skipped.")
        return False

    source = source[:match.end()] + "\\n<!-- " + marker + " -->\\n" + img + "\\n" + source[match.end():]
    path.write_text(source, encoding="utf-8")
    print(f"GLD BRAND: inserted logo in {label}.")
    return True

inject(root / "resources/js/App.vue", "GLD_OFFICIAL_VECTOR_BRAND_PUBLIC_V1", "public homepage")
inject(root / "resources/views/dashboard.blade.php", "GLD_OFFICIAL_VECTOR_BRAND_ADMIN_V1", "admin dashboard")
