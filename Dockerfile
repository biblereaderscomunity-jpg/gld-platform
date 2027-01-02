
# GLD Platform — Railway build from the consolidated Laravel source ZIP.
# Validation gate: selected dashboard subsections are lazy-loaded before JS syntax checks.

FROM node:22-bookworm-slim AS source

RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip python3 python3-pip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src

COPY GLD-STEP54-LOT1-FUSION-RAILWAY-CORRIGE-FINAL.zip /tmp/gld.zip
COPY public/gld-logo.svg /tmp/gld-logo.svg
COPY overrides/gld_brand_identity.py /tmp/gld_brand_identity.py
COPY composer.lock /tmp/composer.lock
COPY package-lock.json /tmp/package-lock.json
COPY database/seeders/DatabaseSeeder.php /tmp/DatabaseSeeder.php
COPY database/seeders/GldInternationalAdminSeeder.php /tmp/GldInternationalAdminSeeder.php
COPY database/seeders/GldDigitalApplicationCatalogSeeder.php /tmp/GldDigitalApplicationCatalogSeeder.php
COPY overrides/restore_archives.py /tmp/restore_archives.py
# GLD lifecycle overlay: reversible editorial transitions and audit logging
COPY overrides/gld_lifecycle_management.py /tmp/gld_lifecycle_management.py
COPY overrides/lazy_module_tabs.py /tmp/lazy_module_tabs.py
COPY overrides/gld_list_first_workspace.py /tmp/gld_list_first_workspace.py
COPY overrides/gld_dashboard_content_registry.py /tmp/gld_dashboard_content_registry.py
COPY overrides/gld_dashboard_fundamental_alignment.py /tmp/gld_dashboard_fundamental_alignment.py
COPY overrides/gld_dashboard_form_audit.py /tmp/gld_dashboard_form_audit.py
COPY overrides/gld_youth_guarantees_removal.py /tmp/gld_youth_guarantees_removal.py
COPY overrides/diagnose_dashboard_auth.py /tmp/diagnose_dashboard_auth.py
COPY overrides/focus_edit_form.py /tmp/focus_edit_form.py
COPY overrides/gld_persistent_media.py /tmp/gld_persistent_media.py
COPY overrides/gld_neon_s3.py /tmp/gld_neon_s3.py
COPY overrides/resource_library_ui.py /tmp/resource_library_ui.py
COPY overrides/gld_resource_edit_media_upload.py /tmp/gld_resource_edit_media_upload.py
COPY overrides/fix_country_and_testimonies.py /tmp/fix_country_and_testimonies.py
COPY overrides/gld_youth_dashboard_directory.py /tmp/gld_youth_dashboard_directory.py
COPY overrides/add_events_and_international_reports.py /tmp/add_events_and_international_reports.py
COPY overrides/add_international_report_export.py /tmp/add_international_report_export.py
COPY overrides/generate_country_catalog.py /tmp/generate_country_catalog.py
COPY overrides/secure_gallery_publication.py /tmp/secure_gallery_publication.py
COPY overrides/collaboration_chat_ui.py /tmp/collaboration_chat_ui.py
COPY overrides/gld_internal_chat_rebuild.py /tmp/gld_internal_chat_rebuild.py
COPY overrides/livekit_collaboration.py /tmp/livekit_collaboration.py
COPY overrides/gld_internal_chat_media.py /tmp/gld_internal_chat_media.py
COPY overrides/training_management_ui.py /tmp/training_management_ui.py
COPY overrides/gld_info_public.py /tmp/gld_info_public.py
COPY overrides/gld_training_public.py /tmp/gld_training_public.py
COPY overrides/gld_portal_public.py /tmp/gld_portal_public.py
COPY overrides/gld_portal_link_safety.py /tmp/gld_portal_link_safety.py
COPY overrides/gld_contributions_public.py /tmp/gld_contributions_public.py
COPY overrides/gld_z_participation_professional_pages.py /tmp/gld_z_participation_professional_pages.py
COPY overrides/gld_transfer_public.py /tmp/gld_transfer_public.py
COPY overrides/gld_transfer_registry.py /tmp/gld_transfer_registry.py
COPY overrides/gld_transfer_registry_ui.py /tmp/gld_transfer_registry_ui.py
COPY overrides/gld_unified_navigation.py /tmp/gld_unified_navigation.py
COPY overrides/gld_dashboard_interaction_uniformity.py /tmp/gld_dashboard_interaction_uniformity.py
COPY overrides/gld_section_harmonization.py /tmp/gld_section_harmonization.py
COPY overrides/gld_home_navigation.py /tmp/gld_home_navigation.py
COPY overrides/gld_single_section_home.py /tmp/gld_single_section_home.py
COPY overrides/gld_publication_feeds.py /tmp/gld_publication_feeds.py
COPY overrides/gld_about_main_home.py /tmp/gld_about_main_home.py
COPY overrides/gld_fundamental_texts_completion.py /tmp/gld_fundamental_texts_completion.py
COPY overrides/gld_about_fundamental_alignment.py /tmp/gld_about_fundamental_alignment.py
COPY overrides/gld_home_overview.py /tmp/gld_home_overview.py
COPY overrides/gld_missions_public.py /tmp/gld_missions_public.py
COPY overrides/gld_projects_public.py /tmp/gld_projects_public.py
COPY overrides/gld_resources_public.py /tmp/gld_resources_public.py
COPY overrides/gld_public_live_publications.py /tmp/gld_public_live_publications.py
COPY overrides/gld_public_media_endpoint_loading.py /tmp/gld_public_media_endpoint_loading.py
COPY overrides/gld_public_media_render_and_publish.py /tmp/gld_public_media_render_and_publish.py
COPY overrides/gld_media_assets.py.gz /tmp/gld_media_assets.py.gz
COPY overrides/gld_contacts_management.py /tmp/gld_contacts_management.py
COPY overrides/gld_financial_management.py.gz /tmp/gld_financial_management.py.gz
COPY overrides/gld_financial_safeguards.py /tmp/gld_financial_safeguards.py
COPY overrides/gld_reports_settings.py /tmp/gld_reports_settings.py
COPY overrides/gld_dashboard_application_stats.py /tmp/gld_dashboard_application_stats.py
COPY overrides/gld_public_content_cms.py.gz.b64 /tmp/gld_public_content_cms.py.gz.b64
COPY overrides/gld_cms_all_sections.py /tmp/gld_cms_all_sections.py
COPY overrides/gld_international_dashboard_controls.py.gz /tmp/gld_international_dashboard_controls.py.gz
COPY overrides/gld_content_media_workflow.py.gz /tmp/gld_content_media_workflow.py.gz
COPY overrides/gld_media_workflow_compat.py /tmp/gld_media_workflow_compat.py
COPY overrides/gld_testimony_media_normalize.py.gz /tmp/gld_testimony_media_normalize.py.gz
COPY overrides/gld_dashboard_media_selector.py /tmp/gld_dashboard_media_selector.py
COPY overrides/gld_dashboard_media_pending.py /tmp/gld_dashboard_media_pending.py
COPY overrides/gld_unified_media_uploads.py /tmp/gld_unified_media_uploads.py
COPY overrides/gld_mission_media_post_route.py /tmp/gld_mission_media_post_route.py
COPY overrides/gld_youth_media_post_route.py /tmp/gld_youth_media_post_route.py
COPY overrides/gld_course_media_post_route.py /tmp/gld_course_media_post_route.py
COPY overrides/gld_testimony_array_compat.py /tmp/gld_testimony_array_compat.py
COPY overrides/gld_testimony_array_compat_v3.py /tmp/gld_testimony_array_compat_v3.py
COPY overrides/gld_testimony_array_compat_v4.py /tmp/gld_testimony_array_compat_v4.py
COPY overrides/gld_project_media_post_route.py /tmp/gld_project_media_post_route.py
COPY overrides/gld_resource_media_endpoint_fix.py /tmp/gld_resource_media_endpoint_fix.py
COPY overrides/gld_video_upload_limits.py /tmp/gld_video_upload_limits.py
COPY overrides/gld_youth_media_simple_publication.py /tmp/gld_youth_media_simple_publication.py
COPY overrides/gld_youth_publication_controls.py /tmp/gld_youth_publication_controls.py
COPY overrides/gld_public_media_routes.py /tmp/gld_public_media_routes.py
COPY overrides/gld_testimony_image_upload_fix.py /tmp/gld_testimony_image_upload_fix.py
COPY overrides/gld_testimony_media_attach_separation.py /tmp/gld_testimony_media_attach_separation.py
COPY overrides/gld_testimony_final_fix.py /tmp/gld_testimony_final_fix.py
COPY overrides/gld_application_catalog_fixes.py /tmp/gld_application_catalog_fixes.py
COPY overrides/gld_applications_module_upgrade.py.gz.b64 /tmp/gld_applications_module_upgrade.py.gz.b64
COPY overrides/gld_applications_compat.py /tmp/gld_applications_compat.py
COPY overrides/gld_public_navigation_cleanup.py /tmp/gld_public_navigation_cleanup.py
COPY overrides/gld_public_member_auth.py /tmp/gld_public_member_auth.py
COPY overrides/gld_final_public_link_guard.py /tmp/gld_final_public_link_guard.py

