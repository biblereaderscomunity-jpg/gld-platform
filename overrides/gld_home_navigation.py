from pathlib import Path

# The old quick-access strip duplicated the primary site navigation and made
# the mobile landing page unnecessarily tall. The unified site menu is the
# single navigation entry point; do not inject a second bar.
root = Path("/src/app")
views_root = root / "resources/views"
for path in views_root.rglob("*.blade.php"):
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        continue
    if "gld-home-spaces" in source:
        raise SystemExit("Legacy GLD quick-access strip detected in source; refusing silent duplicate.")
print("GLD redundant homepage quick-access strip disabled.")
