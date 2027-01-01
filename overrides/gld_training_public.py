from pathlib import Path

root = Path('/src/app')
web = root / 'routes/web.php'
api = root / 'routes/api.php'
if not web.exists() or not api.exists():
    raise SystemExit('GLD Formation: Laravel routes not found.')

web_source = web.read_text(encoding='utf-8')
route = "\n\n// GLD Formation — public training catalogue\nRoute::view('/formation', 'gld-training')->name('gld.training');\n"
if "name('gld.training')" not in web_source:
    web.write_text(web_source.rstrip() + route, encoding='utf-8')

api_source = api.read_text(encoding='utf-8')
controller_import = 'use App\\Http\\Controllers\\Api\\V1\\Public\\TrainingEnrollmentController;'
if controller_import not in api_source:
    anchor = 'use App\\Http\\Controllers\\Api\\V1\\Public\\CourseController as PublicCourseController;'
    if api_source.count(anchor) != 1:
        raise SystemExit('GLD Formation: public course controller import anchor missing.')
    api_source = api_source.replace(anchor, anchor + '\n' + controller_import, 1)
route_line = "Route::post('/public/courses/{course}/enrollments', [TrainingEnrollmentController::class, 'store'])->middleware('throttle:contact-form');"
if route_line not in api_source:
    anchor = "Route::get('/public/courses/{course}', [PublicCourseController::class, 'show']);"
    if api_source.count(anchor) != 1:
        raise SystemExit('GLD Formation: public course detail route anchor missing.')
    api_source = api_source.replace(anchor, anchor + '\n    ' + route_line, 1)
api.write_text(api_source, encoding='utf-8')

controller = root / 'app/Http/Controllers/Api/V1/Public/TrainingEnrollmentController.php'
controller.parent.mkdir(parents=True, exist_ok=True)
controller.write_text(r'''<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\Course;
use App\Models\CourseEnrollment;
use App\Models\Learner;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Str;

class TrainingEnrollmentController extends Controller
{
    public function store(Request $request, string $course): JsonResponse
    {
        $data = $request->validate([
            'full_name' => ['required', 'string', 'max:180'],
            'email' => ['required', 'email', 'max:180'],
            'phone' => ['nullable', 'string', 'max:60'],
            'preferred_language' => ['nullable', 'string', 'max:10'],
            'consent' => ['accepted'],
        ]);

        $record = Course::query()
            ->whereIn('status', ['published', 'active'])
            ->where(fn ($query) => $query->whereKey($course)->orWhere('code', $course))
            ->firstOrFail();

        DB::transaction(function () use ($data, $record) {
            $learner = Learner::create([
                'learner_code' => 'GLD-LRN-' . now()->format('Y') . '-' . Str::upper(Str::random(7)),
                'full_name' => $data['full_name'],
                'email' => $data['email'],
                'phone' => $data['phone'] ?? null,
                'preferred_language' => $data['preferred_language'] ?? 'fr',
                'is_active' => true,
            ]);

            CourseEnrollment::create([
                'course_id' => $record->id,
                'learner_id' => $learner->id,
                'status' => 'enrolled',
                'enrolled_at' => now()->toDateString(),
            ]);
        });

        return response()->json([
            'message' => 'Votre inscription à la formation a été enregistrée. L’équipe GLD pourra vous contacter pour les prochaines étapes.',
            'reference' => 'GLD-FRM-' . now()->format('Y') . '-' . Str::upper(Str::random(8)),
        ], 201);
    }
}
''', encoding='utf-8')