RUN set -eux; \
    test -s /tmp/composer.lock; \
    test -s /tmp/package-lock.json; \
    mkdir -p /src/app; \
    unzip -q /tmp/gld.zip -d /src/app; \
    mkdir -p /src/app/public/images; \
    cp /tmp/gld-logo.svg /src/app/public/images/gld-logo.svg; \
    python3 -m pip install --break-system-packages --no-cache-dir pycountry; \
    python3 /tmp/generate_country_catalog.py /src/app; \
    python3 /tmp/secure_gallery_publication.py /src/app; \
    test -f /src/app/artisan; \
    test -f /src/app/composer.json; \
    test -f /src/app/package.json; \
    test -f /src/app/routes/web.php; \
    test -f /src/app/routes/api.php; \
    test -f /src/app/resources/views/dashboard.blade.php; \
    test -f /src/app/docker/entrypoint.sh; \
    test -f /src/app/docker/nginx/default.conf.template; \
    test -f /src/app/docker/php-fpm/zz-gld.conf; \
    test -f /src/app/docker/supervisor/supervisord.conf; \
    cp /tmp/composer.lock /src/app/composer.lock; \
    cp /tmp/package-lock.json /src/app/package-lock.json; \
    cp /tmp/DatabaseSeeder.php /src/app/database/seeders/DatabaseSeeder.php; \
    cp /tmp/GldInternationalAdminSeeder.php /src/app/database/seeders/GldInternationalAdminSeeder.php; \
    cp /tmp/GldDigitalApplicationCatalogSeeder.php /src/app/database/seeders/GldDigitalApplicationCatalogSeeder.php; \
    python3 /tmp/restore_archives.py /src/app; \
    python3 /tmp/gld_lifecycle_management.py /src/app; \
    python3 /tmp/gld_persistent_media.py /src/app; \
    python3 /tmp/gld_neon_s3.py /src/app; \
    sh -n /src/app/docker/entrypoint.sh; \
    python3 /tmp/resource_library_ui.py /src/app; \
    python3 /tmp/gld_resource_edit_media_upload.py /src/app; \
    python3 /tmp/lazy_module_tabs.py /src/app; \
    python3 /tmp/fix_country_and_testimonies.py /src/app; \
    python3 /tmp/gld_youth_dashboard_directory.py /src/app; \
    python3 /tmp/add_events_and_international_reports.py /src/app; \
    python3 /tmp/add_international_report_export.py /src/app; \
    python3 /tmp/diagnose_dashboard_auth.py /src/app; \
    python3 /tmp/focus_edit_form.py /src/app; \
    python3 /tmp/collaboration_chat_ui.py /src/app; \
    python3 /tmp/gld_internal_chat_rebuild.py /src/app; \
    python3 /tmp/livekit_collaboration.py /src/app; \
    python3 /tmp/gld_internal_chat_media.py /src/app; \
    python3 /tmp/training_management_ui.py /src/app; \
    python3 /tmp/gld_info_public.py /src/app; \
    python3 /tmp/gld_training_public.py /src/app; \
    python3 /tmp/gld_portal_public.py /src/app; \
    python3 /tmp/gld_portal_link_safety.py /src/app; \
    python3 /tmp/gld_contributions_public.py /src/app; \
    python3 /tmp/gld_z_participation_professional_pages.py; \
    python3 /tmp/gld_transfer_public.py /src/app; \
    python3 /tmp/gld_transfer_registry.py /src/app; \
    python3 /tmp/gld_transfer_registry_ui.py /src/app; \
    python3 /tmp/gld_unified_navigation.py /src/app; \
    python3 /tmp/gld_dashboard_interaction_uniformity.py /src/app; \
    python3 /tmp/gld_section_harmonization.py /src/app; \
    python3 /tmp/gld_list_first_workspace.py /src/app; \
    python3 /tmp/gld_dashboard_content_registry.py /src/app; \
    python3 /tmp/gld_dashboard_fundamental_alignment.py /src/app; \
    python3 /tmp/gld_home_navigation.py /src/app; \
    python3 /tmp/gld_single_section_home.py /src/app; \
    python3 /tmp/gld_home_overview.py /src/app; \
    python3 /tmp/gld_about_main_home.py /src/app; \
    python3 /tmp/gld_fundamental_texts_completion.py /src/app; \
    python3 /tmp/gld_about_fundamental_alignment.py /src/app; \
    python3 /tmp/gld_publication_feeds.py /src/app; \
    python3 /tmp/gld_missions_public.py /src/app; \
    python3 /tmp/gld_projects_public.py /src/app; \
    python3 /tmp/gld_resources_public.py /src/app; \
    python3 /tmp/gld_public_live_publications.py /src/app; \
    python3 /tmp/gld_public_media_endpoint_loading.py /src/app; \
    python3 /tmp/gld_brand_identity.py /src/app; \
    python3 /tmp/gld_public_member_auth.py /src/app; \
    python3 /tmp/gld_public_navigation_cleanup.py; \
    python3 /tmp/gld_testimony_media_attach_separation.py /src/app; \
    python3 /tmp/gld_testimony_final_fix.py

