from pathlib import Path
import html
import re

root = Path("/src/app")
views = root / "resources/views"
excluded = {"dashboard.blade.php", "member-auth.blade.php"}

route_terms = (
    "/dashboard", "/admin", "/collaboration", "/international-reports",
    "/portail", "/coordination",
)
label_terms = (
    "tableau de bord", "espace sécurisé", "espace securise",
    "gld collaboration", "rapports internationaux",
    "coordination & collaboration", "coordination et collaboration",
)

def is_internal(tag: str) -> bool:
    decoded = html.unescape(tag).lower()
    href = re.search(r"""(?:href|action|data-href)\s*=\s*["']([^"']*)["']""", decoded, re.I)
    target = href.group(1) if href else ""
    label = re.sub(r"<[^>]*>", " ", decoded)
    label = re.sub(r"\s+", " ", label).strip()
    return any(term in target for term in route_terms) or any(term in label for term in label_terms)

checked = []
removed_count = 0
for page in sorted(views.rglob("*.blade.php")):
    if page.name in excluded:
        continue
    source = page.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"<a\b[^>]*>.*?</a\s*>",
        lambda match: "" if is_internal(match.group(0)) else match.group(0),
        source, flags=re.I | re.S
    )
    removed_count += count
    # Remove navigation buttons that point to internal admin/collaboration routes.
    updated, button_count = re.subn(
        r"<button\b(?=[^>]*(?:onclick|data-href)\s*=\s*["'][^"']*(?:/dashboard|/admin|/collaboration|/international-reports|/portail)[^"']*["'])[^>]*>.*?</button\s*>",
        "", updated, flags=re.I | re.S
    )
    removed_count += button_count
    # Block public forms whose action targets administrative endpoints.
    updated = re.sub(
        r'(<form\b[^>]*\baction\s*=\s*["\'])(?:[^"\']*/)?(?:dashboard|admin|collaboration|international-reports)(?:/[^"\']*)?(["\'])',
        r'\1#\2', updated, flags=re.I
    )
    if updated != source:
        page.write_text(updated, encoding="utf-8")
    checked.append(page)

# A hard build-time guard: no public Blade template may retain these links.
violations = []
for page in checked:
    source = page.read_text(encoding="utf-8")
    for match in re.finditer(r"<a\b[^>]*>.*?</a\s*>", source, flags=re.I | re.S):
        if is_internal(match.group(0)):
            violations.append(f"{page.relative_to(root)}: {match.group(0)[:180]}")
    for match in re.finditer(r"<form\b[^>]*>", source, flags=re.I):
        if is_internal(match.group(0)):
            violations.append(f"{page.relative_to(root)}: {match.group(0)[:180]}")

if violations:
    raise SystemExit("GLD PUBLIC LINK GUARD FAILED:\n" + "\n".join(violations[:30]))

print(f"GLD public link guard passed: {len(checked)} public Blade templates checked; {removed_count} internal link/control(s) removed.")
print("Dashboard and member-auth templates were preserved.")
