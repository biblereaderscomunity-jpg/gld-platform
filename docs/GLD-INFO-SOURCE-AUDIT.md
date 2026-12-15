# GLD INFO — audit des sources réelles

Généré automatiquement depuis l’archive originale, sans la modifier.

## Routes API — communication, actualités, témoignages, événements, galerie, missions

- `routes/api.php:6` — `use App\Http\Controllers\Api\V1\Youth\YouthActivityController as AdminYouthActivityController;`
- `routes/api.php:7` — `use App\Http\Controllers\Api\V1\Public\YouthActivityController as PublicYouthActivityController;`
- `routes/api.php:8` — `use App\Http\Controllers\Api\V1\Public\GalleryController as PublicGalleryController;`
- `routes/api.php:9` — `use App\Http\Controllers\Api\V1\Gallery\GalleryManagementController;`
- `routes/api.php:10` — `use App\Http\Controllers\Api\V1\Admin\NewsArticleController;`
- `routes/api.php:11` — `use App\Http\Controllers\Api\V1\Admin\GldEventController;`
- `routes/api.php:12` — `use App\Http\Controllers\Api\V1\Public\NewsController;`
- `routes/api.php:13` — `use App\Http\Controllers\Api\V1\Public\MissionController as PublicMissionController;`
- `routes/api.php:14` — `use App\Http\Controllers\Api\V1\Public\ProjectController as PublicProjectController;`
- `routes/api.php:15` — `use App\Http\Controllers\Api\V1\Public\CourseController as PublicCourseController;`
- `routes/api.php:17` — `use App\Http\Controllers\Api\V1\Public\ContactRequestController as PublicContactRequestController;`
- `routes/api.php:19` — `use App\Http\Controllers\Api\V1\Public\DigitalApplicationController as PublicDigitalApplicationController;`
- `routes/api.php:22` — `use App\Http\Controllers\Api\V1\Public\PublicSettingsController;`
- `routes/api.php:23` — `use App\Http\Controllers\Api\V1\Admin\TestimonyController as AdminTestimonyController;`
- `routes/api.php:24` — `use App\Http\Controllers\Api\V1\Public\TestimonyController as PublicTestimonyController;`
- `routes/api.php:32` — `use App\Http\Controllers\Api\V1\MissionActivityController;`
- `routes/api.php:33` — `use App\Http\Controllers\Api\V1\MissionController;`
- `routes/api.php:34` — `use App\Http\Controllers\Api\V1\MissionNeedController;`
- `routes/api.php:35` — `use App\Http\Controllers\Api\V1\MissionReportController;`
- `routes/api.php:36` — `use App\Http\Controllers\Api\V1\MissionTeamController;`
- `routes/api.php:46` — `use App\Http\Controllers\Api\V1\Resources\PublicResourceController;`
- `routes/api.php:47` — `use App\Http\Controllers\Api\V1\Resources\ResourceCategoryController;`
- `routes/api.php:48` — `use App\Http\Controllers\Api\V1\Resources\ResourceController;`
- `routes/api.php:49` — `use App\Http\Controllers\Api\V1\Resources\ResourceTranslationController;`
- `routes/api.php:62` — `Route::get('/resources/categories', [PublicResourceController::class, 'categories']);`
- `routes/api.php:63` — `Route::get('/resources', [PublicResourceController::class, 'index']);`
- `routes/api.php:64` — `Route::get('/resources/{slug}', [PublicResourceController::class, 'show']);`
- `routes/api.php:67` — `// Communication, contact, applications and public configuration.`
- `routes/api.php:68` — `Route::get('/public/missions', [PublicMissionController::class, 'index']);`
- `routes/api.php:69` — `Route::get('/public/missions/{mission}', [PublicMissionController::class, 'show']);`
- `routes/api.php:70` — `Route::get('/public/projects', [PublicProjectController::class, 'index']);`
- `routes/api.php:71` — `Route::get('/public/projects/{project}', [PublicProjectController::class, 'show']);`
- `routes/api.php:72` — `Route::get('/public/courses', [PublicCourseController::class, 'index']);`
- `routes/api.php:73` — `Route::get('/public/courses/{course}', [PublicCourseController::class, 'show']);`
- `routes/api.php:74` — `Route::get('/public/news', [NewsController::class, 'index']);`
- `routes/api.php:75` — `Route::get('/public/news/{slug}', [NewsController::class, 'show']);`
- `routes/api.php:76` — `Route::post('/public/contact-requests', [PublicContactRequestController::class, 'store'])`
- `routes/api.php:78` — `Route::get('/public/contact-requests/{contactRequest}/messages', [PublicContactRequestController::class, 'messages'])`
- `routes/api.php:80` — `Route::post('/public/contact-requests/{contactRequest}/messages', [PublicContactRequestController::class, 'addMessage'])`
- `routes/api.php:82` — `Route::get('/public/applications', [PublicDigitalApplicationController::class, 'index']);`
- `routes/api.php:83` — `Route::get('/public/applications/{slug}', [PublicDigitalApplicationController::class, 'show']);`
- `routes/api.php:84` — `Route::get('/public/settings', [PublicSettingsController::class, 'index']);`
- `routes/api.php:85` — `Route::get('/public/gallery', [PublicGalleryController::class, 'index']);`
- `routes/api.php:86` — `Route::get('/public/gallery/{slug}', [PublicGalleryController::class, 'show']);`
- `routes/api.php:87` — `Route::get('/public/youth-activities', [PublicYouthActivityController::class, 'index']);`
- `routes/api.php:88` — `Route::get('/public/testimonies', [PublicTestimonyController::class, 'index']);`
- `routes/api.php:89` — `Route::get('/public/testimonies/{slug}', [PublicTestimonyController::class, 'show']);`
- `routes/api.php:114` — `Route::apiResource('countries', CountryController::class)->only(['index', 'store', 'show', 'update', 'destroy']);`
- `routes/api.php:115` — `Route::apiResource('national-directorates', NationalDirectorateController::class)->only(['index', 'store', 'update', 'destroy']);`
- `routes/api.php:116` — `Route::apiResource('units', OrganizationalUnitController::class)->only(['index', 'store', 'show', 'update', 'destroy']);`
- `routes/api.php:119` — `Route::middleware('can:manage-missions')->prefix('admin/missions')->group(function () {`
- `routes/api.php:120` — `Route::get('/', [MissionController::class, 'index']);`
- `routes/api.php:121` — `Route::post('/', [MissionController::class, 'store']);`
- `routes/api.php:122` — `Route::get('/{mission}', [MissionController::class, 'show']);`
- `routes/api.php:123` — `Route::patch('/{mission}', [MissionController::class, 'update']);`
- `routes/api.php:124` — `Route::post('/{mission}/archive', [MissionController::class, 'archive']);`
- `routes/api.php:125` — `Route::post('/{mission}/team', [MissionTeamController::class, 'store']);`
- `routes/api.php:126` — `Route::patch('/team/{member}', [MissionTeamController::class, 'update']);`
- `routes/api.php:127` — `Route::post('/{mission}/activities', [MissionActivityController::class, 'store']);`
- `routes/api.php:128` — `Route::patch('/{mission}/activities/{activity}', [MissionActivityController::class, 'update']);`
- `routes/api.php:129` — `Route::post('/{mission}/reports', [MissionReportController::class, 'store']);`
- `routes/api.php:130` — `Route::post('/{mission}/needs', [MissionNeedController::class, 'store']);`
- `routes/api.php:133` — `Route::post('/admin/mission-reports/{report}/review', [MissionReportController::class, 'review'])`
- `routes/api.php:134` — `->middleware('can:review-mission-reports');`
- `routes/api.php:173` — `Route::middleware('can:manage-youth-activities')->prefix('admin/youth-activities')->group(function () {`
- `routes/api.php:174` — `Route::get('/', [AdminYouthActivityController::class, 'index']);`
- `routes/api.php:175` — `Route::post('/', [AdminYouthActivityController::class, 'store']);`
- `routes/api.php:176` — `Route::patch('/{activity}', [AdminYouthActivityController::class, 'update']);`
- `routes/api.php:177` — `Route::patch('/{activity}/safeguards', [AdminYouthActivityController::class, 'updateSafeguards']);`
- `routes/api.php:178` — `Route::post('/{activity}/submit', [AdminYouthActivityController::class, 'submit']);`
- `routes/api.php:179` — `Route::post('/{activity}/attendance', [AdminYouthActivityController::class, 'recordAttendance']);`
- `routes/api.php:180` — `Route::post('/{activity}/complete', [AdminYouthActivityController::class, 'complete']);`
- `routes/api.php:182` — `Route::post('/admin/youth-activities/{activity}/approve', [AdminYouthActivityController::class, 'approve'])`
- `routes/api.php:183` — `->middleware(['can:manage-youth-activities', 'can:approve-youth-activities']);`
- `routes/api.php:203` — `Route::middleware('can:manage-resources')->prefix('admin/resources')->group(function () {`
- `routes/api.php:204` — `Route::get('/categories', [ResourceCategoryController::class, 'index']);`
- `routes/api.php:205` — `Route::post('/categories', [ResourceCategoryController::class, 'store']);`
- `routes/api.php:206` — `Route::patch('/categories/{category}', [ResourceCategoryController::class, 'update']);`
- `routes/api.php:207` — `Route::get('/', [ResourceController::class, 'index']);`
- `routes/api.php:208` — `Route::post('/', [ResourceController::class, 'store']);`
- `routes/api.php:209` — `Route::get('/{resource}', [ResourceController::class, 'show']);`
- `routes/api.php:210` — `Route::patch('/{resource}', [ResourceController::class, 'update']);`
- `routes/api.php:211` — `Route::post('/{resource}/submit', [ResourceController::class, 'submit']);`
- `routes/api.php:212` — `Route::post('/{resource}/translations', [ResourceTranslationController::class, 'store']);`
- `routes/api.php:215` — `Route::post('/admin/resources/{resource}/review', [ResourceController::class, 'review'])`
- `routes/api.php:216` — `->middleware('can:review-resources');`
- `routes/api.php:219` — `Route::get('/gallery', [GalleryManagementController::class, 'index']);`
- `routes/api.php:220` — `Route::post('/gallery', [GalleryManagementController::class, 'store']);`
- `routes/api.php:221` — `Route::patch('/gallery/{item}', [GalleryManagementController::class, 'update']);`
- `routes/api.php:222` — `Route::post('/gallery/{item}/submit', [GalleryManagementController::class, 'submit']);`
- `routes/api.php:223` — `Route::post('/gallery/{item}/publish', [GalleryManagementController::class, 'publish']);`
- `routes/api.php:224` — `Route::post('/gallery/{item}/archive', [GalleryManagementController::class, 'archive']);`
- `routes/api.php:225` — `Route::apiResource('news', NewsArticleController::class)->only(['index', 'store', 'update']);`
- `routes/api.php:226` — `Route::post('/news/{article}/submit', [NewsArticleController::class, 'submit']);`
- `routes/api.php:227` — `Route::post('/news/{article}/publish', [NewsArticleController::class, 'publish']);`
- `routes/api.php:228` — `Route::post('/news/{article}/archive', [NewsArticleController::class, 'archive']);`
- `routes/api.php:229` — `Route::apiResource('events', GldEventController::class)->only(['index', 'store', 'update']);`
- `routes/api.php:230` — `Route::post('/events/{event}/publish', [GldEventController::class, 'publish']);`
- `routes/api.php:231` — `Route::post('/events/{event}/cancel', [GldEventController::class, 'cancel']);`
- `routes/api.php:233` — `Route::post('/admin/news/{article}/review', [NewsArticleController::class, 'review'])`
- `routes/api.php:236` — `// Testimonies: private by default; separate review permission.`
- `routes/api.php:237` — `Route::middleware(['can:manage-testimonies'])->prefix('admin')->group(function () {`
- `routes/api.php:238` — `Route::get('/testimonies', [AdminTestimonyController::class, 'index']);`
- `routes/api.php:239` — `Route::post('/testimonies', [AdminTestimonyController::class, 'store']);`
- `routes/api.php:240` — `Route::post('/testimonies/{testimony}/submit', [AdminTestimonyController::class, 'submit']);`
- `routes/api.php:241` — `Route::post('/testimonies/{testimony}/consent', [AdminTestimonyController::class, 'recordConsent']);`
- `routes/api.php:242` — `Route::post('/testimonies/{testimony}/withdraw', [AdminTestimonyController::class, 'withdraw']);`
- `routes/api.php:243` — `Route::post('/testimonies/{testimony}/publish', [AdminTestimonyController::class, 'publish']);`
- `routes/api.php:245` — `Route::post('/admin/testimonies/{testimony}/review', [AdminTestimonyController::class, 'review'])`
- `routes/api.php:246` — `->middleware('can:review-testimonies');`
- `routes/api.php:275` — `Route::get('/permissions', [UserManagementController::class, 'permissions']);`
- `routes/api.php:276` — `Route::put('/roles/{role}/permissions', [UserManagementController::class, 'updateRolePermissions']);`
- `routes/api.php:280` — `Route::get('/users/{user}/account-events', [UserManagementController::class, 'events']);`
- `routes/api.php:286` — `Route::get('/system-audit-events', [SystemSettingsController::class, 'auditEvents']);`

