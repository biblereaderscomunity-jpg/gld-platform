from pathlib import Path
import sys

root = Path(sys.argv[1])

def patch(path, replacements):
    source = path.read_text(encoding="utf-8")
    for old, new in replacements:
        if new in source:
            continue
        if old not in source:
            raise SystemExit(f"GLD lifecycle patch anchor missing in {path}: {old[:100]!r}")
        source = source.replace(old, new, 1)
    path.write_text(source, encoding="utf-8")

# Shared immutable audit writer.
trait = root / "app/Http/Controllers/Api/V1/Concerns/RecordsLifecycleAudit.php"
trait.parent.mkdir(parents=True, exist_ok=True)
trait.write_text(r'''<?php
namespace App\Http\Controllers\Api\V1\Concerns;
use App\Models\SystemAuditEvent;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Http\Request;
trait RecordsLifecycleAudit
{
    protected function recordLifecycle(Request $request, Model $record, string $event, array $metadata = []): void
    {
        SystemAuditEvent::create([
            'actor_user_id' => $request->user()->id,
            'event_key' => $event,
            'subject_type' => get_class($record),
            'subject_id' => (string) $record->getKey(),
            'safe_metadata' => $metadata,
            'created_at' => now(),
        ]);
    }
}
''', encoding="utf-8")

def add_trait(source, class_text):
    if "use RecordsLifecycleAudit;" in source:
        return source
    pos = source.find(class_text)
    if pos < 0:
        raise SystemExit("GLD lifecycle controller class not found: " + class_text)
    brace = pos + class_text.rfind("{") if "{" in class_text else source.find("{", pos + len(class_text))
    if brace < 0:
        raise SystemExit("GLD lifecycle controller opening brace not found.")
    return source[:brace + 1] + "\n    use RecordsLifecycleAudit;" + source[brace + 1:]

def add_import(source, anchor):
    line = "use App\\Http\\Controllers\\Api\\V1\\Concerns\\RecordsLifecycleAudit;"
    if line not in source:
        if anchor not in source:
            raise SystemExit("GLD lifecycle import anchor missing: " + anchor)
        source = source.replace(anchor, anchor + "\n" + line, 1)
    return source

# News: archive records its former state; restoration never republishes automatically.
p = root / "app/Http/Controllers/Api/V1/Admin/NewsArticleController.php"
s = add_import(p.read_text(encoding="utf-8"), "use App\\Models\\NewsArticle;")
s = add_trait(s, "class NewsArticleController extends Controller {")
s = s.replace(
    "$article->update(['status'=>'archived','archived_at'=>now()]);return $article->refresh();",
    "$previous=$article->status;$article->update(['status'=>'archived','archived_at'=>now(),'published_at'=>null]);$this->recordLifecycle($r,$article,'news.archived',['previous_status'=>$previous]);return $article->refresh();"
)
anchor = " public function archive(Request $r,NewsArticle $article)"
methods = """ public function unpublish(Request $r, NewsArticle $article){$this->assertRecord($r,$article);abort_unless($article->status==='published',422,'Seul un contenu publié peut être dépublié.');$article->update(['status'=>'approved','published_at'=>null]);$this->recordLifecycle($r,$article,'news.unpublished');return $article->refresh();}
 public function restore(Request $r, NewsArticle $article){$this->assertRecord($r,$article);abort_unless($article->status==='archived',409,'Cet article n’est pas archivé.');$event=\\App\\Models\\SystemAuditEvent::where('event_key','news.archived')->where('subject_type',NewsArticle::class)->where('subject_id',(string)$article->id)->latest('id')->first();$previous=data_get($event?->safe_metadata,'previous_status','draft');$status=$previous==='published'?'approved':(in_array($previous,['draft','submitted','approved','rejected'],true)?$previous:'draft');$article->update(['status'=>$status,'archived_at'=>null,'published_at'=>null]);$this->recordLifecycle($r,$article,'news.restored',['restored_status'=>$status]);return $article->refresh();}
"""
if methods.strip() not in s:
    if anchor not in s: raise SystemExit("GLD news archive method anchor missing.")
    s = s.replace(anchor, methods + "\n" + anchor, 1)
p.write_text(s, encoding="utf-8")