view = root / 'resources/views/gld-training.blade.php'
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="GLD Formation — découvrez les formations bibliques, pratiques et opérationnelles de God's Life Demonstration.">
<meta name="theme-color" content="#102b55"><title>GLD Formation — Apprendre et servir</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#182230;--muted:#667085;--paper:#f5f7fb;--line:#e4e9f1}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 Inter,system-ui,-apple-system,"Segoe UI",sans-serif}a{color:inherit}.wrap{width:min(1100px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:white;border-bottom:4px solid var(--gold)}.top{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:17px 0}.brand{font-weight:850;letter-spacing:.07em;text-decoration:none;font-size:1.25rem}.brand small{display:block;font-size:.7rem;letter-spacing:.15em;color:#d7e4f5;font-weight:500}nav{display:flex;gap:18px;flex-wrap:wrap}nav a{text-decoration:none;color:#edf3fb;font-size:.92rem}
.hero{background:linear-gradient(120deg,#102b55,#1e5aa8);color:white;padding:65px 0}.kicker{font-size:.78rem;letter-spacing:.18em;color:#f5d889;font-weight:800}.hero h1{font-size:clamp(2.3rem,6vw,4rem);line-height:1.08;max-width:760px;margin:14px 0}.hero p{max-width:700px;color:#e4edfa;font-size:1.08rem}
main{padding:40px 0 65px}.intro{max-width:760px;margin-bottom:25px}.intro h2{color:var(--navy);margin:0 0 6px}.muted{color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.course{background:white;border:1px solid var(--line);border-radius:14px;padding:21px;box-shadow:0 4px 16px #102b5508;display:flex;flex-direction:column;min-width:0}.course h3{margin:7px 0;color:var(--navy);font-size:1.15rem}.course p{color:var(--muted);margin:0 0 12px}.tag{font-size:.76rem;font-weight:750;color:#24518a;background:#eaf1fb;padding:4px 9px;border-radius:30px;display:inline-block;align-self:flex-start}.meta{font-size:.86rem;color:var(--muted);margin:5px 0 14px}.btn{border:0;border-radius:8px;padding:11px 16px;background:var(--gold);color:#172b48;font-weight:800;cursor:pointer;text-decoration:none;display:inline-flex;justify-content:center}.course .btn{margin-top:auto}.notice{background:#fff;border:1px dashed #b8c7dc;border-radius:12px;padding:18px;color:var(--muted);grid-column:1/-1}
.panel{display:none;background:#fff;border:1px solid var(--line);border-radius:14px;padding:24px;margin-top:28px;box-shadow:0 4px 16px #102b5508}.panel.open{display:block}.panel h2{color:var(--navy);margin-top:0}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.field{display:flex;flex-direction:column;gap:6px;min-width:0}.field.full{grid-column:1/-1}.field label{font-weight:700;font-size:.9rem}.field input,.field select{width:100%;padding:11px;border:1px solid #cbd5e1;border-radius:8px;font:inherit}.consent{display:flex;align-items:flex-start;gap:9px;font-size:.9rem}.consent input{margin-top:5px}.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}.secondary{background:#edf1f6;color:#344054}.feedback{margin-top:14px;padding:12px;border-radius:8px;display:none}.feedback.show{display:block}.feedback.ok{background:#e9f7ef;color:#17663b}.feedback.err{background:#fff0ee;color:#a12d20}footer{background:#0b1f3d;color:#d8e3f2;padding:25px 0;font-size:.9rem}footer a{color:white}
@media(max-width:760px){.top{align-items:flex-start;flex-direction:column}.grid{grid-template-columns:1fr}.hero{padding:48px 0}.form-grid{grid-template-columns:1fr}.field.full{grid-column:auto}.panel{padding:17px}}
</style></head>
<body>
<header><div class="wrap top"><a class="brand" href="/formation">GLD FORMATION<small>GOD'S LIFE DEMONSTRATION</small></a><nav><a href="/">Accueil GLD</a><a href="#catalogue">Formations</a><a href="#apropos">À propos</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="kicker">ANNONCE • TRANSFORMATION • MISSION</div><h1>Apprendre, grandir et servir.</h1><p>Découvrez les formations bibliques, pratiques et opérationnelles de God's Life Demonstration. Choisissez un parcours et transmettez votre demande d’inscription à l’équipe GLD.</p></div></section>
<main class="wrap"><section id="catalogue"><div class="intro"><h2>Catalogue des formations</h2><p class="muted">Seules les formations publiées et actives sont présentées ici. Les informations personnelles des apprenants restent privées.</p></div><div id="courses" class="grid"><div class="notice">Chargement des formations…</div></div></section>
<section id="enrollment" class="panel" aria-live="polite"><h2>Demande d’inscription</h2><p id="selectedCourse" class="muted"></p><form id="enrollmentForm"><div class="form-grid"><div class="field"><label for="full_name">Nom complet</label><input id="full_name" name="full_name" maxlength="180" autocomplete="name" required></div><div class="field"><label for="email">Adresse e-mail</label><input id="email" name="email" type="email" maxlength="180" autocomplete="email" required></div><div class="field"><label for="phone">Téléphone (facultatif)</label><input id="phone" name="phone" maxlength="60" autocomplete="tel"></div><div class="field"><label for="preferred_language">Langue préférée</label><select id="preferred_language" name="preferred_language"><option value="fr">Français</option><option value="en">English</option><option value="pt">Português</option><option value="sw">Kiswahili</option></select></div><div class="field full"><label class="consent"><input type="checkbox" name="consent" value="1" required><span>J’accepte que GLD utilise ces informations uniquement pour traiter ma demande d’inscription et me contacter à ce sujet.</span></label></div></div><div class="actions"><button class="btn" type="submit">Envoyer ma demande</button><button class="btn secondary" id="cancelEnrollment" type="button">Annuler</button></div><div id="feedback" class="feedback" role="status"></div></form></section>
<section id="apropos" style="margin-top:40px"><h2 style="color:var(--navy)">Se former pour la mission</h2><p class="muted">GLD Formation accompagne le développement des connaissances, des compétences et du service. LIGHT ALWAYS OVERCOMES.</p></section></main>
<footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · GLD Formation · <a href="/">Site GLD</a></div></footer>
<script>
(function(){
 const list=document.getElementById('courses'),panel=document.getElementById('enrollment'),form=document.getElementById('enrollmentForm'),feedback=document.getElementById('feedback');let selected=null;
 document.getElementById('year').textContent=new Date().getFullYear();
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const labels={biblical:'Formation biblique',practical:'Formation pratique',operational:'Formation opérationnelle',in_person:'Présentiel',online:'En ligne',hybrid:'Hybride'};
 function courseCard(c){return '<article class="course"><span class="tag">'+esc(labels[c.course_type]||c.course_type||'Formation')+'</span><h3>'+esc(c.title)+'</h3><p>'+esc(c.description||'Découvrez le contenu de cette formation auprès de l’équipe GLD.')+'</p><div class="meta">'+esc(labels[c.delivery_mode]||c.delivery_mode||'')+' · '+esc(c.language||'fr')+(c.duration_hours?' · '+esc(c.duration_hours)+' h':'')+'</div><button class="btn" type="button" data-course="'+esc(c.code)+'">Demander une inscription</button></article>';}
 async function load(){try{const r=await fetch('/api/v1/public/courses',{headers:{Accept:'application/json'}});if(!r.ok)throw new Error('HTTP '+r.status);const d=await r.json(),items=Array.isArray(d.data)?d.data:[];list.innerHTML=items.length?items.map(courseCard).join(''):'<div class="notice">Aucune formation publiée pour le moment. Revenez bientôt.</div>';list.querySelectorAll('[data-course]').forEach(b=>b.addEventListener('click',()=>openForm(items.find(c=>c.code===b.dataset.course))));}catch(e){list.innerHTML='<div class="notice">Le catalogue est momentanément indisponible. Merci de réessayer plus tard.</div>';console.warn('GLD Formation catalogue',e);}}
 function openForm(c){if(!c)return;selected=c;document.getElementById('selectedCourse').textContent='Formation choisie : '+c.title;feedback.className='feedback';feedback.textContent='';form.reset();panel.classList.add('open');panel.scrollIntoView({behavior:'smooth',block:'start'});}
 document.getElementById('cancelEnrollment').addEventListener('click',()=>{panel.classList.remove('open');selected=null;});
 form.addEventListener('submit',async e=>{e.preventDefault();if(!selected)return;const btn=form.querySelector('button[type=submit]');btn.disabled=true;btn.textContent='Envoi…';feedback.className='feedback';try{const p=Object.fromEntries(new FormData(form).entries());p.consent=p.consent==='1';const r=await fetch('/api/v1/public/courses/'+encodeURIComponent(selected.code)+'/enrollments',{method:'POST',headers:{'Accept':'application/json','Content-Type':'application/json'},body:JSON.stringify(p)});const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||'Impossible d’enregistrer la demande.');feedback.className='feedback show ok';feedback.textContent=d.message+' Référence : '+d.reference;form.reset();}catch(err){feedback.className='feedback show err';feedback.textContent=err.message;}finally{btn.disabled=false;btn.textContent='Envoyer ma demande';}});
 load();
})();
</script></body></html>
''', encoding='utf-8')
print('GLD Formation public catalogue, route and privacy-preserving enrollment endpoint installed.')


# Public media rendering for the training catalogue.
view = root / "resources/views/gld-training.blade.php"
html = view.read_text(encoding="utf-8")
if "GLD_TRAINING_PUBLIC_MEDIA_RENDER_V1" not in html:
    helper = r"""
 function gldOwnerMediaMarkup(item){
  const entries=Array.isArray(item.media_assets)?item.media_assets:[];
  const html=entries.map(entry=>{
   const url=entry&&(entry.download_url||entry.public_url||entry.url);
   const mime=String(entry&&(entry.mime_type||entry.mime||entry.type)||'').toLowerCase();
   if(typeof url!=='string'||!((url.startsWith('/')&&!url.startsWith('//'))||/^https:\/\//i.test(url)))return '';
   const safe=esc(url),alt=esc(entry.alt_text||entry.original_filename||item.title||'Média GLD');
   if(mime.startsWith('video/')||/\.(mp4|webm)(\?|$)/i.test(url))return '<video src="'+safe+'" controls playsinline preload="metadata" aria-label="'+alt+'"></video>';
   if(mime.startsWith('image/')||/\.(jpe?g|png|webp|gif)(\?|$)/i.test(url))return '<img src="'+safe+'" alt="'+alt+'" loading="lazy">';
   if(mime==='application/pdf'||/\.pdf(\?|$)/i.test(url))return '<a href="'+safe+'" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>';
   if(mime.startsWith('audio/'))return '<audio src="'+safe+'" controls preload="none"></audio>';
   return '';
  }).filter(Boolean);
  return html.length?'<div class="gld-info-media">'+html.join('')+'</div>':'';
 }
"""
    anchor = " function courseCard(c){"
    if html.count(anchor) != 1:
        raise SystemExit("GLD Formation media renderer: courseCard anchor missing or ambiguous.")
    html = html.replace(anchor, helper + "\\n" + anchor, 1)
    old = """return '<article class="course"><span class="tag">'"""
    new = """return '<article class="course">'+gldOwnerMediaMarkup(c)+'<span class="tag">'"""
    if html.count(old) != 1:
        raise SystemExit("GLD Formation media renderer: card HTML anchor missing or ambiguous.")
    html = html.replace(old, new, 1)
    html = html.replace("</style>", ".gld-info-media{display:grid;gap:10px;margin:0 0 12px}.gld-info-media img,.gld-info-media video{display:block;width:100%;max-height:260px;object-fit:contain;border-radius:9px;background:#101828}.gld-info-media audio{width:100%}\\n</style>", 1)
    html = html.replace("</body>", "<!-- GLD_TRAINING_PUBLIC_MEDIA_RENDER_V1 -->\\n</body>", 1)
    view.write_text(html, encoding="utf-8")
