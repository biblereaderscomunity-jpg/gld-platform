from pathlib import Path
import re

root = Path("/src/app")
views = root / "resources/views"
changed = []

# Remove the misleading portal/application entry from public microsite navigation.
# The central homepage's primary Applications section is intentionally untouched.
removed = re.compile(
    r'<a\\b(?=[^>]*data-gld-nav=["\\']portal["\\'])[^>]*>\\s*Applications\\s*</a>',
    re.I,
)
portal_link = re.compile(
    r'<a\\b[^>]*>\\s*Portail\\s+GLD\\s*</a>',
    re.I,
)
for page in sorted(views.glob("gld-*.blade.php")):
    source = page.read_text(encoding="utf-8")
    updated = removed.sub("", source)
    # Remove legacy portal links from public page menus and footers, not explanatory prose.
    updated = portal_link.sub("", updated)
    if updated != source:
        page.write_text(updated, encoding="utf-8")
        changed.append(str(page.relative_to(root)))

# The navigation overlay must still exist, but it must no longer expose an
# Applications link from any secondary public page.
unified = views / "gld-info.blade.php"
for page in sorted(views.glob("gld-*.blade.php")):
    source = page.read_text(encoding="utf-8")
    if 'data-gld-nav="portal"' in source or re.search(r'<a\\b[^>]*>\\s*Portail\\s+GLD\\s*</a>', source, re.I):
        raise SystemExit("GLD public navigation cleanup failed: legacy portal/application link remains in " + str(page))

print("GLD public navigation cleaned; central homepage Applications section preserved.")
print("Updated views: " + (", ".join(changed) if changed else "none"))
