from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
controller = root / 'app/Http/Controllers/Api/V1/Public/TestimonyController.php'
if not controller.is_file():
    raise SystemExit('Public TestimonyController not found.')

source = controller.read_text(encoding='utf-8')
marker = 'GLD_TESTIMONY_ARRAY_COMPAT_V3'
if marker not in source:
    # V2 normalized array writes, but the live error shows a remaining object-style
    # read of ->photos on an array. Convert read expressions only; leave assignments intact.
    pattern = re.compile(r'(\$[A-Za-z_][A-Za-z0-9_]*)->photos\b(?!\s*=)')
    source, count = pattern.subn(lambda m: f"data_get({m.group(1)}, 'photos')", source)
    if count < 1:
        raise SystemExit('No remaining testimony photos read found; refusing an unverified patch.')
    source = source.replace('<?php', '<?php\n// ' + marker, 1)
    controller.write_text(source, encoding='utf-8')
    print(f'Normalized {count} testimony photos read(s) for array and object rows.')
else:
    print('Testimony array compatibility V3 already installed.')