RUN python3 /tmp/gld_dashboard_application_stats.py /src/app
# Fail the build if the public-content admin create forms disappear from the dashboard.
RUN python3 - <<'PY'
from pathlib import Path
source = Path('/src/app/resources/views/dashboard.blade.php').read_text(encoding='utf-8')
required = {
    '/api/v1/admin/news': ['title', 'summary', 'body', 'language', 'visibility'],
    '/api/v1/admin/testimonies': ['title', 'story', 'language', 'category', 'use_pseudonym', 'is_minor'],
}
for endpoint, fields in required.items():
    if endpoint not in source:
        raise SystemExit(f'Missing admin create form mapping: {endpoint}')
    for field in fields:
        if f"['{field}'" not in source and f'"{field}"' not in source:
            raise SystemExit(f'Missing {field} field in admin create form {endpoint}')
print('GLD news and testimony create forms and required fields verified.')
PY

# Applications et outils numériques : interface construite sur les API GLD existantes.
RUN python3 - <<'PY'
from pathlib import Path
import re, subprocess
view = Path("/src/app/resources/views/dashboard.blade.php")
source = view.read_text(encoding="utf-8")
marker = "async function openModule(index){"
if source.count(marker) != 1 or "async function openApplicationsManagement()" in source:
    raise SystemExit("Applications UI anchor missing or already patched; refusing duplicate patch.")
