from pathlib import Path
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD interface harmonization: dashboard view is missing.")

source = view.read_text(encoding="utf-8")
marker = 'id="gld-interface-harmonization"'
if marker in source:
    print("GLD interface harmonization already installed.")
    raise SystemExit(0)

if source.count('id="moduleView"') != 1:
    raise SystemExit("GLD interface harmonization: expected one moduleView container.")
if source.count("</head>") != 1:
    raise SystemExit("GLD interface harmonization: expected one closing head tag.")

style = r"""
<style id="gld-interface-harmonization">
:root {
  --gld-navy: #10243A;
  --gld-gold: #C5A15A;
  --gld-white: #FFFFFF;
  --gld-surface: #F2F4F7;
  --gld-border: #E4E7EC;
  --gld-muted: #667085;
  --gld-success: #027A48;
  --gld-danger: #B42318;
  --gld-radius: 14px;
}
#moduleView {
  color: var(--gld-navy);
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
}
#moduleView, #moduleView * { box-sizing: border-box; }
#moduleView > .card {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  padding: clamp(14px, 2.2vw, 26px);
  border: 1px solid var(--gld-border);
  border-radius: 18px;
  background: var(--gld-white);
  box-shadow: 0 8px 24px rgba(16, 36, 58, .06);
}
#moduleView .admin-form,
#moduleView .message-thread > .card,
#moduleView aside.admin-form {
  min-width: 0;
  max-width: 100%;
  padding: clamp(12px, 1.8vw, 20px);
  border: 1px solid var(--gld-border);
  border-radius: var(--gld-radius);
  background: var(--gld-white);
  box-shadow: 0 2px 8px rgba(16, 36, 58, .035);
}
#moduleView h2, #moduleView h3, #moduleView h4 {
  color: var(--gld-navy);
  line-height: 1.3;
  overflow-wrap: anywhere;
}
#moduleView h2 { font-size: clamp(1.15rem, 2vw, 1.45rem); }
#moduleView h3 { font-size: clamp(1.02rem, 1.6vw, 1.18rem); }
#moduleView .toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-width: 0;
}
#moduleView .toolbar > * { min-width: 0; }
#moduleView .grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 155px), 1fr));
  gap: 14px;
  min-width: 0;
}
#moduleView .grid > .card {
  min-width: 0;
  margin: 0;
  border: 1px solid var(--gld-border);
  border-radius: 12px;
  background: var(--gld-surface);
}
#moduleView .form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr));
  gap: 14px;
  align-items: start;
  min-width: 0;
}
#moduleView .field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}
#moduleView .field label {
  color: var(--gld-navy);
  font-size: .9rem;
  font-weight: 650;
}
#moduleView input:not([type="checkbox"]):not([type="radio"]),
#moduleView select,
#moduleView textarea {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  min-height: 42px;
  padding: 10px 12px;
  border: 1px solid #D0D5DD;
  border-radius: 9px;
  background: var(--gld-white);
  color: var(--gld-navy);
  font: inherit;
}
#moduleView textarea { min-height: 110px; resize: vertical; }
#moduleView input:focus-visible,
#moduleView select:focus-visible,
#moduleView textarea:focus-visible,
#moduleView button:focus-visible {
  outline: 3px solid rgba(197, 161, 90, .42);
  outline-offset: 2px;
}
#moduleView .form-actions,
#moduleView .row-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 9px;
}
#moduleView button {
  max-width: 100%;
  min-height: 40px;
  padding: 9px 14px;
  border: 1px solid var(--gld-navy);
  border-radius: 9px;
  background: var(--gld-navy);
  color: var(--gld-white);
  font: inherit;
  font-weight: 650;
  line-height: 1.25;
  white-space: normal;
  overflow-wrap: anywhere;
  cursor: pointer;
}
#moduleView button:hover:not(:disabled) {
  filter: brightness(1.08);
}
#moduleView button:disabled {
  opacity: .48;
  cursor: not-allowed;
}
#moduleView button.secondary-cancel,
#moduleView .secondary-cancel {
  border-color: var(--gld-border);
  background: var(--gld-surface);
  color: var(--gld-navy);
}
#moduleView .table-wrap {
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  border: 1px solid var(--gld-border);
  border-radius: 11px;
  background: var(--gld-white);
}
#moduleView table {
  width: 100%;
  min-width: 580px;
  border-collapse: collapse;
  color: var(--gld-navy);
}
#moduleView th {
  background: var(--gld-surface);
  color: var(--gld-navy);
  font-weight: 700;
  text-align: left;
}
#moduleView th, #moduleView td {
  padding: 11px 12px;
  border-bottom: 1px solid var(--gld-border);
  vertical-align: top;
  overflow-wrap: anywhere;
}
#moduleView tbody tr:last-child td { border-bottom: 0; }
#moduleView tbody tr:hover { background: #FAFBFC; }
#moduleView .status { color: var(--gld-muted); line-height: 1.55; }
#moduleView .success { color: var(--gld-success); }
#moduleView .error { color: var(--gld-danger); }
#moduleView .form-feedback { overflow-wrap: anywhere; }
#moduleView .form-feedback.success { color: var(--gld-success); }
#moduleView .form-feedback.error { color: var(--gld-danger); }
@media (max-width: 700px) {
  #moduleView > .card { padding: 13px; border-radius: 13px; }
  #moduleView .toolbar { align-items: stretch; }
  #moduleView .toolbar > button { width: 100% !important; }
  #moduleView .form-grid { grid-template-columns: minmax(0, 1fr); }
  #moduleView .form-actions > button,
  #moduleView .row-actions > button { flex: 1 1 100%; width: 100% !important; }
  #moduleView .table-wrap { border-radius: 9px; }
}
@media (prefers-reduced-motion: reduce) {
  #moduleView *, #moduleView *::before, #moduleView *::after {
    scroll-behavior: auto !important;
    animation-duration: .01ms !important;
    transition-duration: .01ms !important;
  }
}
</style>
"""

source = source.replace("</head>", style + "\n</head>", 1)
view.write_text(source, encoding="utf-8")
print("GLD shared institutional design layer installed.")
