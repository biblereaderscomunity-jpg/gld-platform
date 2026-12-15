# GLD INFO — audit des sources réelles
\nGénéré automatiquement depuis l’archive originale, sans la modifier.
\n## Routes API — communication, actualités, témoignages, événements, galerie, missions
\n- `routes/api.php:6` — `use App\Http\Controllers\Api\V1\Youth\YouthActivityController as AdminYouthActivityController;`\n- `routes/api.php:7` — `use App\Http\Controllers\Api\V1\Public\YouthActivityController as PublicYouthActivityController;`\n- `routes/api.php:8` — `use App\Http\Controllers\Api\V1\Public\GalleryController as PublicGalleryController;`\n- `routes/api.php:9` — `use App\Http\Controllers\Api\V1\Gallery\GalleryManagementController;`\n- `routes/api.php:10` — `use App\Http\Controllers\Api\V1\Admin\NewsArticleController;`\n- `routes/api.php:11` — `use App\Http\Controllers\Api\V1\Admin\GldEventController;`\n- `routes/api.php:12` — `use App\Http\Controllers\Api\V1\Public\NewsController;`\n- `routes/api.php:13` — `use App\Http\Controllers\Api\V1\Public\MissionController as PublicMissionController;`\n- `routes/api.php:14` — `use App\Http\Controllers\Api\V1\Public\ProjectController as PublicProjectController;`\n- `routes/api.php:15` — `use App\Http\Controllers\Api\V1\Public\CourseController as PublicCourseController;`\n- `routes/api.php:17` — `use App\Http\Controllers\Api\V1\Public\ContactRequestController as PublicContactRequestController;`\n- `routes/api.php:19` — `use App\Http\Controllers\Api\V1\Public\DigitalApplicationController as PublicDigitalApplicationController;`\n- `routes/api.php:22` — `use App\Http\Controllers\Api\V1\Public\PublicSettingsController;`\n- `routes/api.php:23` — `use App\Http\Controllers\Api\V1\Admin\TestimonyController as AdminTestimonyController;`\n- `routes/api.php:24` — `use App\Http\Controllers\Api\V1\Public\TestimonyController as PublicTestimonyController;`\n- `routes/api.php:32` — `use App\Http\Controllers\Api\V1\MissionActivityController;`\n- `routes/api.php:33` — `use App\Http\Controllers\Api\V1\MissionController;`\n- `routes/api.php:34` — `use App\Http\Controllers\Api\V1\MissionNeedController;`\n- `routes/api.php:35` — `use App\Http\Controllers\Api\V1\MissionReportController;`\n- `routes/api.php:36` — `use App\Http\Controllers\Api\V1\MissionTeamController;`\n- `routes/api.php:46` — `use App\Http\Controllers\Api\V1\Resources\PublicResourceController;`\n- `routes/api.php:47` — `use App\Http\Controllers\Api\V1\Resources\ResourceCategoryController;`\n- `routes/api.php:48` — `use App\Http\Controllers\Api\V1\Resources\ResourceController;`\n- `routes/api.php:49` — `use App\Http\Controllers\Api\V1\Resources\ResourceTranslationController;`\n- `routes/api.php:62` — `Route::get('/resources/categories', [PublicResourceController::class, 'categories']);`\n- `routes/api.php:63` — `Route::get('/resources', [PublicResourceController::class, 'index']);`\n- `routes/api.php:64` — `Route::get('/resources/{slug}', [PublicResourceController::class, 'show']);`\n- `routes/api.php:67` — `// Communication, contact, applications and public configuration.`\n- `routes/api.php:68` — `Route::get('/public/missions', [PublicMissionController::class, 'index']);`\n- `routes/api.php:69` — `Route::get('/public/missions/{mission}', [PublicMissionController::class, 'show']);`\n- `routes/api.php:70` — `Route::get('/public/projects', [PublicProjectController::class, 'index']);`\n- `routes/api.php:71` — `Route::get('/public/projects/{project}', [PublicProjectController::class, 'show']);`\n- `routes/api.php:72` — `Route::get('/public/courses', [PublicCourseController::class, 'index']);`\n- `routes/api.php:73` — `Route::get('/public/courses/{course}', [PublicCourseController::class, 'show']);`\n- `routes/api.php:74` — `Route::get('/public/news', [NewsController::class, 'index']);`\n- `routes/api.php:75` — `Route::get('/public/news/{slug}', [NewsController::class, 'show']);`\n- `routes/api.php:76` — `Route::post('/public/contact-requests', [PublicContactRequestController::class, 'store'])`\n- `routes/api.php:78` — `Route::get('/public/contact-requests/{contactRequest}/messages', [PublicContactRequestController::class, 'messages'])`\n- `routes/api.php:80` — `Route::post('/public/contact-requests/{contactRequest}/messages', [PublicContactRequestController::class, 'addMessage'])`\n- `routes/api.php:82` — `Route::get('/public/applications', [PublicDigitalApplicationController::class, 'index']);`\n- `routes/api.php:83` — `Route::get('/public/applications/{slug}', [PublicDigitalApplicationController::class, 'show']);`\n- `routes/api.php:84` — `Route::get('/public/settings', [PublicSettingsController::class, 'index']);`\n- `routes/api.php:85` — `Route::get('/public/gallery', [PublicGalleryController::class, 'index']);`\n- `routes/api.php:86` — `Route::get('/public/gallery/{slug}', [PublicGalleryController::class, 'show']);`\n- `routes/api.php:87` — `Route::get('/public/youth-activities', [PublicYouthActivityController::class, 'index']);`\n- `routes/api.php:88` — `Route::get('/public/testimonies', [PublicTestimonyController::class, 'index']);`\n- `routes/api.php:89` — `Route::get('/public/testimonies/{slug}', [PublicTestimonyController::class, 'show']);`\n- `routes/api.php:114` — `Route::apiResource('countries', CountryController::class)->only(['index', 'store', 'show', 'update', 'destroy']);`\n- `routes/api.php:115` — `Route::apiResource('national-directorates', NationalDirectorateController::class)->only(['index', 'store', 'update', 'destroy']);`\n- `routes/api.php:116` — `Route::apiResource('units', OrganizationalUnitController::class)->only(['index', 'store', 'show', 'update', 'destroy']);`\n- `routes/api.php:119` — `Route::middleware('can:manage-missions')->prefix('admin/missions')->group(function () {`\n- `routes/api.php:120` — `Route::get('/', [MissionController::class, 'index']);`\n- `routes/api.php:121` — `Route::post('/', [MissionController::class, 'store']);`\n- `routes/api.php:122` — `Route::get('/{mission}', [MissionController::class, 'show']);`\n- `routes/api.php:123` — `Route::patch('/{mission}', [MissionController::class, 'update']);`\n- `routes/api.php:124` — `Route::post('/{mission}/archive', [MissionController::class, 'archive']);`\n- `routes/api.php:125` — `Route::post('/{mission}/team', [MissionTeamController::class, 'store']);`\n- `routes/api.php:126` — `Route::patch('/team/{member}', [MissionTeamController::class, 'update']);`\n- `routes/api.php:127` — `Route::post('/{mission}/activities', [MissionActivityController::class, 'store']);`\n- `routes/api.php:128` — `Route::patch('/{mission}/activities/{activity}', [MissionActivityController::class, 'update']);`\n- `routes/api.php:129` — `Route::post('/{mission}/reports', [MissionReportController::class, 'store']);`\n- `routes/api.php:130` — `Route::post('/{mission}/needs', [MissionNeedController::class, 'store']);`\n- `routes/api.php:133` — `Route::post('/admin/mission-reports/{report}/review', [MissionReportController::class, 'review'])`\n- `routes/api.php:134` — `->middleware('can:review-mission-reports');`\n- `routes/api.php:173` — `Route::middleware('can:manage-youth-activities')->prefix('admin/youth-activities')->group(function () {`\n- `routes/api.php:174` — `Route::get('/', [AdminYouthActivityController::class, 'index']);`\n- `routes/api.php:175` — `Route::post('/', [AdminYouthActivityController::class, 'store']);`\n- `routes/api.php:176` — `Route::patch('/{activity}', [AdminYouthActivityController::class, 'update']);`\n- `routes/api.php:177` — `Route::patch('/{activity}/safeguards', [AdminYouthActivityController::class, 'updateSafeguards']);`\n- `routes/api.php:178` — `Route::post('/{activity}/submit', [AdminYouthActivityController::class, 'submit']);`\n- `routes/api.php:179` — `Route::post('/{activity}/attendance', [AdminYouthActivityController::class, 'recordAttendance']);`\n- `routes/api.php:180` — `Route::post('/{activity}/complete', [AdminYouthActivityController::class, 'complete']);`\n- `routes/api.php:182` — `Route::post('/admin/youth-activities/{activity}/approve', [AdminYouthActivityController::class, 'approve'])`\n- `routes/api.php:183` — `->middleware(['can:manage-youth-activities', 'can:approve-youth-activities']);`\n- `routes/api.php:203` — `Route::middleware('can:manage-resources')->prefix('admin/resources')->group(function () {`\n- `routes/api.php:204` — `Route::get('/categories', [ResourceCategoryController::class, 'index']);`\n- `routes/api.php:205` — `Route::post('/categories', [ResourceCategoryController::class, 'store']);`\n- `routes/api.php:206` — `Route::patch('/categories/{category}', [ResourceCategoryController::class, 'update']);`\n- `routes/api.php:207` — `Route::get('/', [ResourceController::class, 'index']);`\n- `routes/api.php:208` — `Route::post('/', [ResourceController::class, 'store']);`\n- `routes/api.php:209` — `Route::get('/{resource}', [ResourceController::class, 'show']);`\n- `routes/api.php:210` — `Route::patch('/{resource}', [ResourceController::class, 'update']);`\n- `routes/api.php:211` — `Route::post('/{resource}/submit', [ResourceController::class, 'submit']);`\n- `routes/api.php:212` — `Route::post('/{resource}/translations', [ResourceTranslationController::class, 'store']);`\n- `routes/api.php:215` — `Route::post('/admin/resources/{resource}/review', [ResourceController::class, 'review'])`\n- `routes/api.php:216` — `->middleware('can:review-resources');`\n- `routes/api.php:219` — `Route::get('/gallery', [GalleryManagementController::class, 'index']);`\n- `routes/api.php:220` — `Route::post('/gallery', [GalleryManagementController::class, 'store']);`\n- `routes/api.php:221` — `Route::patch('/gallery/{item}', [GalleryManagementController::class, 'update']);`\n- `routes/api.php:222` — `Route::post('/gallery/{item}/submit', [GalleryManagementController::class, 'submit']);`\n- `routes/api.php:223` — `Route::post('/gallery/{item}/publish', [GalleryManagementController::class, 'publish']);`\n- `routes/api.php:224` — `Route::post('/gallery/{item}/archive', [GalleryManagementController::class, 'archive']);`\n- `routes/api.php:225` — `Route::apiResource('news', NewsArticleController::class)->only(['index', 'store', 'update']);`\n- `routes/api.php:226` — `Route::post('/news/{article}/submit', [NewsArticleController::class, 'submit']);`\n- `routes/api.php:227` — `Route::post('/news/{article}/publish', [NewsArticleController::class, 'publish']);`\n- `routes/api.php:228` — `Route::post('/news/{article}/archive', [NewsArticleController::class, 'archive']);`\n- `routes/api.php:229` — `Route::apiResource('events', GldEventController::class)->only(['index', 'store', 'update']);`\n- `routes/api.php:230` — `Route::post('/events/{event}/publish', [GldEventController::class, 'publish']);`\n- `routes/api.php:231` — `Route::post('/events/{event}/cancel', [GldEventController::class, 'cancel']);`\n- `routes/api.php:233` — `Route::post('/admin/news/{article}/review', [NewsArticleController::class, 'review'])`\n- `routes/api.php:236` — `// Testimonies: private by default; separate review permission.`\n- `routes/api.php:237` — `Route::middleware(['can:manage-testimonies'])->prefix('admin')->group(function () {`\n- `routes/api.php:238` — `Route::get('/testimonies', [AdminTestimonyController::class, 'index']);`\n- `routes/api.php:239` — `Route::post('/testimonies', [AdminTestimonyController::class, 'store']);`\n- `routes/api.php:240` — `Route::post('/testimonies/{testimony}/submit', [AdminTestimonyController::class, 'submit']);`\n- `routes/api.php:241` — `Route::post('/testimonies/{testimony}/consent', [AdminTestimonyController::class, 'recordConsent']);`\n- `routes/api.php:242` — `Route::post('/testimonies/{testimony}/withdraw', [AdminTestimonyController::class, 'withdraw']);`\n- `routes/api.php:243` — `Route::post('/testimonies/{testimony}/publish', [AdminTestimonyController::class, 'publish']);`\n- `routes/api.php:245` — `Route::post('/admin/testimonies/{testimony}/review', [AdminTestimonyController::class, 'review'])`\n- `routes/api.php:246` — `->middleware('can:review-testimonies');`\n- `routes/api.php:275` — `Route::get('/permissions', [UserManagementController::class, 'permissions']);`\n- `routes/api.php:276` — `Route::put('/roles/{role}/permissions', [UserManagementController::class, 'updateRolePermissions']);`\n- `routes/api.php:280` — `Route::get('/users/{user}/account-events', [UserManagementController::class, 'events']);`\n- `routes/api.php:286` — `Route::get('/system-audit-events', [SystemSettingsController::class, 'auditEvents']);`\n
## Fichiers sources correspondants
\n- `app/Http/Controllers/Api/V1/Admin/GldEventController.php`\n- `app/Http/Controllers/Api/V1/Admin/NewsArticleController.php`\n- `app/Http/Controllers/Api/V1/Admin/TestimonyController.php`\n- `app/Http/Controllers/Api/V1/Gallery/GalleryManagementController.php`\n- `app/Http/Controllers/Api/V1/MissionActivityController.php`\n- `app/Http/Controllers/Api/V1/MissionController.php`\n- `app/Http/Controllers/Api/V1/MissionNeedController.php`\n- `app/Http/Controllers/Api/V1/MissionReportController.php`\n- `app/Http/Controllers/Api/V1/MissionTeamController.php`\n- `app/Http/Controllers/Api/V1/Public/ContactRequestController.php`\n- `app/Http/Controllers/Api/V1/Public/CourseController.php`\n- `app/Http/Controllers/Api/V1/Public/DigitalApplicationController.php`\n- `app/Http/Controllers/Api/V1/Public/GalleryController.php`\n- `app/Http/Controllers/Api/V1/Public/MissionController.php`\n- `app/Http/Controllers/Api/V1/Public/NewsController.php`\n- `app/Http/Controllers/Api/V1/Public/ProjectController.php`\n- `app/Http/Controllers/Api/V1/Public/PublicSettingsController.php`\n- `app/Http/Controllers/Api/V1/Public/TestimonyController.php`\n- `app/Http/Controllers/Api/V1/Public/YouthActivityController.php`\n- `app/Http/Controllers/Api/V1/Resources/PublicResourceController.php`\n- `app/Http/Controllers/Api/V1/Resources/ResourceCategoryController.php`\n- `app/Http/Controllers/Api/V1/Resources/ResourceController.php`\n- `app/Http/Controllers/Api/V1/Resources/ResourceTranslationController.php`\n- `app/Http/Controllers/Api/V1/Youth/YouthActivityController.php`\n- `app/Models/GalleryItem.php`\n- `app/Models/GldEvent.php`\n- `app/Models/Mission.php`\n- `app/Models/MissionActivity.php`\n- `app/Models/MissionNeed.php`\n- `app/Models/MissionReport.php`\n- `app/Models/MissionTeam.php`\n- `app/Models/NewsArticle.php`\n- `app/Models/Permission.php`\n- `app/Models/Resource.php`\n- `app/Models/ResourceCategory.php`\n- `app/Models/ResourceFile.php`\n- `app/Models/ResourceTranslation.php`\n- `app/Models/SystemAuditEvent.php`\n- `app/Models/Testimony.php`\n- `app/Models/TestimonyMedia.php`\n- `app/Models/TestimonyReview.php`\n- `app/Models/UserAccountEvent.php`\n- `app/Models/YouthActivity.php`\n- `app/Models/YouthActivitySafeguard.php`\n- `database/migrations/2026_01_01_000005_create_roles_and_permissions_tables.php`\n- `database/migrations/2026_01_01_000008_create_missions_table.php`\n- `database/migrations/2026_01_01_000009_create_mission_teams_table.php`\n- `database/migrations/2026_01_01_000010_create_mission_activities_table.php`\n- `database/migrations/2026_01_01_000011_create_mission_reports_table.php`\n- `database/migrations/2026_01_01_000012_create_mission_needs_table.php`\n- `database/migrations/2026_01_01_000033_create_resource_categories_table.php`\n- `database/migrations/2026_01_01_000034_create_resources_table.php`\n- `database/migrations/2026_01_01_000035_create_resource_translations_table.php`\n- `database/migrations/2026_01_01_000036_create_resource_files_table.php`\n- `database/migrations/2026_01_01_000037_create_news_articles_table.php`\n- `database/migrations/2026_01_01_000038_create_events_table.php`\n- `database/migrations/2026_01_01_000040_create_testimonies_table.php`\n- `database/migrations/2026_01_01_000041_create_testimony_media_table.php`\n- `database/migrations/2026_01_01_000042_create_testimony_reviews_table.php`\n- `database/migrations/2026_01_01_000053_create_gallery_items_table.php`\n- `database/migrations/2026_01_01_000054_create_youth_activity_tables.php`\n- `database/migrations/2026_01_01_000071_create_user_account_events_table.php`\n- `database/migrations/2026_01_01_000081_create_system_audit_events_table.php`\n- `database/migrations/2026_12_07_000003_add_country_scope_to_gallery_and_youth_activities.php`\n
## Méthodes de contrôleurs et références aux statuts de publication
\n### `app/Http/Controllers/Api/V1/Admin/GldEventController.php`\n- Méthodes : index, store, update, publish, cancel\n- Statuts littéraux : 'draft', 'published'\n### `app/Http/Controllers/Api/V1/Admin/NewsArticleController.php`\n- Méthodes : index, store, update, submit, review, publish, archive\n- Statuts littéraux : 'approved', 'archived', 'draft', 'published', 'submitted'\n### `app/Http/Controllers/Api/V1/Admin/TestimonyController.php`\n- Méthodes : index, store, submit, recordConsent, review, publish, withdraw\n- Statuts littéraux : "approved", "draft", "published", "submitted"\n### `app/Http/Controllers/Api/V1/Gallery/GalleryManagementController.php`\n- Méthodes : index, store, update, submit, publish, archive, validated, applyCountry\n- Statuts littéraux : 'archived', 'draft', 'published', 'submitted'\n### `app/Http/Controllers/Api/V1/MissionActivityController.php`\n- Méthodes : store, update\n- Statuts littéraux : aucun détecté\n### `app/Http/Controllers/Api/V1/MissionController.php`\n- Méthodes : index, store, show, update, archive, rules\n- Statuts littéraux : 'approved', 'archived', 'draft', 'submitted'\n### `app/Http/Controllers/Api/V1/MissionNeedController.php`\n- Méthodes : store\n- Statuts littéraux : aucun détecté\n### `app/Http/Controllers/Api/V1/MissionReportController.php`\n- Méthodes : store, review\n- Statuts littéraux : 'approved', 'submitted'\n### `app/Http/Controllers/Api/V1/MissionTeamController.php`\n- Méthodes : store, update\n- Statuts littéraux : aucun détecté\n### `app/Http/Controllers/Api/V1/Public/ContactRequestController.php`\n- Méthodes : store, messages, addMessage, authorizeConversation\n- Statuts littéraux : aucun détecté\n### `app/Http/Controllers/Api/V1/Public/CourseController.php`\n- Méthodes : index, show, publicData\n- Statuts littéraux : 'published'\n### `app/Http/Controllers/Api/V1/Public/DigitalApplicationController.php`\n- Méthodes : index, show\n- Statuts littéraux : 'published'\n### `app/Http/Controllers/Api/V1/Public/GalleryController.php`\n- Méthodes : index, show\n- Statuts littéraux : 'published'\n### `app/Http/Controllers/Api/V1/Public/MissionController.php`\n- Méthodes : index, show, publicData\n- Statuts littéraux : 'approved'\n### `app/Http/Controllers/Api/V1/Public/NewsController.php`\n- Méthodes : index, show\n- Statuts littéraux : 'published'\n### `app/Http/Controllers/Api/V1/Public/ProjectController.php`\n- Méthodes : index, show, publicData\n- Statuts littéraux : 'approved'\n### `app/Http/Controllers/Api/V1/Public/PublicSettingsController.php`\n- Méthodes : index, castValue\n- Statuts littéraux : aucun détecté\n### `app/Http/Controllers/Api/V1/Public/TestimonyController.php`\n- Méthodes : publicQuery, index, show\n- Statuts littéraux : "approved", "published"\n### `app/Http/Controllers/Api/V1/Public/YouthActivityController.php`\n- Méthodes : index\n- Statuts littéraux : 'approved'\n### `app/Http/Controllers/Api/V1/Resources/PublicResourceController.php`\n- Méthodes : categories, index, show\n- Statuts littéraux : 'published'\n### `app/Http/Controllers/Api/V1/Resources/ResourceCategoryController.php`\n- Méthodes : index, store, update\n- Statuts littéraux : aucun détecté\n### `app/Http/Controllers/Api/V1/Resources/ResourceController.php`\n- Méthodes : index, store, show, update, submit, review\n- Statuts littéraux : 'archived', 'draft', 'published'\n### `app/Http/Controllers/Api/V1/Resources/ResourceTranslationController.php`\n- Méthodes : store\n- Statuts littéraux : 'published'\n### `app/Http/Controllers/Api/V1/Youth/YouthActivityController.php`\n- Méthodes : index, store, update, updateSafeguards, recordAttendance, submit, approve, complete, validated, applyCountry\n- Statuts littéraux : 'approved', 'draft', 'submitted'\n\n## Extraits des contrôleurs et modèles pour le raccordement GLD INFO\n\n### \`app/Http/Controllers/Api/V1/Public/NewsController.php\`\n\`\`\`php\n<?php
namespace App\Http\Controllers\Api\V1\Public;
use App\Http\Controllers\Controller;
use App\Models\NewsArticle;
use Illuminate\Http\Request;
class NewsController extends Controller {
 public function index(Request $r){return NewsArticle::query()->where('status','published')->where('visibility','public')->when($r->filled('language'),fn($q)=>$q->where('language',$r->input('language')))->when($r->filled('country_id'),fn($q)=>$q->where('country_id',$r->integer('country_id')))->latest('published_at')->paginate(12,['id','title','slug','summary','language','cover_path','published_at']);}
 public function show(string $slug){return NewsArticle::where('slug',$slug)->where('status','published')->where('visibility','public')->firstOrFail(['id','title','slug','summary','body','language','cover_path','published_at']);}
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/TestimonyController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\Testimony;
use Illuminate\Http\Request;

class TestimonyController extends Controller
{
    private function publicQuery()
    {
        return Testimony::query()
            ->where("status", "published")
            ->where("visibility", "public")
            ->where("consent_status", "approved")
            ->where(fn ($q) => $q->where("is_minor", false)->orWhereNotNull("guardian_consent_received_at"));
    }