## Fichiers sources correspondants

- `app/Http/Controllers/Api/V1/Admin/GldEventController.php`
- `app/Http/Controllers/Api/V1/Admin/NewsArticleController.php`
- `app/Http/Controllers/Api/V1/Admin/TestimonyController.php`
- `app/Http/Controllers/Api/V1/Gallery/GalleryManagementController.php`
- `app/Http/Controllers/Api/V1/MissionActivityController.php`
- `app/Http/Controllers/Api/V1/MissionController.php`
- `app/Http/Controllers/Api/V1/MissionNeedController.php`
- `app/Http/Controllers/Api/V1/MissionReportController.php`
- `app/Http/Controllers/Api/V1/MissionTeamController.php`
- `app/Http/Controllers/Api/V1/Public/ContactRequestController.php`
- `app/Http/Controllers/Api/V1/Public/CourseController.php`
- `app/Http/Controllers/Api/V1/Public/DigitalApplicationController.php`
- `app/Http/Controllers/Api/V1/Public/GalleryController.php`
- `app/Http/Controllers/Api/V1/Public/MissionController.php`
- `app/Http/Controllers/Api/V1/Public/NewsController.php`
- `app/Http/Controllers/Api/V1/Public/ProjectController.php`
- `app/Http/Controllers/Api/V1/Public/PublicSettingsController.php`
- `app/Http/Controllers/Api/V1/Public/TestimonyController.php`
- `app/Http/Controllers/Api/V1/Public/YouthActivityController.php`
- `app/Http/Controllers/Api/V1/Resources/PublicResourceController.php`
- `app/Http/Controllers/Api/V1/Resources/ResourceCategoryController.php`
- `app/Http/Controllers/Api/V1/Resources/ResourceController.php`
- `app/Http/Controllers/Api/V1/Resources/ResourceTranslationController.php`
- `app/Http/Controllers/Api/V1/Youth/YouthActivityController.php`
- `app/Models/GalleryItem.php`
- `app/Models/GldEvent.php`
- `app/Models/Mission.php`
- `app/Models/MissionActivity.php`
- `app/Models/MissionNeed.php`
- `app/Models/MissionReport.php`
- `app/Models/MissionTeam.php`
- `app/Models/NewsArticle.php`
- `app/Models/Permission.php`
- `app/Models/Resource.php`
- `app/Models/ResourceCategory.php`
- `app/Models/ResourceFile.php`
- `app/Models/ResourceTranslation.php`
- `app/Models/SystemAuditEvent.php`
- `app/Models/Testimony.php`
- `app/Models/TestimonyMedia.php`
- `app/Models/TestimonyReview.php`
- `app/Models/UserAccountEvent.php`
- `app/Models/YouthActivity.php`
- `app/Models/YouthActivitySafeguard.php`
- `database/migrations/2026_01_01_000005_create_roles_and_permissions_tables.php`
- `database/migrations/2026_01_01_000008_create_missions_table.php`
- `database/migrations/2026_01_01_000009_create_mission_teams_table.php`
- `database/migrations/2026_01_01_000010_create_mission_activities_table.php`
- `database/migrations/2026_01_01_000011_create_mission_reports_table.php`
- `database/migrations/2026_01_01_000012_create_mission_needs_table.php`
- `database/migrations/2026_01_01_000033_create_resource_categories_table.php`
- `database/migrations/2026_01_01_000034_create_resources_table.php`
- `database/migrations/2026_01_01_000035_create_resource_translations_table.php`
- `database/migrations/2026_01_01_000036_create_resource_files_table.php`
- `database/migrations/2026_01_01_000037_create_news_articles_table.php`
- `database/migrations/2026_01_01_000038_create_events_table.php`
- `database/migrations/2026_01_01_000040_create_testimonies_table.php`
- `database/migrations/2026_01_01_000041_create_testimony_media_table.php`
- `database/migrations/2026_01_01_000042_create_testimony_reviews_table.php`
- `database/migrations/2026_01_01_000053_create_gallery_items_table.php`
- `database/migrations/2026_01_01_000054_create_youth_activity_tables.php`
- `database/migrations/2026_01_01_000071_create_user_account_events_table.php`
- `database/migrations/2026_01_01_000081_create_system_audit_events_table.php`
- `database/migrations/2026_12_07_000003_add_country_scope_to_gallery_and_youth_activities.php`

