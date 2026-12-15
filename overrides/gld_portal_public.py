from pathlib import Path
root=Path('/src/app')
web=root/'routes/web.php'
s=web.read_text(encoding='utf-8')
if "name('gld.portal')" not in s:
    web.write_text(s.rstrip()+"\n\nRoute::view('/portail', 'gld-portal')->name('gld.portal');\n",encoding='utf-8')