# Events: unpublish returns to draft; cancellation remains a distinct terminal business action.
p = root / "app/Http/Controllers/Api/V1/Admin/GldEventController.php"
s = add_import(p.read_text(encoding="utf-8"), "use App\\Models\\GldEvent;")
s = add_trait(s, "class GldEventController extends Controller {")
s = s.replace(
    "$event->update(['status'=>'published','published_at'=>now()]);return $event->refresh();",
    "$event->update(['status'=>'published','published_at'=>now()]);$this->recordLifecycle($r,$event,'event.published');return $event->refresh();"
)
s = s.replace(
    "$event->update(['status'=>'cancelled']);return $event->refresh();",
    "$event->update(['status'=>'cancelled','published_at'=>null]);$this->recordLifecycle($r,$event,'event.cancelled');return $event->refresh();"
)
anchor = " public function cancel(Request $r,GldEvent $event)"
method = " public function unpublish(Request $r, GldEvent $event){$this->assertRecord($r,$event);abort_unless($event->status==='published',422,'Seul un événement publié peut être dépublié.');$event->update(['status'=>'draft','published_at'=>null]);$this->recordLifecycle($r,$event,'event.unpublished');return $event->refresh();}\n"
if method.strip() not in s:
    if anchor not in s: raise SystemExit("GLD event cancel method anchor missing.")
    s = s.replace(anchor, method + anchor, 1)
p.write_text(s, encoding="utf-8")

# Gallery: archived content is restored as non-public, requiring a fresh publication.
p = root / "app/Http/Controllers/Api/V1/Gallery/GalleryManagementController.php"
s = add_import(p.read_text(encoding="utf-8"), "use App\\Models\\GalleryItem;")
s = add_trait(s, "class GalleryManagementController extends Controller")
s = s.replace(
    "$item->update(['status' => 'published', 'published_at' => now()]);",
    "$item->update(['status' => 'published', 'published_at' => now()]);\n        $this->recordLifecycle($request, $item, 'gallery.published');"
)
s = s.replace(
    "$item->update(['status' => 'archived', 'archived_at' => now()]);",
    "$previous = $item->status;\n        $item->update(['status' => 'archived', 'archived_at' => now(), 'published_at' => null]);\n        $this->recordLifecycle($request, $item, 'gallery.archived', ['previous_status' => $previous]);"
)
anchor = "    private function validated(Request $request, bool $partial = false): array"
method = """    public function restore(Request $request, GalleryItem $item)
    {
        $this->assertRecord($request, $item);
        abort_unless($item->status === 'archived', 409, 'Cette fiche n’est pas archivée.');
        $event = \\App\\Models\\SystemAuditEvent::where('event_key', 'gallery.archived')->where('subject_type', GalleryItem::class)->where('subject_id', (string) $item->id)->latest('id')->first();
        $previous = data_get($event?->safe_metadata, 'previous_status', 'draft');
        $status = $previous === 'published' ? 'submitted' : (in_array($previous, ['draft', 'submitted'], true) ? $previous : 'draft');
        $item->update(['status' => $status, 'archived_at' => null, 'published_at' => null]);
        $this->recordLifecycle($request, $item, 'gallery.restored', ['restored_status' => $status]);
        return $item->refresh();
    }

"""
if method.strip() not in s:
    if anchor not in s: raise SystemExit("GLD gallery validation anchor missing.")
    s = s.replace(anchor, method + anchor, 1)
p.write_text(s, encoding="utf-8")

# Resources: preserve translations/files; restoration is private and requires a new review.
p = root / "app/Http/Controllers/Api/V1/Resources/ResourceController.php"
s = add_import(p.read_text(encoding="utf-8"), "use App\\Models\\Resource;")
s = add_trait(s, "class ResourceController extends Controller")
anchor = "    public function review(Request $request, Resource $resource): JsonResponse"
methods = """    public function unpublish(Request $request, Resource $resource): JsonResponse
    {
        abort_unless($resource->status === 'published', 422, 'Seule une ressource publiée peut être dépubliée.');
        $resource->update(['status' => 'draft', 'visibility' => 'private', 'approved_by' => null, 'approved_at' => null]);
        $this->recordLifecycle($request, $resource, 'resource.unpublished');
        return response()->json(['resource' => $resource->fresh()]);
    }

    public function restore(Request $request, Resource $resource): JsonResponse
    {
        abort_unless($resource->status === 'archived', 409, 'Cette ressource n’est pas archivée.');
        $resource->update(['status' => 'draft', 'visibility' => 'private', 'approved_by' => null, 'approved_at' => null]);
        $this->recordLifecycle($request, $resource, 'resource.restored');
        return response()->json(['resource' => $resource->fresh()]);
    }

"""
if methods.strip() not in s:
    if anchor not in s: raise SystemExit("GLD resource review anchor missing.")
    s = s.replace(anchor, methods + anchor, 1)