ui = r"""async function openApplicationsManagement(){
 const root=$('moduleView');root.classList.remove('hidden');
 root.innerHTML='<div class="card"><div class="toolbar"><div><h2 style="margin:0">Gestion des Applications &amp; Outils Numériques</h2><p class="status">Catalogue, accès, publication et traductions des outils GLD.</p></div><button type="button" id="gldAppsBack" style="width:auto">Retour</button></div><div id="gldAppsStats" class="grid"></div><div class="toolbar"><h3>Catalogue des applications</h3><button type="button" id="gldAppsAdd" style="width:auto">+ Ajouter</button></div><div class="admin-form"><div class="form-grid"><div class="field"><label>Rechercher</label><input id="gldAppsSearch" placeholder="Nom, identifiant, description"></div><div class="field"><label>Statut</label><select id="gldAppsFilter"><option value="">Tous les statuts</option><option value="planned">Planifiée</option><option value="development">En développement</option><option value="testing">En test</option><option value="published">Publiée</option><option value="paused">En pause</option><option value="retired">Retirée</option></select></div></div></div><div id="gldAppsEditor"></div><div class="form-grid" style="grid-template-columns:minmax(0,1.5fr) minmax(250px,1fr);align-items:start"><div><div id="gldAppsList" class="status">Chargement…</div><div class="toolbar"><button id="gldAppsPrev" type="button" style="width:auto" disabled>Précédent</button><span id="gldAppsPage" class="status"></span><button id="gldAppsNext" type="button" style="width:auto" disabled>Suivant</button></div></div><aside id="gldAppsDetail" class="admin-form"><h3>Détail de l’application</h3><p class="status">Sélectionnez une application.</p></aside></div></div>';
 var shell=root.firstElementChild;shell.classList.add('gldAppsShell');shell.insertAdjacentHTML('afterbegin', `<style>
.gldAppsShell{display:block!important;width:100%;max-width:100%;min-width:0;box-sizing:border-box;overflow:visible}
.gldAppsShell *{box-sizing:border-box}
.gldAppsShell .toolbar{display:flex!important;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin:16px 0}
.gldAppsShell .toolbar>*{min-width:0}
.gldAppsShell .grid{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))!important;gap:14px!important;width:100%}
.gldAppsShell .grid>.card{min-width:0;width:auto!important;max-width:none!important;margin:0!important}
.gldAppsShell .form-grid{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))!important;gap:14px!important;align-items:start;width:100%}
.gldAppsShell .field{display:flex!important;flex-direction:column!important;gap:6px!important;min-width:0;width:100%}
.gldAppsShell .field input,.gldAppsShell .field select,.gldAppsShell .field textarea{width:100%!important;max-width:100%;min-width:0}
.gldAppsShell #gldAppsList{display:block!important;width:100%;min-width:0;overflow-x:auto}
.gldAppsShell .table-wrap{display:block;width:100%;max-width:100%;overflow-x:auto;border:1px solid #d0d5dd;border-radius:10px}
.gldAppsShell table{width:100%!important;min-width:560px;border-collapse:collapse;table-layout:auto}
.gldAppsShell th,.gldAppsShell td{padding:12px 10px;text-align:left;vertical-align:middle;border-bottom:1px solid #eaecf0;white-space:normal;overflow-wrap:anywhere}
.gldAppsShell th{font-weight:700}
.gldAppsShell .row-actions,.gldAppsShell .form-actions{display:flex!important;flex-wrap:wrap;align-items:center;gap:8px}
.gldAppsShell .row-actions button,.gldAppsShell .form-actions button{width:auto!important;max-width:100%;white-space:normal}
.gldAppsShell #gldAppsDetail{display:block!important;min-width:0;width:100%;height:auto;align-self:start;overflow-wrap:anywhere}
.gldAppsShell #gldAppsDetail p{line-height:1.6;overflow-wrap:anywhere}
.gldAppsShell .admin-form{min-width:0;max-width:100%;width:100%;margin:14px 0;padding:16px}
.gldAppsShell .status,.gldAppsShell .form-feedback{overflow-wrap:anywhere}
@media(max-width:700px){.gldAppsShell .toolbar{align-items:stretch}.gldAppsShell .toolbar button{width:100%!important}.gldAppsShell .form-grid{grid-template-columns:minmax(0,1fr)!important}.gldAppsShell .admin-form{padding:12px}.gldAppsShell .grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}}
</style>`);
 root.scrollIntoView({behavior:'smooth',block:'start'});$('gldAppsBack').onclick=closeModule;
 var list=$('gldAppsList'),editor=$('gldAppsEditor'),detail=$('gldAppsDetail'),rows=[],page=1,last=1,selected=null;
 var statuses={planned:'Planifiée',development:'En développement',testing:'En test',published:'Publiée',paused:'En pause',retired:'Retirée'};
 var accesses={public:'Public',account:'Compte requis',staff:'Personnel GLD'};
 function label(map,v){return map[v]||v||'—';}
 async function request(url,opts){var r=await api(url,opts||{}),d=await r.json().catch(function(){return {};});if(!r.ok)throw new Error(d.message||Object.values(d.errors||{}).flat().join(' ')||('Erreur '+r.status));return d;}
 function showDetail(x){selected=Number(x.id);detail.innerHTML='<h3>Détail de l’application</h3><h4>'+escapeHtml(x.name)+'</h4><p>'+escapeHtml(x.description||'Aucune description.')+'</p><p><b>Identifiant :</b> '+escapeHtml(x.slug)+'<br><b>Catégorie :</b> '+escapeHtml(x.category)+'<br><b>Statut :</b> '+escapeHtml(label(statuses,x.status))+'<br><b>Accès :</b> '+escapeHtml(label(accesses,x.access_type))+'<br><b>Lancement :</b> '+escapeHtml(x.launch_mode)+'<br><b>En vedette :</b> '+(x.is_featured?'Oui':'Non')+'<br><b>Lien :</b> '+escapeHtml(x.launch_url||'—')+'</p><p class="status">Traductions : '+((x.translations||[]).map(function(t){return escapeHtml(t.locale)+' — '+escapeHtml(t.name);}).join('<br>')||'Aucune')+'</p><div class="form-actions"><button id="gldAppsPublish" type="button" style="background:#067647">Publier</button><button id="gldAppsRetire" type="button" style="background:#b54708">Retirer du catalogue</button><button id="gldAppsTranslate" type="button" style="background:#667085">Ajouter une traduction</button></div>';var publishButton=$('gldAppsPublish');if(publishButton){publishButton.onclick=async function(){if(!window.confirm('Publier cette application dans le catalogue public ?'))return;try{await request('/api/v1/admin/digital-applications/'+x.id,{method:'PATCH',body:JSON.stringify({status:'published'})});await load(page);var published=rows.find(function(y){return Number(y.id)===Number(x.id);});if(published)showDetail(published);else detail.innerHTML='<p class="success">Application publiée.</p>';}catch(e){alert(e.message);}};}$('gldAppsRetire').onclick=async function(){if(!window.confirm('Retirer « '+x.name+' » du catalogue ? L’enregistrement et son historique seront conservés.'))return;try{await request('/api/v1/admin/digital-applications/'+x.id,{method:'PATCH',body:JSON.stringify({status:'retired'})});detail.innerHTML='<p class="success">Application retirée du catalogue. Son historique est conservé.</p>';await load(page);}catch(e){alert(e.message);}};$('gldAppsTranslate').onclick=function(){showTranslation(x);};}
 function render(){var q=$('gldAppsSearch').value.toLowerCase().trim(),st=$('gldAppsFilter').value,filtered=rows.filter(function(x){return (!q||[x.name,x.slug,x.description,x.category].some(function(v){return String(v||'').toLowerCase().includes(q);}))&&(!st||x.status===st);});if(!filtered.length){list.innerHTML='<p class="status">Aucun résultat sur cette page.</p>';return;}list.innerHTML='<div class="table-wrap"><table><thead><tr><th>Application</th><th>Catégorie</th><th>Statut</th><th>Actions</th></tr></thead><tbody>'+filtered.map(function(x){return '<tr><td><b>'+escapeHtml(x.name)+'</b><br><small>'+escapeHtml(x.slug)+'</small></td><td>'+escapeHtml(x.category)+'</td><td>'+escapeHtml(label(statuses,x.status))+'</td><td><div class="row-actions"><button type="button" data-app-view="'+Number(x.id)+'">Détails</button><button type="button" data-app-edit="'+Number(x.id)+'">Modifier</button></div></td></tr>';}).join('')+'</tbody></table></div><p class="status">'+filtered.length+' élément(s) affiché(s) sur cette page.</p>';list.querySelectorAll('[data-app-view]').forEach(function(b){b.onclick=function(){var x=rows.find(function(y){return Number(y.id)===Number(b.dataset.appView);});if(x)showDetail(x);};});list.querySelectorAll('[data-app-edit]').forEach(function(b){b.onclick=function(){var x=rows.find(function(y){return Number(y.id)===Number(b.dataset.appEdit);});if(x)showEditor(x);};});if(!rows.some(function(x){return Number(x.id)===selected;}))showDetail(filtered[0]);}
 async function load(p){list.innerHTML='<p class="status">Chargement…</p>';try{var d=await request('/api/v1/admin/digital-applications?page='+p);rows=Array.isArray(d.data)?d.data:rowsFrom(d);page=Number(d.current_page||p);last=Number(d.last_page||1);var total=Number(d.total||rows.length),published=rows.filter(function(x){return x.status==='published';}).length,prep=rows.filter(function(x){return ['planned','development','testing'].includes(x.status);}).length,paused=rows.filter(function(x){return x.status==='paused';}).length;$('gldAppsStats').innerHTML='<div class="card"><div class="label">Total au catalogue</div><div class="value">'+total+'</div></div><div class="card"><div class="label">Publiées sur cette page</div><div class="value">'+published+'</div></div><div class="card"><div class="label">En préparation sur cette page</div><div class="value">'+prep+'</div></div><div class="card"><div class="label">En pause sur cette page</div><div class="value">'+paused+'</div></div>';$('gldAppsPage').textContent='Page '+page+' sur '+last;$('gldAppsPrev').disabled=page<=1;$('gldAppsNext').disabled=page>=last;render();}catch(e){list.innerHTML='<p class="error">'+escapeHtml(e.message)+'</p>';}}
 function showEditor(x){var editing=!!x;editor.innerHTML='<div class="admin-form"><div class="toolbar"><h3>'+(editing?'Modifier une application':'Nouvelle application')+'</h3><button type="button" id="gldAppsClose" style="width:auto;background:#667085">Fermer</button></div><form id="gldAppsForm"><div class="form-grid"><div class="field"><label>Identifiant unique (slug)</label><input name="slug" maxlength="100" pattern="[A-Za-z0-9_-]+" required '+(editing?'readonly':'')+'></div><div class="field"><label>Nom</label><input name="name" maxlength="180" required></div><div class="field"><label>Catégorie</label><input name="category" maxlength="50" required></div><div class="field"><label>Icône</label><input name="icon_key" maxlength="80"></div><div class="field"><label>Accès</label><select name="access_type"><option value="public">Public</option><option value="account">Compte requis</option><option value="staff">Personnel GLD</option></select></div><div class="field"><label>Mode de lancement</label><select name="launch_mode"><option value="internal">Interne</option><option value="external">Externe</option><option value="planned">À développer</option></select></div><div class="field"><label>Lien URL</label><input name="launch_url" type="url" maxlength="2048"></div><div class="field"><label>Statut</label><select name="status"><option value="planned">Planifiée</option><option value="development">En développement</option><option value="testing">En test</option><option value="published">Publiée</option><option value="paused">En pause</option><option value="retired">Retirée</option></select></div><div class="field"><label>Ordre d’affichage</label><input name="sort_order" type="number" min="0" max="65535" value="0"></div><div class="field"><label><input name="is_featured" type="checkbox" value="1" style="width:auto"> Mettre en avant</label></div><div class="field" style="grid-column:1/-1"><label>Description</label><textarea name="description" maxlength="5000"></textarea></div></div><div class="form-actions"><button type="submit">Enregistrer</button></div><div class="form-feedback" aria-live="polite"></div></form></div>';editor.scrollIntoView({behavior:'smooth',block:'start'});var f=$('gldAppsForm');if(x){['slug','name','category','icon_key','access_type','launch_mode','launch_url','status','sort_order','description'].forEach(function(k){if(f.elements[k])f.elements[k].value=x[k]??'';});f.elements.is_featured.checked=!!x.is_featured;}$('gldAppsClose').onclick=function(){editor.innerHTML='';};f.onsubmit=async function(e){e.preventDefault();var fb=f.querySelector('.form-feedback'),p={};new FormData(f).forEach(function(v,k){if(v!=='')p[k]=v;});p.is_featured=f.elements.is_featured.checked;p.sort_order=Number(p.sort_order||0);if(!p.launch_url)delete p.launch_url;fb.className='form-feedback status';fb.textContent='Enregistrement…';try{await request(editing?'/api/v1/admin/digital-applications/'+x.id:'/api/v1/admin/digital-applications',{method:editing?'PATCH':'POST',body:JSON.stringify(p)});fb.className='form-feedback success';fb.textContent='Application enregistrée.';await load(editing?page:1);var saved=rows.find(function(y){return Number(y.id)===Number(editing?x.id:rows[0]?.id);});if(saved)showDetail(saved);editor.scrollIntoView({behavior:'smooth',block:'start'});}catch(err){fb.className='form-feedback error';fb.textContent=err.message;}};}
 function showTranslation(x){editor.innerHTML='<div class="admin-form"><h3>Traduction — '+escapeHtml(x.name)+'</h3><form id="gldAppsTranslation"><div class="form-grid"><div class="field"><label>Langue (ex. en, fr, pt)</label><input name="locale" maxlength="10" required></div><div class="field"><label>Nom traduit</label><input name="name" maxlength="180" required></div><div class="field" style="grid-column:1/-1"><label>Description traduite</label><textarea name="description" maxlength="5000"></textarea></div></div><div class="form-actions"><button type="submit">Enregistrer la traduction</button></div><div class="form-feedback" aria-live="polite"></div></form></div>'; editor.scrollIntoView({behavior:'smooth',block:'start'});$('gldAppsTranslation').onsubmit=async function(e){e.preventDefault();var f=e.currentTarget,fb=f.querySelector('.form-feedback'),p=Object.fromEntries(new FormData(f).entries());try{await request('/api/v1/admin/digital-applications/'+x.id+'/translations',{method:'PUT',body:JSON.stringify(p)});fb.className='form-feedback success';fb.textContent='Traduction enregistrée.';await load(page);}catch(err){fb.className='form-feedback error';fb.textContent=err.message;}};}
 $('gldAppsAdd').onclick=function(){showEditor(null);};$('gldAppsPrev').onclick=function(){load(Math.max(1,page-1));};$('gldAppsNext').onclick=function(){load(Math.min(last,page+1));};$('gldAppsSearch').oninput=render;$('gldAppsFilter').onchange=render;await load(1);
}
"""
source = source.replace(marker, ui + "\n" + marker, 1)
dispatch = " if((m.key||'').toLowerCase()==='contacts') return openContactsManagement();"
if source.count(dispatch) != 1:
    raise SystemExit("Applications dispatch anchor missing; refusing patch.")
