from pathlib import Path
import re
import sys

root = Path(sys.argv[1])

# 1) Extend the existing Sanctum authentication controller. Public members receive
#    ordinary user accounts only; no role or administrative assignment is created.
controller = root / "app/Http/Controllers/Api/V1/AuthController.php"
source = controller.read_text(encoding="utf-8")
if "public function register(" not in source:
    match = re.search(r"(?m)^(?:final\s+)?class\s+AuthController(?:\s+extends\s+[^\{\n]+)?\s*\{\s*", source)
    if not match:
        raise SystemExit("AuthController class declaration not found; refusing to patch.")
    method = r"""
    public function register(Request $request): JsonResponse
    {
        $data = $request->validate([
            'name' => ['required', 'string', 'min:2', 'max:160'],
            'email' => ['required', 'email', 'max:255'],
            'password' => ['required', 'string', 'min:12', 'confirmed'],
            'phone' => ['nullable', 'string', 'max:40'],
            'country_of_service' => ['nullable', 'string', 'max:120'],
            'preferred_language' => ['nullable', 'in:fr,en,pt,es,sw,ny'],
            'privacy_consent' => ['required', 'accepted'],
        ]);

        $email = strtolower(trim($data['email']));
        if (\App\Models\User::query()->whereRaw('LOWER(email) = ?', [$email])->exists()) {
            throw \Illuminate\Validation\ValidationException::withMessages([
                'email' => ['Cette adresse e-mail possède déjà un compte GLD. Connectez-vous plutôt.'],
            ]);
        }

        $user = \Illuminate\Support\Facades\DB::transaction(function () use ($data, $email) {
            $user = \App\Models\User::query()->create([
                'name' => trim($data['name']),
                'email' => $email,
                'password' => \Illuminate\Support\Facades\Hash::make($data['password']),
                'is_active' => true,
            ]);

            $user->profile()->create([
                'display_name' => trim($data['name']),
                'phone' => $data['phone'] ?? null,
                'country_of_service' => $data['country_of_service'] ?? null,
                'preferred_language' => $data['preferred_language'] ?? 'fr',
            ]);

            return $user;
        });

        $token = $user->createToken('GLD Member Web')->plainTextToken;

        return response()->json([
            'token' => $token,
            'token_type' => 'Bearer',
            'user' => [
                'id' => $user->id,
                'name' => $user->name,
                'email' => $user->email,
            ],
        ], 201);
    }
"""
    source = source[:match.end()] + method + source[match.end():]
    controller.write_text(source, encoding="utf-8")

# 2) Add only the public registration endpoint. Existing login/logout endpoints stay intact.
api = root / "routes/api.php"
source = api.read_text(encoding="utf-8")
api_route = "    Route::post('/auth/register', [AuthController::class, 'register'])->middleware('throttle:login');"
if api_route not in source:
    anchor = "    Route::post('/auth/login', [AuthController::class, 'login'])->middleware('throttle:login');"
    if source.count(anchor) != 1:
        raise SystemExit("Auth login route anchor not found; refusing to patch.")
    source = source.replace(anchor, api_route + "\n" + anchor, 1)
    api.write_text(source, encoding="utf-8")

# 3) Serve a standalone member portal. It uses a separate browser token key from the
#    administrator dashboard and never links to or loads dashboard management screens.
web = root / "routes/web.php"
source = web.read_text(encoding="utf-8")
web_route = "Route::view('/connexion', 'member-auth')->name('member.auth');"
if web_route not in source:
    anchor = "Route::view('/', 'welcome');"
    if source.count(anchor) != 1:
        raise SystemExit("Public homepage route anchor not found; refusing to patch.")
    source = source.replace(anchor, anchor + "\n" + web_route, 1)
    web.write_text(source, encoding="utf-8")