    public function index(Request $request)
    {
        return $this->publicQuery()
            ->with(["media" => fn ($q) => $q->where("publicly_approved", true)->select(["id", "testimony_id", "media_type", "caption", "language"])])
            ->when($request->filled("language"), fn ($q) => $q->where("language", $request->input("language")))
            ->when($request->filled("country_id"), fn ($q) => $q->where("country_id", $request->integer("country_id")))
            ->latest("published_at")
            ->paginate(12, ["id", "title", "slug", "summary", "language", "category", "person_display_name", "use_pseudonym", "published_at"]);
    }

    public function show(string $slug)
    {
        return $this->publicQuery()
            ->with(["media" => fn ($q) => $q->where("publicly_approved", true)->select(["id", "testimony_id", "media_type", "caption", "language"])])
            ->where("slug", $slug)
            ->firstOrFail(["id", "title", "slug", "summary", "story", "language", "category", "person_display_name", "use_pseudonym", "published_at"]);
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/MissionController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\Mission;
use Illuminate\Http\JsonResponse;

class MissionController extends Controller
{
    private const PUBLIC_STATUSES = ['approved', 'in_progress', 'completed'];

    public function index(): JsonResponse
    {
        $missions = Mission::query()
            ->with('country:id,name')
            ->whereIn('status', self::PUBLIC_STATUSES)
            ->latest()
            ->limit(50)
            ->get()
            ->map(fn (Mission $mission) => $this->publicData($mission));

        return response()->json(['data' => $missions]);
    }

    public function show(string $mission): JsonResponse
    {
        $record = Mission::query()
            ->with('country:id,name')
            ->whereIn('status', self::PUBLIC_STATUSES)
            ->where(fn ($query) => $query->whereKey($mission)->orWhere('reference', $mission))
            ->firstOrFail();

        return response()->json(['data' => $this->publicData($record)]);
    }

    private function publicData(Mission $mission): array
    {
        return [
            'id' => $mission->id,
            'reference' => $mission->reference,
            'title' => $mission->title,
            'description' => $mission->description,
            'mission_type' => $mission->mission_type,
            'status' => $mission->status,
            'country_name' => $mission->country?->name,
            'province_or_region' => $mission->province_or_region,
            'locality' => $mission->locality,
            'planned_start_date' => $mission->planned_start_date?->toDateString(),
            'planned_end_date' => $mission->planned_end_date?->toDateString(),
            'actual_start_date' => $mission->actual_start_date?->toDateString(),
            'actual_end_date' => $mission->actual_end_date?->toDateString(),
        ];
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/GalleryController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\GalleryItem;
use Illuminate\Http\Request;

class GalleryController extends Controller
{
    public function index(Request $request)
    {
        return GalleryItem::query()
            ->where('status', 'published')
            ->when($request->filled('country'), fn ($query) => $query->where('country_name', (string) $request->input('country')))
            ->when($request->filled('type'), fn ($query) => $query->where('activity_type', (string) $request->input('type')))
            ->orderByDesc('activity_date')
            ->orderByDesc('published_at')
            ->paginate(12, [
                'id', 'title', 'slug', 'activity_type', 'country_name', 'location_name',
                'activity_date', 'description', 'cover_url', 'media', 'results_summary',
                'results_status', 'published_at',
            ])->through(function ($item) {
                if ($item->results_status !== 'verified') {
                    $item->results_summary = null;
                }
                return $item;
            });
    }

    public function show(string $slug)
    {
        $item = GalleryItem::query()
            ->where('slug', $slug)
            ->where('status', 'published')
            ->firstOrFail([
                'id', 'title', 'slug', 'activity_type', 'country_name', 'location_name',
                'activity_date', 'description', 'cover_url', 'media', 'results_summary',
                'results_status', 'published_at',
            ]);

        if ($item->results_status !== 'verified') {
            $item->results_summary = null;
        }

        return $item;
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/YouthActivityController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\YouthActivity;
use Illuminate\Http\Request;

class YouthActivityController extends Controller
{
    public function index(Request $request)
    {
        return YouthActivity::query()
            ->whereIn('status', ['approved', 'completed'])
            ->when($request->filled('country'), fn ($q) => $q->where('country_name', $request->string('country')))
            ->when($request->filled('activity_type'), fn ($q) => $q->where('activity_type', $request->string('activity_type')))
            ->orderByDesc('starts_on')
            ->paginate(12, ['id', 'title', 'activity_type', 'country_name', 'location_name', 'starts_on', 'ends_on', 'operational_description', 'status']);
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Admin/GldEventController.php\`\n\`\`\`php\n<?php
namespace App\Http\Controllers\Api\V1\Admin;
use App\Http\Controllers\Api\V1\Concerns\EnforcesTerritorialAccess;
use App\Http\Controllers\Controller;
use App\Models\GldEvent;
use Illuminate\Http\Request;
use Illuminate\Support\Str;
class GldEventController extends Controller {
    use EnforcesTerritorialAccess;
 public function index(Request $r){return $this->scoped(GldEvent::query(), $r)->when($r->filled('status'),fn($q)=>$q->where('status',$r->input('status')))->when($r->filled('country_id'),fn($q)=>$q->where('country_id',$r->integer('country_id')))->orderBy('starts_at')->paginate(20);}
 public function store(Request $r){$d=$r->validate(['country_id'=>['nullable','exists:countries,id'],'title'=>['required','string','max:255'],'description'=>['nullable','string'],'event_type'=>['required','string','max:40'],'venue'=>['nullable','string','max:255'],'online_url'=>['nullable','url','max:2048'],'starts_at'=>['required','date'],'ends_at'=>['nullable','date','after:starts_at'],'timezone'=>['nullable','timezone']]);$this->assertCountryInput($r,$d);$d['created_by']=$r->user()->id;$d['slug']=Str::slug($d['title']).'-'.Str::lower(Str::random(8));$d['status']='draft';return response()->json(GldEvent::create($d),201);}
 public function update(Request $r,GldEvent $event){$this->assertRecord($r,$event);abort_unless($event->status==='draft',422);$d=$r->validate(['title'=>['sometimes','required','string','max:255'],'description'=>['nullable','string'],'event_type'=>['sometimes','required','string','max:40'],'venue'=>['nullable','string','max:255'],'online_url'=>['nullable','url','max:2048'],'starts_at'=>['sometimes','required','date'],'ends_at'=>['nullable','date'],'timezone'=>['nullable','timezone']]);$event->update($d);return $event->refresh();}
 public function publish(Request $r,GldEvent $event){$this->assertRecord($r,$event);abort_unless($event->status==='draft',422);$event->update(['status'=>'published','published_at'=>now()]);return $event->refresh();}
 public function cancel(Request $r,GldEvent $event){$this->assertRecord($r,$event);abort_unless(in_array($event->status,['draft','published'],true),422);$event->update(['status'=>'cancelled']);return $event->refresh();}
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Admin/NewsArticleController.php\`\n\`\`\`php\n<?php
namespace App\Http\Controllers\Api\V1\Admin;
use App\Http\Controllers\Api\V1\Concerns\EnforcesTerritorialAccess;
use App\Http\Controllers\Controller;
use App\Models\NewsArticle;
use App\Models\CommunicationReview;
use Illuminate\Http\Request;
use Illuminate\Support\Str;
use Illuminate\Validation\Rule;
class NewsArticleController extends Controller {
    use EnforcesTerritorialAccess;
 public function index(Request $r){return $this->scoped(NewsArticle::query(), $r)->when($r->filled('status'),fn($q)=>$q->where('status',$r->input('status')))->when($r->filled('country_id'),fn($q)=>$q->where('country_id',$r->integer('country_id')))->latest()->paginate(20);}
 public function store(Request $r){$d=$r->validate(['country_id'=>['nullable','exists:countries,id'],'title'=>['required','string','max:255'],'summary'=>['nullable','string','max:2000'],'body'=>['required','string'],'language'=>['required','string','max:10'],'visibility'=>['required',Rule::in(['public','restricted','private'])]]);$this->assertCountryInput($r, $d);$d['author_id']=$r->user()->id;$d['slug']=Str::slug($d['title']).'-'.Str::lower(Str::random(8));$d['status']='draft';return response()->json(NewsArticle::create($d),201);}
 public function update(Request $r,NewsArticle $article){$this->assertRecord($r,$article);abort_unless($article->status==='draft',422,'Seuls les brouillons peuvent être modifiés.');$d=$r->validate(['title'=>['sometimes','required','string','max:255'],'summary'=>['nullable','string','max:2000'],'body'=>['sometimes','required','string'],'language'=>['sometimes','required','string','max:10'],'visibility'=>['sometimes','required',Rule::in(['public','restricted','private'])]]);$article->update($d);return $article->refresh();}
 public function submit(Request $r,NewsArticle $article){$this->assertRecord($r,$article);abort_unless($article->status==='draft',422);$article->update(['status'=>'submitted','submitted_at'=>now()]);return $article->refresh();}
 public function review(Request $r,NewsArticle $article){$this->assertRecord($r,$article);$d=$r->validate(['decision'=>['required',Rule::in(['approved','rejected'])],'notes'=>['nullable','string','max:4000']]);abort_unless($article->status==='submitted',422);$article->update(['status'=>$d['decision'],'approved_at'=>$d['decision']==='approved'?now():null,'approved_by'=>$r->user()->id]);CommunicationReview::create(['content_type'=>'news','content_id'=>$article->id,'reviewer_id'=>$r->user()->id,'decision'=>$d['decision'],'notes'=>$d['notes']??null,'decided_at'=>now()]);return $article->refresh();}
 public function publish(Request $r,NewsArticle $article){$this->assertRecord($r,$article);abort_unless($article->status==='approved'&&$article->visibility==='public',422,'Approbation et visibilité publique requises.');$article->update(['status'=>'published','published_at'=>now()]);return $article->refresh();}
 public function archive(Request $r,NewsArticle $article){$this->assertRecord($r,$article);$article->update(['status'=>'archived','archived_at'=>now()]);return $article->refresh();}
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Admin/TestimonyController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Admin;
use App\Http\Controllers\Api\V1\Concerns\EnforcesTerritorialAccess;

use App\Http\Controllers\Controller;
use App\Models\Testimony;
use App\Models\TestimonyReview;
use Illuminate\Http\Request;
use Illuminate\Support\Str;
use Illuminate\Validation\Rule;

class TestimonyController extends Controller
{
    use EnforcesTerritorialAccess;
    public function index(Request $request)
    {
        return $this->scoped(Testimony::query(), $request)
            ->with(["media:id,testimony_id,media_type,caption,language,publicly_approved"])
            ->when($request->filled("status"), fn ($q) => $q->where("status", $request->input("status")))
            ->when($request->filled("country_id"), fn ($q) => $q->where("country_id", $request->integer("country_id")))
            ->latest()->paginate(20);
    }

    public function store(Request $request)
    {
        $data = $request->validate([
            "country_id" => ["nullable", "exists:countries,id"],
            "title" => ["required", "string", "max:255"],
            "summary" => ["nullable", "string", "max:2000"],
            "story" => ["required", "string"],
            "language" => ["required", "string", "max:10"],
            "category" => ["nullable", "string", "max:40"],
            "person_display_name" => ["nullable", "string", "max:255"],
            "use_pseudonym" => ["sometimes", "boolean"],
            "is_minor" => ["sometimes", "boolean"],
        ]);
        $this->assertCountryInput($request, $data);
        $data["submitted_by"] = $request->user()->id;
        $data["slug"] = Str::slug($data["title"])."-".Str::lower(Str::random(8));
        $data["status"] = "draft";
        $data["visibility"] = "private";
        $data["consent_status"] = "pending";
        return response()->json(Testimony::create($data), 201);
    }

    public function submit(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        abort_unless($testimony->status === "draft", 422, "Seuls les brouillons peuvent être soumis.");
        $testimony->update(["status" => "submitted", "submitted_at" => now()]);
        return $testimony->refresh();
    }

    public function recordConsent(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        $data = $request->validate([
            "consent_document_path" => ["required", "string", "max:1024"],
            "guardian_consent_path" => ["nullable", "string", "max:1024"],
        ]);
        if ($testimony->is_minor && empty($data["guardian_consent_path"])) {
            abort(422, "Le consentement du représentant légal est requis pour un mineur.");
        }
        $testimony->update([
            "consent_document_path" => $data["consent_document_path"],
            "consent_received_at" => now(),
            "guardian_consent_path" => $data["guardian_consent_path"] ?? null,
            "guardian_consent_received_at" => $testimony->is_minor ? now() : null,
            "consent_status" => "received",
        ]);
        return response()->json(["message" => "Consentement enregistré pour vérification.", "testimony" => $testimony->refresh()]);
    }

    public function review(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        $data = $request->validate([
            "decision" => ["required", Rule::in(["approved", "rejected", "needs_changes"])],
            "notes" => ["nullable", "string", "max:4000"],
            "consent_verified" => ["required", "boolean"],
        ]);
        abort_unless($testimony->status === "submitted", 422, "Le témoignage doit être soumis.");
        abort_unless($data["consent_verified"] === true, 422, "Le consentement doit être vérifié avant approbation.");
        abort_if($testimony->is_minor && (!$testimony->guardian_consent_path || !$testimony->guardian_consent_received_at), 422, "Autorisation parentale manquante.");
        $testimony->update([
            "status" => $data["decision"],
            "consent_status" => "approved",
            "approved_at" => $data["decision"] === "approved" ? now() : null,
            "approved_by" => $request->user()->id,
        ]);
        TestimonyReview::create([
            "testimony_id" => $testimony->id,
            "reviewer_id" => $request->user()->id,
            "decision" => $data["decision"],
            "notes" => $data["notes"] ?? null,
            "decided_at" => now(),
        ]);
        return $testimony->refresh();
    }

    public function publish(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        abort_unless($testimony->status === "approved" && $testimony->consent_status === "approved", 422, "Approbation et consentement requis.");
        abort_if($testimony->is_minor && !$testimony->guardian_consent_received_at, 422, "Autorisation parentale requise.");
        $testimony->update(["status" => "published", "visibility" => "public", "published_at" => now()]);
        return $testimony->refresh();
    }

    public function withdraw(Request $request, Testimony $testimony)
    {
        $this->assertRecord($request, $testimony);
        $testimony->update(["status" => "withdrawn", "visibility" => "private", "withdrawn_at" => now()]);
        $testimony->media()->update(["publicly_approved" => false]);
        return response()->json(["message" => "Témoignage retiré de la publication publique.", "testimony" => $testimony->refresh()]);
    }
}
\n\`\`\`\n### \`app/Models/NewsArticle.php\`\n\`\`\`php\n<?php
namespace App\Models;
use Illuminate\Database\Eloquent\Model;
class NewsArticle extends Model {
 protected $fillable=['country_id','author_id','title','slug','summary','body','language','status','visibility','cover_path','submitted_at','approved_at','approved_by','published_at','archived_at'];
 protected $casts=['submitted_at'=>'datetime','approved_at'=>'datetime','published_at'=>'datetime','archived_at'=>'datetime'];
 public function author(){return $this->belongsTo(User::class,'author_id');}
 public function country(){return $this->belongsTo(Country::class);}
 public function approver(){return $this->belongsTo(User::class,'approved_by');}
}\n\`\`\`\n### \`app/Models/Testimony.php\`\n\`\`\`php\n<?php
namespace App\Models;
use Illuminate\Database\Eloquent\Model;
class Testimony extends Model {
 protected $fillable=['country_id','submitted_by','title','slug','summary','story','language','category','person_display_name','use_pseudonym','is_minor','consent_status','consent_document_path','consent_received_at','guardian_consent_path','guardian_consent_received_at','status','visibility','submitted_at','approved_at','approved_by','published_at','withdrawn_at'];
 protected $casts=['use_pseudonym'=>'boolean','is_minor'=>'boolean','consent_received_at'=>'datetime','guardian_consent_received_at'=>'datetime','submitted_at'=>'datetime','approved_at'=>'datetime','published_at'=>'datetime','withdrawn_at'=>'datetime'];
 protected $hidden=['consent_document_path','guardian_consent_path'];
 public function media(){return $this->hasMany(TestimonyMedia::class);}
 public function reviews(){return $this->hasMany(TestimonyReview::class);}
 public function country(){return $this->belongsTo(Country::class);}
}\n\`\`\`\n### \`app/Models/GldEvent.php\`\n\`\`\`php\n<?php
namespace App\Models;
use Illuminate\Database\Eloquent\Model;
class GldEvent extends Model {
 protected $table='gld_events';
 protected $fillable=['country_id','created_by','title','slug','description','event_type','venue','online_url','starts_at','ends_at','timezone','status','published_at'];
 protected $casts=['starts_at'=>'datetime','ends_at'=>'datetime','published_at'=>'datetime'];
 public function creator(){return $this->belongsTo(User::class,'created_by');}
 public function country(){return $this->belongsTo(Country::class);}
}\n\`\`\`\n### \`app/Models/Mission.php\`\n\`\`\`php\n<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Mission extends Model
{
    use SoftDeletes;

    protected $fillable = [
        'reference', 'title', 'description', 'mission_type', 'status',
        'country_id', 'national_directorate_id', 'province_or_region',
        'locality', 'specific_location', 'leader_user_id',
        'planned_start_date', 'planned_end_date', 'actual_start_date',
        'actual_end_date', 'objectives', 'operational_notes', 'created_by',
    ];

    protected $casts = [
        'planned_start_date' => 'date',
        'planned_end_date' => 'date',
        'actual_start_date' => 'date',
        'actual_end_date' => 'date',
    ];

    public function country(): BelongsTo
    {
        return $this->belongsTo(Country::class);
    }

    public function directorate(): BelongsTo
    {
        return $this->belongsTo(NationalDirectorate::class, 'national_directorate_id');
    }

    public function leader(): BelongsTo
    {
        return $this->belongsTo(User::class, 'leader_user_id');
    }

    public function creator(): BelongsTo
    {
        return $this->belongsTo(User::class, 'created_by');
    }

    public function teamMembers(): HasMany
    {
        return $this->hasMany(MissionTeam::class);
    }

    public function activities(): HasMany
    {
        return $this->hasMany(MissionActivity::class);
    }

    public function reports(): HasMany
    {
        return $this->hasMany(MissionReport::class);
    }

    public function needs(): HasMany
    {
        return $this->hasMany(MissionNeed::class);
    }
}
\n\`\`\`\n### \`app/Models/GalleryItem.php\`\n\`\`\`php\n<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class GalleryItem extends Model
{
    protected $fillable = [
        'created_by', 'country_id', 'title', 'slug', 'activity_type', 'country_name', 'location_name',
        'activity_date', 'description', 'cover_url', 'media', 'results_summary',
        'results_status', 'results_verified_by', 'results_verified_at', 'status', 'submitted_at', 'published_at', 'archived_at',
    ];

    protected $casts = [
        'activity_date' => 'date',
        'media' => 'array',
        'submitted_at' => 'datetime',
        'published_at' => 'datetime',
        'results_verified_at' => 'datetime',
        'archived_at' => 'datetime',
    ];

    public function resultsVerifier()
    {
        return $this->belongsTo(User::class, 'results_verified_by');
    }

    public function creator()
    {
        return $this->belongsTo(User::class, 'created_by');
    }
}
\n\`\`\`\n### \`app/Models/YouthActivity.php\`\n\`\`\`php\n<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class YouthActivity extends Model
{
    protected $fillable = [
        'created_by', 'country_id', 'title', 'activity_type', 'country_name', 'location_name',
        'starts_on', 'ends_on', 'operational_description', 'minors_expected', 'status',
        'participants_total', 'participant_age_bands', 'activity_report',
        'submitted_at', 'approved_by', 'approved_at', 'completed_at',
    ];

    protected $casts = [
        'starts_on' => 'date', 'ends_on' => 'date',
        'participant_age_bands' => 'array', 'submitted_at' => 'datetime',
        'approved_at' => 'datetime', 'completed_at' => 'datetime',
    ];

    public function safeguards()
    {
        return $this->hasOne(YouthActivitySafeguard::class);
    }

    public function creator()
    {
        return $this->belongsTo(User::class, 'created_by');
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Admin/GldEventController.php\`\n\`\`\`php\n<?php
namespace App\Http\Controllers\Api\V1\Admin;
use App\Http\Controllers\Api\V1\Concerns\EnforcesTerritorialAccess;
use App\Http\Controllers\Controller;
use App\Models\GldEvent;
use Illuminate\Http\Request;
use Illuminate\Support\Str;
class GldEventController extends Controller {
    use EnforcesTerritorialAccess;
 public function index(Request $r){return $this->scoped(GldEvent::query(), $r)->when($r->filled('status'),fn($q)=>$q->where('status',$r->input('status')))->when($r->filled('country_id'),fn($q)=>$q->where('country_id',$r->integer('country_id')))->orderBy('starts_at')->paginate(20);}
 public function store(Request $r){$d=$r->validate(['country_id'=>['nullable','exists:countries,id'],'title'=>['required','string','max:255'],'description'=>['nullable','string'],'event_type'=>['required','string','max:40'],'venue'=>['nullable','string','max:255'],'online_url'=>['nullable','url','max:2048'],'starts_at'=>['required','date'],'ends_at'=>['nullable','date','after:starts_at'],'timezone'=>['nullable','timezone']]);$this->assertCountryInput($r,$d);$d['created_by']=$r->user()->id;$d['slug']=Str::slug($d['title']).'-'.Str::lower(Str::random(8));$d['status']='draft';return response()->json(GldEvent::create($d),201);}
 public function update(Request $r,GldEvent $event){$this->assertRecord($r,$event);abort_unless($event->status==='draft',422);$d=$r->validate(['title'=>['sometimes','required','string','max:255'],'description'=>['nullable','string'],'event_type'=>['sometimes','required','string','max:40'],'venue'=>['nullable','string','max:255'],'online_url'=>['nullable','url','max:2048'],'starts_at'=>['sometimes','required','date'],'ends_at'=>['nullable','date'],'timezone'=>['nullable','timezone']]);$event->update($d);return $event->refresh();}
 public function publish(Request $r,GldEvent $event){$this->assertRecord($r,$event);abort_unless($event->status==='draft',422);$event->update(['status'=>'published','published_at'=>now()]);return $event->refresh();}
 public function cancel(Request $r,GldEvent $event){$this->assertRecord($r,$event);abort_unless(in_array($event->status,['draft','published'],true),422);$event->update(['status'=>'cancelled']);return $event->refresh();}
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/MissionController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\Mission;
use Illuminate\Http\JsonResponse;

class MissionController extends Controller
{
    private const PUBLIC_STATUSES = ['approved', 'in_progress', 'completed'];

    public function index(): JsonResponse
    {
        $missions = Mission::query()
            ->with('country:id,name')
            ->whereIn('status', self::PUBLIC_STATUSES)
            ->latest()
            ->limit(50)
            ->get()
            ->map(fn (Mission $mission) => $this->publicData($mission));

        return response()->json(['data' => $missions]);
    }

    public function show(string $mission): JsonResponse
    {
        $record = Mission::query()
            ->with('country:id,name')
            ->whereIn('status', self::PUBLIC_STATUSES)
            ->where(fn ($query) => $query->whereKey($mission)->orWhere('reference', $mission))
            ->firstOrFail();

        return response()->json(['data' => $this->publicData($record)]);
    }

    private function publicData(Mission $mission): array
    {
        return [
            'id' => $mission->id,
            'reference' => $mission->reference,
            'title' => $mission->title,
            'description' => $mission->description,
            'mission_type' => $mission->mission_type,
            'status' => $mission->status,
            'country_name' => $mission->country?->name,
            'province_or_region' => $mission->province_or_region,
            'locality' => $mission->locality,
            'planned_start_date' => $mission->planned_start_date?->toDateString(),
            'planned_end_date' => $mission->planned_end_date?->toDateString(),
            'actual_start_date' => $mission->actual_start_date?->toDateString(),
            'actual_end_date' => $mission->actual_end_date?->toDateString(),
        ];
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/GalleryController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\GalleryItem;
use Illuminate\Http\Request;

class GalleryController extends Controller
{
    public function index(Request $request)
    {
        return GalleryItem::query()
            ->where('status', 'published')
            ->when($request->filled('country'), fn ($query) => $query->where('country_name', (string) $request->input('country')))
            ->when($request->filled('type'), fn ($query) => $query->where('activity_type', (string) $request->input('type')))
            ->orderByDesc('activity_date')
            ->orderByDesc('published_at')
            ->paginate(12, [
                'id', 'title', 'slug', 'activity_type', 'country_name', 'location_name',
                'activity_date', 'description', 'cover_url', 'media', 'results_summary',
                'results_status', 'published_at',
            ])->through(function ($item) {
                if ($item->results_status !== 'verified') {
                    $item->results_summary = null;
                }
                return $item;
            });
    }

    public function show(string $slug)
    {
        $item = GalleryItem::query()
            ->where('slug', $slug)
            ->where('status', 'published')
            ->firstOrFail([
                'id', 'title', 'slug', 'activity_type', 'country_name', 'location_name',
                'activity_date', 'description', 'cover_url', 'media', 'results_summary',
                'results_status', 'published_at',
            ]);

        if ($item->results_status !== 'verified') {
            $item->results_summary = null;
        }

        return $item;
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/YouthActivityController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\YouthActivity;
use Illuminate\Http\Request;

class YouthActivityController extends Controller
{
    public function index(Request $request)
    {
        return YouthActivity::query()
            ->whereIn('status', ['approved', 'completed'])
            ->when($request->filled('country'), fn ($q) => $q->where('country_name', $request->string('country')))
            ->when($request->filled('activity_type'), fn ($q) => $q->where('activity_type', $request->string('activity_type')))
            ->orderByDesc('starts_on')
            ->paginate(12, ['id', 'title', 'activity_type', 'country_name', 'location_name', 'starts_on', 'ends_on', 'operational_description', 'status']);
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/TestimonyController.php\`\n\`\`\`php\n<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\Testimony;
use Illuminate\Http\Request;

class TestimonyController extends Controller
{
    private function publicQuery()
    {
        return Testimony::query()
            ->where("status", "published")
            ->where("visibility", "public")
            ->where("consent_status", "approved")
            ->where(fn ($q) => $q->where("is_minor", false)->orWhereNotNull("guardian_consent_received_at"));
    }

    public function index(Request $request)
    {
        return $this->publicQuery()
            ->with(["media" => fn ($q) => $q->where("publicly_approved", true)->select(["id", "testimony_id", "media_type", "caption", "language"])])
            ->when($request->filled("language"), fn ($q) => $q->where("language", $request->input("language")))
            ->when($request->filled("country_id"), fn ($q) => $q->where("country_id", $request->integer("country_id")))
            ->latest("published_at")
            ->paginate(12, ["id", "title", "slug", "summary", "language", "category", "person_display_name", "use_pseudonym", "published_at"]);
    }

    public function show(string $slug)
    {
        return $this->publicQuery()
            ->with(["media" => fn ($q) => $q->where("publicly_approved", true)->select(["id", "testimony_id", "media_type", "caption", "language"])])
            ->where("slug", $slug)
            ->firstOrFail(["id", "title", "slug", "summary", "story", "language", "category", "person_display_name", "use_pseudonym", "published_at"]);
    }
}
\n\`\`\`\n### \`app/Http/Controllers/Api/V1/Public/NewsController.php\`\n\`\`\`php\n<?php
namespace App\Http\Controllers\Api\V1\Public;
use App\Http\Controllers\Controller;
use App\Models\NewsArticle;
use Illuminate\Http\Request;
class NewsController extends Controller {
 public function index(Request $r){return NewsArticle::query()->where('status','published')->where('visibility','public')->when($r->filled('language'),fn($q)=>$q->where('language',$r->input('language')))->when($r->filled('country_id'),fn($q)=>$q->where('country_id',$r->integer('country_id')))->latest('published_at')->paginate(12,['id','title','slug','summary','language','cover_path','published_at']);}
 public function show(string $slug){return NewsArticle::where('slug',$slug)->where('status','published')->where('visibility','public')->firstOrFail(['id','title','slug','summary','body','language','cover_path','published_at']);}
}
\n\`\`\`\n### \`database/migrations/2026_01_01_000038_create_events_table.php\`\n\`\`\`php\n<?php
use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;
return new class extends Migration {
 public function up(): void { Schema::create('gld_events', function(Blueprint $t) {
  $t->id(); $t->foreignId('country_id')->nullable()->constrained()->nullOnDelete();
  $t->foreignId('created_by')->constrained('users')->restrictOnDelete();
  $t->string('title'); $t->string('slug')->unique(); $t->text('description')->nullable();
  $t->string('event_type',40)->default('general'); $t->string('venue')->nullable();
  $t->string('online_url')->nullable(); $t->timestamp('starts_at'); $t->timestamp('ends_at')->nullable();
  $t->string('timezone',64)->nullable(); $t->string('status',24)->default('draft');
  $t->timestamp('published_at')->nullable(); $t->timestamps(); $t->index(['country_id','status','starts_at']);
 }); }
 public function down(): void { Schema::dropIfExists('gld_events'); }
};\n\`\`\`\n### \`database/migrations/2026_01_01_000008_create_missions_table.php\`\n\`\`\`php\n<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up(): void
    {
        Schema::create('missions', function (Blueprint $table) {
            $table->id();
            $table->string('reference')->unique();
            $table->string('title');
            $table->text('description')->nullable();
            $table->string('mission_type')->default('evangelization');
            $table->string('status')->default('draft');
            $table->foreignId('country_id')->nullable()->constrained()->restrictOnDelete();
            $table->foreignId('national_directorate_id')->nullable()
                ->constrained('national_directorates')->nullOnDelete();
            $table->string('province_or_region')->nullable();
            $table->string('locality')->nullable();
            $table->string('specific_location')->nullable();
            $table->foreignId('leader_user_id')->nullable()->constrained('users')->nullOnDelete();
            $table->date('planned_start_date')->nullable();
            $table->date('planned_end_date')->nullable();
            $table->date('actual_start_date')->nullable();
            $table->date('actual_end_date')->nullable();
            $table->text('objectives')->nullable();
            $table->text('operational_notes')->nullable();
            $table->foreignId('created_by')->nullable()->constrained('users')->nullOnDelete();
            $table->timestamps();
            $table->softDeletes();

            $table->index(['country_id', 'status']);
            $table->index(['leader_user_id', 'status']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('missions');
    }
};
\n\`\`\`\n### \`database/migrations/2026_01_01_000053_create_gallery_items_table.php\`\n\`\`\`php\n<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up(): void
    {
        Schema::create('gallery_items', function (Blueprint $table) {
            $table->id();
            $table->foreignId('created_by')->constrained('users')->restrictOnDelete();
            $table->string('title', 255);
            $table->string('slug')->unique();
            $table->string('activity_type', 80);
            $table->string('country_name', 120);
            $table->string('location_name', 180)->nullable();
            $table->date('activity_date')->nullable();
            $table->text('description');
            $table->string('cover_url', 2048)->nullable();
            $table->json('media')->nullable();
            $table->text('results_summary')->nullable();
            $table->string('results_status', 24)->default('pending');
            $table->foreignId('results_verified_by')->nullable()->constrained('users')->nullOnDelete();
            $table->timestamp('results_verified_at')->nullable();
            $table->string('status', 24)->default('draft');
            $table->timestamp('submitted_at')->nullable();
            $table->timestamp('published_at')->nullable();
            $table->timestamp('archived_at')->nullable();
            $table->timestamps();
            $table->index(['status', 'country_name', 'activity_date']);
            $table->index(['activity_type', 'status']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('gallery_items');
    }
};
\n\`\`\`\n### \`database/migrations/2026_01_01_000054_create_youth_activity_tables.php\`\n\`\`\`php\n<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up(): void
    {
        Schema::create('youth_activities', function (Blueprint $table) {
            $table->id();
            $table->foreignId('created_by')->constrained('users')->restrictOnDelete();
            $table->string('title', 255);
            $table->string('activity_type', 40); // youth_crusade, school_visit, workshop, training, other
            $table->string('country_name', 120);
            $table->string('location_name', 180)->nullable();
            $table->date('starts_on')->nullable();
            $table->date('ends_on')->nullable();
            $table->text('operational_description');
            $table->boolean('minors_expected')->default(true);
            $table->string('status', 24)->default('draft'); // draft, submitted, approved, completed, cancelled
            $table->unsignedInteger('participants_total')->nullable();
            $table->json('participant_age_bands')->nullable(); // aggregate counts only; never names of minors
            $table->text('activity_report')->nullable();
            $table->timestamp('submitted_at')->nullable();
            $table->foreignId('approved_by')->nullable()->constrained('users')->nullOnDelete();
            $table->timestamp('approved_at')->nullable();
            $table->timestamp('completed_at')->nullable();
            $table->timestamps();
            $table->index(['status', 'country_name', 'starts_on']);
            $table->index(['activity_type', 'status']);
        });

        Schema::create('youth_activity_safeguards', function (Blueprint $table) {
            $table->id();
            $table->foreignId('youth_activity_id')->unique()->constrained('youth_activities')->cascadeOnDelete();
            $table->string('responsible_adult', 180)->nullable();
            $table->string('safeguarding_lead', 180)->nullable();
            $table->string('school_authorization', 24)->default('not_applicable'); // pending, obtained, refused, not_applicable
            $table->string('guardian_consent_process', 24)->default('required'); // required, completed, not_applicable
            $table->string('photo_video_consent', 24)->default('not_collected'); // not_collected, partial, obtained, not_applicable
            $table->boolean('risk_assessment_completed')->default(false);
            $table->boolean('safe_transport_arranged')->default(false);
            $table->boolean('supervision_plan_confirmed')->default(false);
            $table->text('private_safeguarding_notes')->nullable();
            $table->foreignId('reviewed_by')->nullable()->constrained('users')->nullOnDelete();
            $table->timestamp('reviewed_at')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('youth_activity_safeguards');
        Schema::dropIfExists('youth_activities');
    }
};
\n\`\`\`\n### \`database/migrations/2026_01_01_000040_create_testimonies_table.php\`\n\`\`\`php\n<?php
use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;
return new class extends Migration {
 public function up(): void { Schema::create('testimonies', function(Blueprint $t) {
  $t->id(); $t->foreignId('country_id')->nullable()->constrained()->nullOnDelete();
  $t->foreignId('submitted_by')->constrained('users')->restrictOnDelete();
  $t->string('title'); $t->string('slug')->unique(); $t->text('summary')->nullable(); $t->longText('story');
  $t->string('language',10)->default('fr'); $t->string('category',40)->default('general');
  $t->string('person_display_name')->nullable(); $t->boolean('use_pseudonym')->default(true);
  $t->boolean('is_minor')->default(false); $t->string('consent_status',24)->default('pending');
  $t->string('consent_document_path')->nullable(); $t->timestamp('consent_received_at')->nullable();
  $t->string('guardian_consent_path')->nullable(); $t->timestamp('guardian_consent_received_at')->nullable();
  $t->string('status',24)->default('draft'); $t->string('visibility',20)->default('private');
  $t->timestamp('submitted_at')->nullable(); $t->timestamp('approved_at')->nullable();
  $t->foreignId('approved_by')->nullable()->constrained('users')->nullOnDelete();
  $t->timestamp('published_at')->nullable(); $t->timestamp('withdrawn_at')->nullable();
  $t->timestamps(); $t->index(['country_id','status','visibility']);
 }); }
 public function down(): void { Schema::dropIfExists('testimonies'); }
};\n\`\`\`\n### \`app/Models/Mission.php\`\n\`\`\`php\n<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Mission extends Model
{
    use SoftDeletes;

    protected $fillable = [
        'reference', 'title', 'description', 'mission_type', 'status',
        'country_id', 'national_directorate_id', 'province_or_region',
        'locality', 'specific_location', 'leader_user_id',
        'planned_start_date', 'planned_end_date', 'actual_start_date',
        'actual_end_date', 'objectives', 'operational_notes', 'created_by',
    ];

    protected $casts = [
        'planned_start_date' => 'date',
        'planned_end_date' => 'date',
        'actual_start_date' => 'date',
        'actual_end_date' => 'date',
    ];

    public function country(): BelongsTo
    {
        return $this->belongsTo(Country::class);
    }

    public function directorate(): BelongsTo
    {
        return $this->belongsTo(NationalDirectorate::class, 'national_directorate_id');
    }

    public function leader(): BelongsTo
    {
        return $this->belongsTo(User::class, 'leader_user_id');
    }

    public function creator(): BelongsTo
    {
        return $this->belongsTo(User::class, 'created_by');
    }

    public function teamMembers(): HasMany
    {
        return $this->hasMany(MissionTeam::class);
    }

    public function activities(): HasMany
    {
        return $this->hasMany(MissionActivity::class);
    }

    public function reports(): HasMany
    {
        return $this->hasMany(MissionReport::class);
    }

    public function needs(): HasMany
    {
        return $this->hasMany(MissionNeed::class);
    }
}
\n\`\`\`\n### \`app/Models/GalleryItem.php\`\n\`\`\`php\n<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class GalleryItem extends Model
{
    protected $fillable = [
        'created_by', 'country_id', 'title', 'slug', 'activity_type', 'country_name', 'location_name',
        'activity_date', 'description', 'cover_url', 'media', 'results_summary',
        'results_status', 'results_verified_by', 'results_verified_at', 'status', 'submitted_at', 'published_at', 'archived_at',
    ];

    protected $casts = [
        'activity_date' => 'date',
        'media' => 'array',
        'submitted_at' => 'datetime',
        'published_at' => 'datetime',
        'results_verified_at' => 'datetime',
        'archived_at' => 'datetime',
    ];

    public function resultsVerifier()
    {
        return $this->belongsTo(User::class, 'results_verified_by');
    }

    public function creator()
    {
        return $this->belongsTo(User::class, 'created_by');
    }
}
\n\`\`\`\n### \`app/Models/GldEvent.php\`\n\`\`\`php\n<?php
namespace App\Models;
use Illuminate\Database\Eloquent\Model;
class GldEvent extends Model {
 protected $table='gld_events';
 protected $fillable=['country_id','created_by','title','slug','description','event_type','venue','online_url','starts_at','ends_at','timezone','status','published_at'];
 protected $casts=['starts_at'=>'datetime','ends_at'=>'datetime','published_at'=>'datetime'];
 public function creator(){return $this->belongsTo(User::class,'created_by');}
 public function country(){return $this->belongsTo(Country::class);}
}\n\`\`\`\n