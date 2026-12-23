from pathlib import Path
import gzip
import re

source = gzip.decompress(Path("/tmp/gld_content_media_workflow.py.gz").read_bytes()).decode("utf-8")
lines = source.splitlines()
hits = [i for i, line in enumerate(lines) if re.search(r"anchor|table|media", line, re.I)]
shown = set()
print("GLD_MEDIA_DIAGNOSTIC_SOURCE_START")
for i in hits:
    for j in range(max(0, i - 2), min(len(lines), i + 3)):
        if j not in shown:
            print(f"SOURCE:{j+1}:{lines[j][:500]}")
            shown.add(j)
print("GLD_MEDIA_DIAGNOSTIC_SOURCE_END")
view = Path("/src/app/resources/views/dashboard.blade.php").read_text(encoding="utf-8")
view_lines = view.splitlines()
hits = [i for i, line in enumerate(view_lines) if re.search(r"media|biblioth|asset|upload|<table|</table", line, re.I)]
shown = set()
print("GLD_MEDIA_DIAGNOSTIC_VIEW_START")
for i in hits:
    for j in range(max(0, i - 1), min(len(view_lines), i + 2)):
        if j not in shown:
            print(f"VIEW:{j+1}:{view_lines[j][:500]}")
            shown.add(j)
print("GLD_MEDIA_DIAGNOSTIC_VIEW_END")

marker = "function renderRecords(target,records,path){"
pos = view.find(marker)
print("GLD_RENDER_RECORDS_START", pos)
if pos >= 0:
    print(view[pos:pos+5000])
print("GLD_RENDER_RECORDS_END")
