from pathlib import Path
p=Path("/tmp/gld_applications_module_upgrade.py")
s=p.read_text(encoding="utf-8")
old="""if old not in s:
    raise SystemExit('GLD applications: API route group anchor missing or already upgraded.')
s = s.replace(old, new, 1)"""
new="""if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit('GLD applications: API route group anchor missing or partially upgraded.')"""
if old not in s:
    raise SystemExit("Applications API route compatibility anchor missing.")
p.write_text(s.replace(old,new,1),encoding="utf-8")
print("GLD applications route overlay made idempotent.")
