from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

old_load = """async function load(){try{const me=await api('/api/v1/auth/me');const md=await me.json().catch(()=>({}));if(!me.ok){localStorage.removeItem(tokenKey);$('dashboard').classList.add('hidden');$('login').classList.remove('hidden');return false}const r=await api('/api/v1/admin/dashboard');const d=await r.json().catch(()=>({}));if(!r.ok){$('dashboard').classList.add('hidden');$('login').classList.remove('hidden');$('loginError').textContent=d.message||'Votre compte est connecté mais ne possède pas la permission du tableau de bord international.';return false}showDashboard(md);render(d);return true}catch(e){localStorage.removeItem(tokenKey);$('dashboard').classList.add('hidden');$('login').classList.remove('hidden');$('loginError').textContent='Le serveur GLD est momentanément indisponible. Réessayez.';return false}}"""
new_load = """async function load(){
 if(!localStorage.getItem(tokenKey)) return false;
 $('loginError').textContent='Vérification de la session GLD…';
 try{
  const me=await api('/api/v1/auth/me');
  const md=await me.json().catch(()=>({}));
  if(!me.ok){
   localStorage.removeItem(tokenKey);
   $('dashboard').classList.add('hidden');
   $('login').classList.remove('hidden');
   $('loginError').textContent=md.message||('La session GLD est refusée par /api/v1/auth/me (HTTP '+me.status+'). Reconnectez-vous.');
   return false;
  }
  const r=await api('/api/v1/admin/dashboard');
  const d=await r.json().catch(()=>({}));
  if(!r.ok){
   $('dashboard').classList.add('hidden');
   $('login').classList.remove('hidden');
   $('loginError').textContent=d.message||('Le compte est reconnu, mais /api/v1/admin/dashboard répond HTTP '+r.status+'. Vérifiez les permissions GLD.');
   return false;
  }
  showDashboard(md);
  $('loginError').textContent='';
  render(d);
  return true;
 }catch(error){
  $('dashboard').classList.add('hidden');
  $('login').classList.remove('hidden');
  $('loginError').textContent='Impossible de joindre le serveur GLD. Vérifiez le déploiement et la connexion réseau, puis réessayez.';
  return false;
 }
}"""
new_listener = """$('loginForm').addEventListener('submit',async e=>{
 e.preventDefault();
 $('loginError').textContent='Connexion en cours…';
 try{
  const r=await api('/api/v1/auth/login',{method:'POST',body:JSON.stringify({email:$('email').value.trim(),password:$('password').value,device_name:'GLD Dashboard'})});
  const d=await r.json().catch(()=>({}));
  if(!r.ok){
   $('loginError').textContent=d.message||Object.values(d.errors||{}).flat().join(' ')||('Connexion impossible (HTTP '+r.status+').');
   return;
  }
  if(!d.token){
   $('loginError').textContent='Le serveur n’a pas retourné de jeton de connexion.';
   return;
  }
  localStorage.setItem(tokenKey,d.token);
  await load();
 }catch(error){
  $('loginError').textContent='La demande de connexion n’a pas atteint le serveur GLD. Vérifiez le déploiement et réessayez.';
 }
});
load();"""
if old_load not in source:
    raise SystemExit("Expected original dashboard load() block not found; no change made.")
source = source.replace(old_load, new_load, 1)

source, count = re.subn(
    r"\$\('loginForm'\)\.addEventListener\('submit',async e=>\{.*?\}\);\s*load\(\);",
    lambda _: new_listener,
    source,
    count=1,
    flags=re.S,
)
if count != 1:
    raise SystemExit("Expected original dashboard login submit handler not found; no change made.")

view.write_text(source, encoding="utf-8")
print("GLD dashboard login now reports the failing authentication/API stage instead of silently returning to the login form.")
