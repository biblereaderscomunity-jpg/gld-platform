from pathlib import Path
import re, subprocess

root = Path('/src/app')
view = root / 'resources/views/dashboard.blade.php'
source = view.read_text(encoding='utf-8')
marker = 'GLD_TESTIMONY_MEDIA_ATTACH_SEPARATE_FROM_PUBLICATION_V1'
if marker in source:
    print('Testimony media attachment separation already installed.')
    raise SystemExit(0)

phrase = 'Le témoignage et son consentement doivent être approuvés.'
positions = [m.start() for m in re.finditer(re.escape(phrase), source)]
if len(positions) == 0:
    print('Testimony media consent alert is already absent; no dashboard guard to remove.')
    raise SystemExit(0)
if len(positions) != 1:
    raise SystemExit(f'Expected at most one testimony consent alert in dashboard, found {len(positions)}; refusing broad change.')

pos = positions[0]
if_pos = source.rfind('if', max(0, pos - 1200), pos)
if if_pos < 0 or (if_pos > 0 and (source[if_pos-1].isalnum() or source[if_pos-1] in '_$')):
    raise SystemExit('Could not locate the testimony media consent guard.')
open_brace = source.find('{', if_pos, pos)
if open_brace < 0:
    raise SystemExit('Testimony media consent guard has no block.')
# Match the guard block while respecting quoted strings and nested braces.
depth = 0
quote = None
escape = False
end = None
for i in range(open_brace, len(source)):
    ch = source[i]
    if quote:
        if escape: escape = False
        elif ch == '\\\\': escape = True
        elif ch == quote: quote = None
        continue
    if ch in ("'", '"', '`'): quote = ch; continue
    if ch == '{': depth += 1
    elif ch == '}':
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end is None:
    raise SystemExit('Could not match the testimony consent guard block.')
block = source[if_pos:end]
if phrase not in block or not re.search(r'\breturn\s*;', block) or not re.search(r'consent|testimon', block, re.I):
    raise SystemExit('Located block is not a dedicated testimony consent early-return guard; refusing change.')

# Media association is a draft operation. Keep consent validation on testimony publication.
source = source[:if_pos] + '/* ' + marker + ': media association is independent from publication consent. */' + source[end:]
scripts = re.findall(r'<script\b[^>]*>(.*?)</script>', source, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f'Expected one dashboard script, found {len(scripts)}.')
check = Path('/tmp/gld-testimony-media-separation.js')
check.write_text(scripts[0], encoding='utf-8')
subprocess.run(['node', '--check', str(check)], check=True)
view.write_text(source, encoding='utf-8')
print('Removed only the testimony consent early-return from media association.')
print('Consent checks for publication remain unchanged; dashboard JavaScript syntax OK.')