needle = "        return response()->json(['resource' => $resource->fresh()]);\n    }\n}"
replacement = "        $this->recordLifecycle($request, $resource, 'resource.' . $status);\n        return response()->json(['resource' => $resource->fresh()]);\n    }\n}"
if replacement not in s:
    if needle not in s: raise SystemExit("GLD resource review result anchor missing.")
    s = s.replace(needle, replacement, 1)
p.write_text(s, encoding="utf-8")

# New actions inherit existing module-level permission middleware.
p = root / "routes/api.php"
s = p.read_text(encoding="utf-8")
routes = [
("            Route::post('/{resource}/submit', [ResourceController::class, 'submit']);",
 "            Route::post('/{resource}/submit', [ResourceController::class, 'submit']);\n            Route::post('/{resource}/unpublish', [ResourceController::class, 'unpublish']);\n            Route::post('/{resource}/restore', [ResourceController::class, 'restore']);"),
("            Route::post('/gallery/{item}/archive', [GalleryManagementController::class, 'archive']);",
 "            Route::post('/gallery/{item}/archive', [GalleryManagementController::class, 'archive']);\n            Route::post('/gallery/{item}/restore', [GalleryManagementController::class, 'restore']);"),
("            Route::post('/news/{article}/archive', [NewsArticleController::class, 'archive']);",
 "            Route::post('/news/{article}/archive', [NewsArticleController::class, 'archive']);\n            Route::post('/news/{article}/unpublish', [NewsArticleController::class, 'unpublish']);\n            Route::post('/news/{article}/restore', [NewsArticleController::class, 'restore']);"),
("            Route::post('/events/{event}/cancel', [GldEventController::class, 'cancel']);",
 "            Route::post('/events/{event}/cancel', [GldEventController::class, 'cancel']);\n            Route::post('/events/{event}/unpublish', [GldEventController::class, 'unpublish']);")
]
for old, new in routes:
    if new not in s:
        if old not in s: raise SystemExit("GLD lifecycle route anchor missing: " + old)
        s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
# Rejected news can return to draft for correction without erasing review history.
news_controller = root / "app/Http/Controllers/Api/V1/Admin/NewsArticleController.php"
news_source = news_controller.read_text(encoding="utf-8")
revise_method = """ public function revise(Request $r, NewsArticle $article){$this->assertRecord($r,$article);abort_unless($article->status==='rejected',409,'Seul un article rejeté peut être repris pour correction.');$article->update(['status'=>'draft','submitted_at'=>null,'approved_at'=>null,'approved_by'=>null,'published_at'=>null,'archived_at'=>null]);$this->recordLifecycle($r,$article,'news.reopened_for_revision');return $article->refresh();}
"""
if revise_method.strip() not in news_source:
    archive_anchor = " public function archive(Request $r,NewsArticle $article)"
    if archive_anchor not in news_source:
        raise SystemExit("GLD news archive method anchor missing for revision action.")
    news_source = news_source.replace(archive_anchor, revise_method + archive_anchor, 1)
news_controller.write_text(news_source, encoding="utf-8")

api = root / "routes/api.php"
api_source = api.read_text(encoding="utf-8")
route_anchor = "            Route::post('/news/{article}/restore', [NewsArticleController::class, 'restore']);"
new_route = route_anchor + "\n            Route::post('/news/{article}/revise', [NewsArticleController::class, 'revise']);"
if new_route not in api_source:
    if route_anchor not in api_source:
        raise SystemExit("GLD news restore route anchor missing for revision action.")
    api_source = api_source.replace(route_anchor, new_route, 1)
api.write_text(api_source, encoding="utf-8")

