from pathlib import Path
import re, sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD harmonisation: dashboard source missing.")
source = view.read_text(encoding="utf-8")
marker = "GLD_SECTION_HARMONIZATION_V1"
if marker in source:
    print("GLD section harmonisation already installed.")
    raise SystemExit(0)

style = r"""
<style id="gld-section-harmonization">
/* GLD_SECTION_HARMONIZATION_V1 — shared presentation, no API or data changes */
#moduleView{width:100%;min-width:0;max-width:100%;box-sizing:border-box}
#moduleView *,#moduleView *::before,#moduleView *::after{box-sizing:border-box}
#moduleView>.card,#moduleView .card{min-width:0;max-width:100%;border:1px solid #e3e9f2;border-radius:14px;box-shadow:0 3px 14px rgba(16,43,85,.055)}
#moduleView .toolbar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;min-width:0}
#moduleView .toolbar>*,#moduleView .section-header>*{min-width:0}
#moduleView h2{color:#102b55;line-height:1.25;overflow-wrap:anywhere}
#moduleView h3{color:#173b69;line-height:1.3}
#moduleView .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:14px;min-width:0}
#moduleView .form-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:14px;align-items:start;min-width:0}
#moduleView .field{display:flex;flex-direction:column;gap:6px;min-width:0;width:100%}
#moduleView .field>label{font-weight:650;color:#344054;line-height:1.4}
#moduleView input:not([type=checkbox]):not([type=radio]):not([type=file]),#moduleView select,#moduleView textarea{width:100%;max-width:100%;min-width:0;min-height:42px;padding:10px 12px;border:1px solid #cfd7e3;border-radius:9px;background:#fff;color:#182b45;font:inherit}
#moduleView textarea{min-height:104px;resize:vertical}
#moduleView input[type=file]{width:100%;max-width:100%;min-width:0;padding:9px;border:1px dashed #aab8ca;border-radius:9px;background:#f8faff}
#moduleView button{max-width:100%;min-height:40px;border-radius:9px;font:inherit;font-weight:650;cursor:pointer}
#moduleView button:disabled{cursor:not-allowed}
#moduleView .form-actions{display:flex;flex-wrap:wrap;gap:9px;align-items:center}
#moduleView .section,#moduleView .admin-form{min-width:0;max-width:100%;border-radius:12px}
#moduleView .table-wrap{width:100%;max-width:100%;overflow-x:auto;border:1px solid #e3e9f2;border-radius:11px;background:#fff}
#moduleView table{width:100%;border-collapse:collapse}
#moduleView th{background:#102b55;color:#fff;text-align:left;font-weight:700}
#moduleView th,#moduleView td{padding:11px 12px;vertical-align:top;border-bottom:1px solid #e8edf4}
#moduleView tbody tr:nth-child(even){background:#f8faff}
#moduleView td{overflow-wrap:anywhere}
#moduleView .status,#moduleView [role=status]{line-height:1.5;overflow-wrap:anywhere}
#moduleView .empty-state{padding:22px;border:1px dashed #cfd7e3;border-radius:12px;text-align:center;color:#667085;background:#fafbfc}
#moduleView button:focus-visible,#moduleView a:focus-visible,#moduleView input:focus-visible,#moduleView select:focus-visible,#moduleView textarea:focus-visible{outline:3px solid rgba(233,185,73,.75);outline-offset:2px}
@media(max-width:640px){
 #moduleView>.card,#moduleView .card{padding:14px}
 #moduleView .toolbar{align-items:stretch}
 #moduleView .toolbar>button{width:100%!important}
 #moduleView th,#moduleView td{padding:9px}
}
</style>
"""
head = re.search(r"</head\s*>", source, flags=re.I)
if head:
    source = source[:head.start()] + style + source[head.start():]
else:
    source = style + source
view.write_text(source, encoding="utf-8")
print("GLD shared responsive layout and form/table styles installed.")