source = source.replace(dispatch, dispatch + "\n if((m.key||'').toLowerCase()==='applications') return openApplicationsManagement();", 1)
scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit("Expected exactly one inline dashboard script.")
tmp = Path("/tmp/gld-applications-inline.js")
tmp.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(tmp)], check=True)
view.write_text(source, encoding="utf-8")

# Make the existing dashboard module unmistakable in the GLD module list.
controller = Path("/src/app/app/Http/Controllers/Api/V1/Admin/DashboardController.php")
controller_source = controller.read_text(encoding="utf-8")
old_label = "['key' => 'applications', 'label' => 'Applications & outils',"
new_label = "['key' => 'applications', 'label' => 'Applications & Outils numériques',"
if controller_source.count(old_label) != 1:
    raise SystemExit("Expected exactly one Applications module label; refusing an unsafe edit.")
controller.write_text(controller_source.replace(old_label, new_label, 1), encoding="utf-8")
print("GLD applications module label made explicit.")
print("GLD applications UI installed; JavaScript syntax OK.")
PY

RUN python3 /tmp/gld_application_catalog_fixes.py /src/app

# GLD media: secure uploads, review controls and public cover images
RUN python3 -c "import gzip; from pathlib import Path; Path('/tmp/gld_media_assets.py').write_bytes(gzip.decompress(Path('/tmp/gld_media_assets.py.gz').read_bytes()))" && python3 /tmp/gld_media_assets.py /src/app

