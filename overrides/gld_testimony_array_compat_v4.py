from pathlib import Path
import re,sys
root=Path(sys.argv[1])
p=root/'app/Http/Controllers/Api/V1/Public/TestimonyController.php'
if not p.is_file(): raise SystemExit('Public TestimonyController not found.')
s=p.read_text(encoding='utf-8')
marker='GLD_TESTIMONY_ARRAY_COMPAT_V4'
if marker not in s:
    pattern=re.compile(r'(\$[A-Za-z_][A-Za-z0-9_]*)->([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;]+);')
    def normalize(m):
        var,prop,expr=m.group(1),m.group(2),m.group(3)
        return f"if (is_array({var})) {{ {var}['{prop}'] = {expr}; }} else {{ {var}->{prop} = {expr}; }}"
    s,count=pattern.subn(normalize,s)
    if count<1: raise SystemExit('No object-style property assignments found in testimony controller; refusing a no-op patch.')
    s=s.replace('<?php','<?php\n// '+marker,1)
    p.write_text(s,encoding='utf-8')
    print(f'Normalized {count} testimony property assignment(s) for array/object rows.')
else: print('Testimony array compatibility V4 already installed.')