## Méthodes de contrôleurs et références aux statuts de publication

### `app/Http/Controllers/Api/V1/Admin/GldEventController.php`
- Méthodes : index, store, update, publish, cancel
- Statuts littéraux : 'draft', 'published'
### `app/Http/Controllers/Api/V1/Admin/NewsArticleController.php`
- Méthodes : index, store, update, submit, review, publish, archive
- Statuts littéraux : 'approved', 'archived', 'draft', 'published', 'submitted'
### `app/Http/Controllers/Api/V1/Admin/TestimonyController.php`
- Méthodes : index, store, submit, recordConsent, review, publish, withdraw
- Statuts littéraux : "approved", "draft", "published", "submitted"
### `app/Http/Controllers/Api/V1/Gallery/GalleryManagementController.php`
- Méthodes : index, store, update, submit, publish, archive, validated, applyCountry
- Statuts littéraux : 'archived', 'draft', 'published', 'submitted'
### `app/Http/Controllers/Api/V1/MissionActivityController.php`
- Méthodes : store, update
- Statuts littéraux : aucun détecté
### `app/Http/Controllers/Api/V1/MissionController.php`
- Méthodes : index, store, show, update, archive, rules
- Statuts littéraux : 'approved', 'archived', 'draft', 'submitted'
### `app/Http/Controllers/Api/V1/MissionNeedController.php`
- Méthodes : store
- Statuts littéraux : aucun détecté
### `app/Http/Controllers/Api/V1/MissionReportController.php`
- Méthodes : store, review
- Statuts littéraux : 'approved', 'submitted'
### `app/Http/Controllers/Api/V1/MissionTeamController.php`
- Méthodes : store, update
- Statuts littéraux : aucun détecté
### `app/Http/Controllers/Api/V1/Public/ContactRequestController.php`
- Méthodes : store, messages, addMessage, authorizeConversation
- Statuts littéraux : aucun détecté
### `app/Http/Controllers/Api/V1/Public/CourseController.php`
- Méthodes : index, show, publicData
- Statuts littéraux : 'published'
### `app/Http/Controllers/Api/V1/Public/DigitalApplicationController.php`
- Méthodes : index, show
- Statuts littéraux : 'published'
### `app/Http/Controllers/Api/V1/Public/GalleryController.php`
- Méthodes : index, show
- Statuts littéraux : 'published'
### `app/Http/Controllers/Api/V1/Public/MissionController.php`
- Méthodes : index, show, publicData
- Statuts littéraux : 'approved'
### `app/Http/Controllers/Api/V1/Public/NewsController.php`
- Méthodes : index, show
- Statuts littéraux : 'published'
### `app/Http/Controllers/Api/V1/Public/ProjectController.php`
- Méthodes : index, show, publicData
- Statuts littéraux : 'approved'
### `app/Http/Controllers/Api/V1/Public/PublicSettingsController.php`
- Méthodes : index, castValue
- Statuts littéraux : aucun détecté
### `app/Http/Controllers/Api/V1/Public/TestimonyController.php`
- Méthodes : publicQuery, index, show
- Statuts littéraux : "approved", "published"
### `app/Http/Controllers/Api/V1/Public/YouthActivityController.php`
- Méthodes : index
- Statuts littéraux : 'approved'
### `app/Http/Controllers/Api/V1/Resources/PublicResourceController.php`
- Méthodes : categories, index, show
- Statuts littéraux : 'published'
### `app/Http/Controllers/Api/V1/Resources/ResourceCategoryController.php`
- Méthodes : index, store, update
- Statuts littéraux : aucun détecté
### `app/Http/Controllers/Api/V1/Resources/ResourceController.php`
- Méthodes : index, store, show, update, submit, review
- Statuts littéraux : 'archived', 'draft', 'published'
### `app/Http/Controllers/Api/V1/Resources/ResourceTranslationController.php`
- Méthodes : store
- Statuts littéraux : 'published'
### `app/Http/Controllers/Api/V1/Youth/YouthActivityController.php`
- Méthodes : index, store, update, updateSafeguards, recordAttendance, submit, approve, complete, validated, applyCountry
- Statuts littéraux : 'approved', 'draft', 'submitted'