# Expose lifecycle controls in the existing dashboard row action renderer.
view = root / "resources/views/dashboard.blade.php"
patch(view, [
    (" missions:[['Missions','/api/v1/admin/missions']],",
     " missions:[['Missions','/api/v1/admin/missions'],['Missions archivées','/api/v1/admin/missions/archived']],"),
    (" projects:[['Projets','/api/v1/admin/projects']],",
     " projects:[['Projets','/api/v1/admin/projects'],['Projets archivés','/api/v1/admin/projects/archived']],"),
    (" const add=(label,action)=>actions.push(`<button type=\"button\" data-row-action=\"${action}\" data-id=\"${Number(id)}\" data-path=\"${escapeHtml(path)}\">${label}</button>`);",
     " const add=(label,action)=>actions.push(`<button type=\"button\" data-row-action=\"${action}\" data-id=\"${Number(id)}\" data-path=\"${escapeHtml(path)}\">${label}</button>`);\n if(path==='/api/v1/admin/missions/archived'&&status==='archived')add('Restaurer','restore');\n if(path==='/api/v1/admin/projects/archived')add('Restaurer','restore');"),
    (" else if(path==='/api/v1/admin/projects'){",
     " else if(path==='/api/v1/admin/missions/archived'&&action==='restore'){url=path.replace('/archived','')+'/'+id+'/restore';}\\n else if(path==='/api/v1/admin/projects/archived'&&action==='restore'){url=path.replace('/archived','')+'/'+id+'/restore';}\\n else if(path==='/api/v1/admin/projects'){"),
     " else if(path==='/api/v1/admin/missions/archived'&&action==='restore'){url=\`/api/v1/admin/missions/${id}/restore\`;}\n else if(path==='/api/v1/admin/projects/archived'&&action==='restore'){url=\`/api/v1/admin/projects/${id}/restore\`;}\n else if(path==='/api/v1/admin/projects'){url=action==='approve'?\`/api/v1/admin/projects/${id}/review\`:\`/api/v1/admin/projects/${id}/publish\`;body=action==='approve'?{decision:'approved'}:{is_public:true,public_summary:button.dataset.summary||''};}")
    (" if(path==='/api/v1/admin/news'&&status==='submitted')add('Approuver','approve');",
     " if(path==='/api/v1/admin/news'&&status==='submitted')add('Approuver','approve');\n if(path==='/api/v1/admin/news'&&status==='submitted')add('Rejeter','reject');"),
    (" if(path==='/api/v1/admin/news'&&status==='approved'&&record.visibility==='public')add('Publier','publish');",
     " if(path==='/api/v1/admin/news'&&status==='approved'&&record.visibility==='public')add('Publier','publish');\n if(path==='/api/v1/admin/news'&&status==='rejected')add('Corriger et resoumettre','revise');\n if(path==='/api/v1/admin/news'&&status==='published')add('Dépublier','unpublish');\n if(path==='/api/v1/admin/news'&&status!=='archived')add('Archiver','archive');\n if(path==='/api/v1/admin/news'&&status==='archived')add('Restaurer','restore');"),
    (" if(path==='/api/v1/admin/resources'&&status==='pending_review')add('Approuver publication','approve');",
     " if(path==='/api/v1/admin/resources'&&status==='pending_review')add('Approuver publication','approve');\n if(path==='/api/v1/admin/resources'&&status==='published')add('Dépublier','unpublish');\n if(path==='/api/v1/admin/resources'&&status==='archived')add('Restaurer','restore');"),
    (" if(path==='/api/v1/admin/gallery'&&status==='submitted')add('Publier (résultats à vérifier)','publish');",
     " if(path==='/api/v1/admin/gallery'&&status==='submitted')add('Publier (résultats à vérifier)','publish');\n if(path==='/api/v1/admin/gallery'&&status==='published')add('Archiver','archive');\n if(path==='/api/v1/admin/gallery'&&status==='archived')add('Restaurer','restore');"),
    (" if(path==='/api/v1/admin/events'&&status==='draft')add('Publier','publish');",
     " if(path==='/api/v1/admin/events'&&status==='draft')add('Publier','publish');\n if(path==='/api/v1/admin/events'&&status==='published')add('Dépublier','unpublish');"),
    (" if(['approve','publish'].includes(action)&&!confirm('Confirmer cette action ? Elle sera enregistrée dans GLD et pourra modifier le statut ou la visibilité de cet élément.'))return;",
     " if(['approve','reject','publish','unpublish','restore','revise'].includes(action)&&!confirm('Confirmer cette transition éditoriale ? Elle sera enregistrée dans le journal GLD.'))return;"),
    (" if(path==='/api/v1/admin/news'){url=action==='approve'?`/api/v1/admin/news/${id}/review`:`${path}/${id}/${action}`;if(action==='approve')body={decision:'approved'};}",
     " if(path==='/api/v1/admin/news'){url=['approve','reject'].includes(action)?`/api/v1/admin/news/${id}/review`:`${path}/${id}/${action}`;if(['approve','reject'].includes(action))body={decision:action==='approve'?'approved':'rejected'};}")
 ]);

print("GLD editorial lifecycle endpoints and audit logging installed.")
