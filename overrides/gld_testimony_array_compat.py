from pathlib import Path
import re
import sys

root=Path(sys.argv[1])
controller=root/'app/Http/Controllers/Api/V1/Public/TestimonyController.php'
if not controller.is_file():
    raise SystemExit('Public TestimonyController not found.')
source=controller.read_text(encoding='utf-8')
marker='GLD_TESTIMONY_ARRAY_COMPAT_V1'
if marker not in source:
    pattern=r'(function\s+withApprovedPhotos\s*\(\s*(?:array\s+)?\$testimony\s*\)\s*\{)'
    matches=list(re.finditer(pattern,source))
    if len(matches)!=1:
        raise SystemExit(f'Expected one withApprovedPhotos method, found {len(matches)}.')
    match=matches[0]
    guard="""
  // Public testimony rows may be arrays after paginator transformation.
  // Normalize them to the Eloquent model before reading id or relationships.
  if (is_array($testimony)) {
   $testimony = new \\App\\Models\\Testimony($testimony);
  }
  // """+marker+"""
"""
    source=source[:match.end()]+guard+source[match.end():]
    controller.write_text(source,encoding='utf-8')
print('Public testimony array rows are normalized before approved media lookup.')
