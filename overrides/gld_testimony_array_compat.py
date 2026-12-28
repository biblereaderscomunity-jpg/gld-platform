from pathlib import Path
import re
import sys

root=Path(sys.argv[1])
controller=root/'app/Http/Controllers/Api/V1/Public/TestimonyController.php'
if not controller.is_file():
    raise SystemExit('Public TestimonyController not found.')
source=controller.read_text(encoding='utf-8')
marker='GLD_TESTIMONY_ARRAY_COMPAT_V2'
if marker not in source:
    source, id_count = re.subn(r'(\\$[A-Za-z_][A-Za-z0-9_]*)->id\\b', lambda m: f"data_get({m.group(1)}, 'id')", source)
    def normalize_photos(match):
        variable, expression = match.group(1), match.group(2)
        return f"if (is_array({variable})) {{ {variable}['photos'] = {expression}; }} else {{ {variable}->photos = {expression}; }}"
    source, photos_count = re.subn(r'(\\$[A-Za-z_][A-Za-z0-9_]*)->photos\\s*=\\s*([^;]+);', normalize_photos, source)
    if id_count + photos_count < 1:
        raise SystemExit('No testimony array/object access pattern found; refusing a no-op patch.')
    source=source.replace('<?php', '<?php\\n// '+marker, 1)
    controller.write_text(source,encoding='utf-8')
print('Public testimony array rows are normalized before approved media lookup.')