view = root / "resources/views/member-auth.blade.php"
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,follow">
  <title>Espace membre | GOD'S LIFE DEMONSTRATION</title>
  <style>
    :root{font-family:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#17243b;background:#f4f7fb}
    *{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px}
    .shell{width:min(100%,520px)}.brand{display:flex;align-items:center;gap:12px;margin:0 0 22px;color:#17345d;text-decoration:none;font-weight:800;letter-spacing:.04em}
    .mark{display:grid;place-items:center;width:48px;height:48px;border-radius:14px;background:#173f72;color:#fff;font-size:18px}
    .brand small{display:block;font-size:11px;letter-spacing:.12em;color:#bd913d;margin-top:3px}
    .card{background:#fff;border:1px solid #e2e8f0;border-radius:20px;padding:clamp(22px,5vw,34px);box-shadow:0 18px 55px #17345d12}
    h1{font-size:26px;margin:0 0 8px;color:#17345d}.intro{color:#64748b;line-height:1.6;margin:0 0 24px}
    .tabs{display:flex;gap:8px;margin:0 0 20px}.tabs button{flex:1;background:#eef3f9;color:#36506f;border:0;border-radius:10px;padding:11px;font-weight:700;cursor:pointer}
    .tabs button.active{background:#173f72;color:#fff}
    form{display:grid;gap:14px}label{display:grid;gap:7px;font-size:13px;font-weight:700;color:#34445d}
    input,select{width:100%;border:1px solid #d7dfeb;border-radius:10px;padding:12px 13px;font:inherit;color:#17243b;background:#fff;min-height:46px}
    input:focus,select:focus{outline:3px solid #dce9f8;border-color:#3e6fa5}
    .consent{display:flex;align-items:flex-start;gap:10px;font-weight:500;line-height:1.5}.consent input{width:18px;min-height:18px;margin-top:2px}
    .submit{border:0;border-radius:11px;background:#173f72;color:#fff;font-weight:800;padding:14px;cursor:pointer;margin-top:4px}
    .submit:disabled{opacity:.6;cursor:wait}.message{display:none;border-radius:10px;padding:12px 14px;margin:0 0 16px;line-height:1.5;font-size:14px}
    .error{display:block;background:#fff1f0;color:#a12c26}.success{display:block;background:#edf8f1;color:#17633a}
    .small{font-size:12px;color:#748198;line-height:1.5;margin:16px 0 0}.back{display:inline-block;margin-top:18px;color:#315c8d;text-decoration:none;font-weight:700;font-size:14px}
    .hidden{display:none!important}.member{display:grid;gap:14px}.member .welcome{padding:16px;border-radius:12px;background:#eef5fc}
    .member p{margin:0;color:#52627a;line-height:1.6}.member strong{color:#17345d}
    @media(max-width:480px){body{padding:16px}.card{border-radius:16px}}
  </style>
</head>
<body>
  <main class="shell">
    <a class="brand" href="/"><span class="mark">GLD</span><span>GOD'S LIFE DEMONSTRATION<small>ANNONCE • TRANSFORMATION • MISSION</small></span></a>
    <section class="card">
      <div id="authPanel">
        <h1>Espace membre GLD</h1>
        <p class="intro">Connectez-vous ou créez votre compte pour accéder à votre espace membre.</p>
        <div class="tabs" role="tablist">
          <button id="loginTab" class="active" type="button" aria-selected="true">Connexion</button>
          <button id="registerTab" type="button" aria-selected="false">Créer un compte</button>
        </div>
        <p id="feedback" class="message" role="alert"></p>
        <form id="loginForm">
          <label>Adresse e-mail<input name="email" type="email" autocomplete="email" required maxlength="255"></label>
          <label>Mot de passe<input name="password" type="password" autocomplete="current-password" required></label>
          <button class="submit" type="submit">Se connecter</button>
        </form>
        <form id="registerForm" class="hidden">
          <label>Nom complet<input name="name" autocomplete="name" required minlength="2" maxlength="160"></label>
          <label>Adresse e-mail<input name="email" type="email" autocomplete="email" required maxlength="255"></label>
          <label>Téléphone / WhatsApp (facultatif)<input name="phone" type="tel" autocomplete="tel" maxlength="40"></label>
          <label>Pays (facultatif)<input name="country_of_service" autocomplete="country-name" maxlength="120"></label>
          <label>Langue préférée<select name="preferred_language"><option value="fr">Français</option><option value="en">English</option><option value="pt">Português</option><option value="es">Español</option><option value="sw">Kiswahili</option><option value="ny">Chichewa</option></select></label>
          <label>Mot de passe (12 caractères minimum)<input name="password" type="password" autocomplete="new-password" required minlength="12"></label>
          <label>Confirmer le mot de passe<input name="password_confirmation" type="password" autocomplete="new-password" required minlength="12"></label>
          <label class="consent"><input name="privacy_consent" type="checkbox" value="1" required><span>J’accepte que mes informations soient utilisées pour gérer mon compte et communiquer avec moi.</span></label>
          <button class="submit" type="submit">Créer mon compte</button>
        </form>
        <p class="small">Un compte membre ne donne aucun accès au tableau de bord d’administration. Les accès de gestion restent réservés aux comptes GLD autorisés.</p>
      </div>
      <div id="memberPanel" class="member hidden">
        <div class="welcome"><h1>Bienvenue sur GLD</h1><p id="memberName"></p></div>
        <p>Votre compte membre est connecté. Vous pouvez revenir au site public.</p>
        <a class="submit" href="/" style="text-align:center;text-decoration:none">Retour au site public</a>
        <button id="logoutButton" class="submit" type="button">Se déconnecter</button>
      </div>
    </section>
    <a class="back" href="/">← Retour à l’accueil GLD</a>
  </main>
<script>
(() => {
  const tokenKey = 'gld_member_token';
  const $ = (id) => document.getElementById(id);
  const feedback = $('feedback');
  const loginForm = $('loginForm');
  const registerForm = $('registerForm');
  let token = localStorage.getItem(tokenKey) || '';

  function showError(message) {
    feedback.textContent = message;
    feedback.className = 'message error';
  }
  function showSuccess(message) {
    feedback.textContent = message;
    feedback.className = 'message success';
  }
  function formObject(form) {
    return Object.fromEntries(new FormData(form).entries());
  }
  async function request(url, options = {}) {
    const headers = { Accept: 'application/json', ...(options.headers || {}) };
    if (options.body) headers['Content-Type'] = 'application/json';
    if (token) headers.Authorization = 'Bearer ' + token;
    const response = await fetch(url, { ...options, headers });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const detail = Object.values(data.errors || {}).flat().join(' ');
      throw new Error(detail || data.message || 'La demande n’a pas abouti. Réessayez.');
    }
    return data;
  }
  function showMember(user) {
    $('authPanel').classList.add('hidden');
    $('memberPanel').classList.remove('hidden');
    $('memberName').textContent = (user.name || 'Membre GLD') + ' · ' + (user.email || '');
  }
  async function restoreSession() {
    if (!token) return;
    try {
      const data = await request('/api/v1/auth/me');
      showMember(data.user || {});
    } catch (error) {
      token = '';
      localStorage.removeItem(tokenKey);
    }
  }
  function setTab(register) {
    $('loginTab').classList.toggle('active', !register);
    $('registerTab').classList.toggle('active', register);
    $('loginTab').setAttribute('aria-selected', String(!register));
    $('registerTab').setAttribute('aria-selected', String(register));
    loginForm.classList.toggle('hidden', register);
    registerForm.classList.toggle('hidden', !register);
    feedback.className = 'message';
    feedback.textContent = '';
  }
  $('loginTab').addEventListener('click', () => setTab(false));
  $('registerTab').addEventListener('click', () => setTab(true));

  loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = loginForm.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
      const data = await request('/api/v1/auth/login', {
        method: 'POST',
        body: JSON.stringify({ ...formObject(loginForm), device_name: 'GLD Member Web' })
      });
      token = data.token || '';
      if (!token) throw new Error('Le serveur n’a pas retourné de jeton de connexion.');
      localStorage.setItem(tokenKey, token);
      showMember(data.user || {});
    } catch (error) { showError(error.message); }
    finally { button.disabled = false; }
  });

  registerForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = registerForm.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
      const data = await request('/api/v1/auth/register', {
        method: 'POST',
        body: JSON.stringify({ ...formObject(registerForm), device_name: 'GLD Member Web' })
      });
      token = data.token || '';
      if (!token) throw new Error('Compte créé, mais la connexion automatique n’a pas abouti. Connectez-vous.');
      localStorage.setItem(tokenKey, token);
      showMember(data.user || {});
    } catch (error) { showError(error.message); }
    finally { button.disabled = false; }
  });

  $('logoutButton').addEventListener('click', async () => {
    try { if (token) await request('/api/v1/auth/logout', { method: 'POST' }); }
    catch (error) { /* The local session is cleared even if the network is unavailable. */ }
    token = '';
    localStorage.removeItem(tokenKey);
    $('memberPanel').classList.add('hidden');
    $('authPanel').classList.remove('hidden');
    loginForm.reset();
    setTab(false);
    showSuccess('Vous êtes déconnecté.');
  });

  restoreSession();
})();
</script>
</body>
</html>
""", encoding="utf-8")

# 4) Add a clear public-site entry point without exposing admin routes or links.
app = root / "resources/js/App.vue"
source = app.read_text(encoding="utf-8")
link = '<a href="/connexion" class="nav-cta">Espace membre</a>'
if link not in source:
    nav = re.search(r'(<nav\\b[^>]*>.*?)(</nav>)', source, flags=re.S | re.I)
    if nav:
        source = source[:nav.end(1)] + link + source[nav.start(2):]
    else:
        header = re.search(r'</header>', source, flags=re.I)
        if not header:
            raise SystemExit("Public homepage navigation container not found; refusing to patch.")
        source = source[:header.start()] + link + source[header.start():]
    app.write_text(source, encoding="utf-8")

# 5) Make the migration idempotent: production already has is_active, but clean test
#    databases created from the original archive need the same defaulted column.
migration = root / "database/migrations/2026_01_01_000095_add_is_active_to_users_table.php"
migration.parent.mkdir(parents=True, exist_ok=True)
migration.write_text(r"""<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up(): void
    {
        if (! Schema::hasColumn('users', 'is_active')) {
            Schema::table('users', function (Blueprint $table) {
                $table->boolean('is_active')->default(true);
            });
        }
    }

    public function down(): void
    {
        // Keep the account-status column; it is required by the GLD auth model.
    }
};
""", encoding="utf-8")

# Fail the image build if any expected surface is missing.
checks = [
    "public function register(" in controller.read_text(encoding="utf-8"),
    api_route in api.read_text(encoding="utf-8"),
    web_route in web.read_text(encoding="utf-8"),
    link in app.read_text(encoding="utf-8"),
    view.exists() and "gld_member_token" in view.read_text(encoding="utf-8"),
]
if not all(checks):
    raise SystemExit("GLD public member authentication overlay verification failed.")

print("GLD public member registration, sign-in, sign-out and isolated member portal installed.")