# Repair the orphaned async token in the bundled dashboard JavaScript.
# Validate the complete inline script before the image can build.
RUN python3 - <<'PY'
from pathlib import Path
import re
import subprocess

view = Path("/src/app/resources/views/dashboard.blade.php")
source = view.read_text(encoding="utf-8")
source, replacements = re.subn(
    r"(?m)^async[ \t]*\r?\n(?=async function openContactsManagement\s*\()",
    "",
    source,
    count=1,
)
if replacements != 1:
    raise SystemExit("Expected exactly one orphaned async token before openContactsManagement; refusing an unsafe patch.")

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one inline dashboard script, found {len(scripts)}.")
script_path = Path("/tmp/gld-dashboard-inline.js")
script_path.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(script_path)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD dashboard JavaScript syntax repaired and verified.")
PY

# GLD Contacts: searchable, paginated administration with preserved conversation history.
RUN python3 /tmp/gld_contacts_management.py /src/app

# GLD Finance: adapt the preserved overlay to the current generic record-list refresh structure.
RUN python3 -c "import gzip; from pathlib import Path; Path('/tmp/gld_financial_management.py').write_bytes(gzip.decompress(Path('/tmp/gld_financial_management.py.gz').read_bytes()))"
RUN python3 - <<'PY'
from pathlib import Path
p = Path('/tmp/gld_financial_management.py')
s = p.read_text(encoding='utf-8')
old = "refresh_anchor = \"form.reset();const listHost=form.closest('.card').querySelector('#moduleLists');\""
new = "refresh_anchor = \"form.reset();const listHost=form.closest('.card').querySelector('.gld-record-list')||form.closest('.card').querySelector('#moduleLists');\""
old_replacement = "refresh_replacement = \"form.reset();if(path==='/api/v1/admin/finance/funds'&&window.gldRefreshFinanceFunds)await window.gldRefreshFinanceFunds();const listHost=form.closest('.card').querySelector('#moduleLists');\""
new_replacement = "refresh_replacement = \"form.reset();if(path==='/api/v1/admin/finance/funds'&&window.gldRefreshFinanceFunds)await window.gldRefreshFinanceFunds();const listHost=form.closest('.card').querySelector('.gld-record-list')||form.closest('.card').querySelector('#moduleLists');\""
if s.count(old) != 1 or s.count(old_replacement) != 1:
    raise SystemExit('GLD Finance compatibility shim: expected anchors are not unique; refusing patch.')
