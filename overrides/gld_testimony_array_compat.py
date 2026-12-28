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
    source, count = re.subn(r'(\\$[A-Za-z_][A-Za-z0-9_]*)->id\\b', r"data_get(\\1, 'id')", source)
    if count < 1:
        raise SystemExit('No id property access found in TestimonyController; refusing a no-op patch.')
    source=source.replace('<?php', '<?php\\n// '+marker, 1)
    controller.write_text(source,encoding='utf-8')
print('Public testimony array rows are normalized before approved media lookup.')