s = s.replace(old, new, 1).replace(old_replacement, new_replacement, 1)
p.write_text(s, encoding='utf-8')
print('GLD Finance compatibility shim applied to the current record-list host.')
PY
RUN python3 /tmp/gld_financial_management.py /src/app
RUN python3 - <<'PY'
from pathlib import Path
source = Path('/src/app/resources/views/dashboard.blade.php').read_text(encoding='utf-8')
required = ['gldContributionForm', 'Enregistrer une contribution reçue', 'gldContributionList', 'Justificatif privé']
missing = [item for item in required if item not in source]
if missing:
    raise SystemExit('Missing GLD finance admin UI elements: ' + ', '.join(missing))
print('GLD finance contribution entry form, registry and private receipt controls verified.')
PY

# Keep independent receipt and approval safeguards enabled.
RUN python3 /tmp/gld_financial_safeguards.py /src/app

# GLD international reporting and controlled system settings interfaces
RUN python3 /tmp/gld_reports_settings.py /src/app

# GLD public content CMS: additive schema, audited drafts/publication and safe text-only rendering.
RUN python3 -c "import base64,gzip; from pathlib import Path; Path('/tmp/gld_public_content_cms.py').write_bytes(gzip.decompress(base64.b64decode(Path('/tmp/gld_public_content_cms.py.gz.b64').read_bytes())))" \
    && python3 /tmp/gld_public_content_cms.py /src/app \
    && python3 /tmp/gld_cms_all_sections.py /src/app

# GLD international reporting filters and optional recent-event visibility.
RUN python3 -c "import gzip; from pathlib import Path; Path('/tmp/gld_international_dashboard_controls.py').write_bytes(gzip.decompress(Path('/tmp/gld_international_dashboard_controls.py.gz').read_bytes()))" \
    && python3 /tmp/gld_international_dashboard_controls.py /src/app

# GLD unified photo management, consent checks and publication review.
RUN python3 -c "import gzip; from pathlib import Path; Path('/tmp/gld_testimony_media_normalize.py').write_bytes(gzip.decompress(Path('/tmp/gld_testimony_media_normalize.py.gz').read_bytes()))" \
    && python3 /tmp/gld_testimony_media_normalize.py /src/app

RUN python3 -c "import gzip; from pathlib import Path; Path('/tmp/gld_content_media_workflow.py').write_bytes(gzip.decompress(Path('/tmp/gld_content_media_workflow.py.gz').read_bytes()))" \
    && python3 /tmp/gld_media_workflow_compat.py \
    && python3 /tmp/gld_content_media_workflow.py /src/app

# Unified media compatibility: images, videos and PDFs across GLD modules.
RUN python3 /tmp/gld_unified_media_uploads.py /src/app
RUN python3 /tmp/gld_mission_media_post_route.py /src/app
RUN python3 /tmp/gld_youth_media_post_route.py /src/app
RUN python3 /tmp/gld_course_media_post_route.py /src/app
RUN python3 /tmp/gld_testimony_array_compat.py /src/app
RUN python3 /tmp/gld_testimony_array_compat_v3.py /src/app
RUN python3 /tmp/gld_testimony_array_compat_v4.py /src/app
RUN python3 /tmp/gld_resource_media_endpoint_fix.py /src/app

RUN python3 /tmp/gld_dashboard_media_selector.py /src/app
RUN python3 /tmp/gld_dashboard_media_pending.py /src/app

RUN python3 -c "import base64,gzip; from pathlib import Path; Path('/tmp/gld_applications_module_upgrade.py').write_bytes(gzip.decompress(base64.b64decode(Path('/tmp/gld_applications_module_upgrade.py.gz.b64').read_bytes())))" \
    && python3 /tmp/gld_applications_compat.py \
    && python3 /tmp/gld_applications_module_upgrade.py /src/app

# Final pass after every public-page overlay: remove dashboard/internal links.
RUN python3 /tmp/gld_final_public_link_guard.py /src/app
RUN python3 /tmp/gld_youth_guarantees_removal.py
# Reinstall the media selector AFTER the youth cleanup, which rewrites the dashboard script.
RUN python3 /tmp/gld_dashboard_media_selector.py /src/app
RUN python3 /tmp/gld_dashboard_form_audit.py /src/app
# Final idempotent pass: restore the global media selector after all dashboard rewrites.
RUN python3 /tmp/gld_dashboard_media_selector.py /src/app
RUN python3 /tmp/gld_project_media_post_route.py /src/app
# Align dashboard, Laravel, PHP-FPM and Nginx limits for video uploads.
RUN python3 /tmp/gld_video_upload_limits.py /src/app
RUN python3 /tmp/gld_youth_media_simple_publication.py /src/app
RUN python3 /tmp/gld_youth_publication_controls.py
# Final canonical public media endpoints; youth activity media uses the same delivery path.
RUN python3 /tmp/gld_public_media_routes.py /src/app
# Mark uploaded assets public alongside their already-published parent records.
RUN python3 /tmp/gld_public_media_render_and_publish.py /src/app
# Fix testimony media upload endpoint and prevent file selection from triggering dashboard navigation.
RUN python3 /tmp/gld_testimony_image_upload_fix.py /src/app
# Reapply testimony upload and publish controls after all media overlays have modified the dashboard.
RUN python3 /tmp/gld_testimony_final_fix.py

FROM node:22-bookworm-slim AS assets

WORKDIR /app

COPY --from=source /src/app/ /app/

RUN npm ci --no-audit --no-fund && npm run build

FROM composer:2.8 AS vendor

WORKDIR /app

COPY --from=source /src/app/ /app/

# Add Laravel's S3 adapter at build time; keep the original project manifest in the source archive unchanged.
RUN composer require 'league/flysystem-aws-s3-v3:^3.0' --no-interaction --no-progress --no-scripts \
    && composer validate --strict --no-check-publish \
    && composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader --no-progress

RUN set -eu; \
    echo "GLD_CHECK_1_PHP_LINT_START"; \
    find app bootstrap config database routes -type f -name '*.php' > /tmp/gld-php-files.txt; \
    while IFS= read -r file; do \
        echo "Checking PHP file: $file"; \
        php -l "$file" || exit 1; \
    done < /tmp/gld-php-files.txt; \
    echo "GLD_CHECK_1_PHP_LINT_OK"

RUN set -eux; \
    echo "GLD_CHECK_2_ARTISAN_VERSION_START"; \
    php artisan --version; \
    echo "GLD_CHECK_2_ARTISAN_VERSION_OK"

RUN set -eux; \
    echo "GLD_CHECK_3_ROUTE_LIST_START"; \
    php artisan route:list; \
    echo "GLD_CHECK_3_ROUTE_LIST_OK"; \
    echo "GLD_CHECK_4_CONTENT_REGISTRY_ROUTES_START"; \
    php artisan route:list --json > /tmp/gld-routes.json; \
    php -r '$routes=json_decode(file_get_contents("/tmp/gld-routes.json"),true,512,JSON_THROW_ON_ERROR); $required=["api/v1/admin/projects","api/v1/admin/gallery","api/v1/admin/missions","api/v1/admin/youth-activities","api/v1/admin/resources","api/v1/admin/news","api/v1/admin/events","api/v1/admin/testimonies"]; foreach($required as $uri){$found=false;foreach($routes as $route){if(($route["uri"]??"")===$uri && str_contains((string)($route["method"]??""),"GET")){$found=true;break;}}if(!$found){fwrite(STDERR,"Missing authenticated content-list GET route: ".$uri.PHP_EOL);exit(1);}} $writes=["api/v1/admin/news"=>"POST","api/v1/admin/testimonies"=>"POST","api/v1/admin/finance/transactions"=>"POST","api/v1/admin/media/mission/{id}"=>"POST","api/v1/admin/media/youth/{id}"=>"POST","api/v1/admin/media/course/{id}"=>"POST","api/v1/admin/media/project/{id}"=>"POST","api/v1/admin/media/gallery/{contentId}"=>"POST","api/v1/admin/media/news/{contentId}"=>"POST","api/v1/admin/media/events/{contentId}"=>"POST","api/v1/admin/media/testimonies/{contentId}"=>"POST","api/v1/admin/resources/{resource}/files"=>"POST"]; foreach($writes as $uri=>$method){$found=false;foreach($routes as $route){if(($route["uri"]??"")===$uri && str_contains((string)($route["method"]??""),$method)){$found=true;break;}}if(!$found){fwrite(STDERR,"Missing authenticated create route ".$method." ".$uri.PHP_EOL);exit(1);}} $financeRead=false;foreach($routes as $route){if(($route["uri"]??"")==="api/v1/admin/finance/transactions" && str_contains((string)($route["method"]??""),"GET")){$financeRead=true;break;}}if(!$financeRead){fwrite(STDERR,"Missing authenticated finance transactions GET route.".PHP_EOL);exit(1);}'; \
    echo "GLD_CHECK_4_CONTENT_AND_FINANCE_ROUTES_OK"

FROM php:8.4-fpm-bookworm AS runtime

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends nginx supervisor libpq-dev libonig-dev libzip-dev libjpeg62-turbo-dev libpng-dev libwebp-dev gettext-base curl \
    && docker-php-ext-configure gd --with-jpeg --with-webp \
    && docker-php-ext-install mbstring pdo_pgsql bcmath opcache gd \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/nginx /var/log/supervisor

ENV APP_ENV=production APP_DEBUG=false LOG_CHANNEL=stderr PORT=8080

COPY --from=vendor /app /app
COPY --from=assets /app/public/build /app/public/build
COPY --from=source /src/app/docker/nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=source /src/app/docker/php-fpm/zz-gld.conf /usr/local/etc/php-fpm.d/zz-gld.conf
COPY --from=source /src/app/docker/supervisor/supervisord.conf /etc/supervisor/conf.d/gld.conf
COPY --from=source /src/app/docker/entrypoint.sh /usr/local/bin/gld-entrypoint

RUN set -eux; \
    chmod +x /usr/local/bin/gld-entrypoint; \
    mkdir -p storage/framework/cache storage/framework/sessions storage/framework/views storage/logs bootstrap/cache; \
    chown -R www-data:www-data storage bootstrap/cache; \
    chmod -R ug+rwx storage bootstrap/cache

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=5 CMD curl --fail --silent http://127.0.0.1:${PORT:-8080}/up >/dev/null || exit 1

ENTRYPOINT ["/usr/local/bin/gld-entrypoint"]

CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
