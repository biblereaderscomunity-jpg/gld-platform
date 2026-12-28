from pathlib import Path
import re

root = Path('/src/app')
app = root / 'resources/js/App.vue'
css = root / 'resources/css/app.css'
if not app.is_file() or not css.is_file():
    raise SystemExit('GLD public publication feeds: Vue app or stylesheet missing.')
source = app.read_text(encoding='utf-8')
style = css.read_text(encoding='utf-8')
marker = 'GLD_PUBLICATION_FEEDS_V1'
if marker in source and marker in style:
    print('GLD public publication feeds already installed.')
    raise SystemExit(0)
if marker in source or marker in style:
    raise SystemExit('Incomplete GLD public publication feeds patch; refusing a partial update.')

api_anchor = "const api = '/api/v1/public/contact-requests';"
if source.count(api_anchor) != 1:
    raise SystemExit('GLD public publication feeds: expected one public API initialization anchor.')

state = r'''
// GLD_PUBLICATION_FEEDS_V1 — only server-approved public API records are rendered.
const publicActivities = ref([]);
const publicCourses = ref([]);
const publicMissions = ref([]);
const publicProjects = ref([]);
const publicResources = ref([]);
const publicTestimonies = ref([]);
const publicNews = ref([]);
const publicEvents = ref([]);


function publicMediaItems(item) {
  const found = [], seen = new Set();
  const add = (url, mime = '', kind = '', alt = '') => {
    if (typeof url !== 'string' || !url.trim()) return;
    const value = url.trim();
    if (!((value.startsWith('/') && !value.startsWith('//')) || /^https:\/\//i.test(value)) || seen.has(value)) return;
    seen.add(value);
    const hint = (String(mime) + ' ' + String(kind) + ' ' + value).toLowerCase();
    const type = /video\/(mp4|webm)|\.(mp4|webm)(\?|$)/.test(hint) || /\bvideo\b/.test(hint)
      ? 'video' : /application\/pdf|\.pdf(\?|$)|\bdocument\b/.test(hint) ? 'document' : 'image';
    found.push({ url: value, type, alt: String(alt || item.title || 'Média GLD') });
  };
  add(item.cover_url || item.cover_image_url || item.image_url || item.featured_image_url, 'image', 'cover');
  for (const key of ['media', 'media_assets', 'attachments', 'files']) {
    const entries = Array.isArray(item[key]) ? item[key] : [];
    for (const entry of entries) {
      if (typeof entry === 'string') add(entry);
      else if (entry && typeof entry === 'object') add(
        entry.public_url || entry.url || entry.media_url || entry.preview_url || entry.download_url ||
          ((entry.id || entry.media_asset_id || entry.asset_id) && (entry.publicly_approved === true || entry.is_public === true)
            ? '/api/v1/public/media/' + encodeURIComponent(entry.id || entry.media_asset_id || entry.asset_id) : ''),
        entry.mime_type || entry.mime || '', entry.type || entry.kind || '', entry.alt_text || entry.caption || ''
      );
    }
  }
  return found;
}

function publicFeedRows(payload) {
  if (Array.isArray(payload)) return payload;
  if (Array.isArray(payload?.data)) return payload.data;
  if (Array.isArray(payload?.data?.data)) return payload.data.data;
  return null;
}

const publicFeedRequests = new Map();

async function loadPublicFeed(endpoint, target) {
  // Do not launch a second request for a feed that is still loading.
  if (publicFeedRequests.has(endpoint)) return publicFeedRequests.get(endpoint);
  const request = (async () => {
    try {
      const response = await fetch(endpoint, { cache: 'no-store', headers: { Accept: 'application/json' } });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const rows = publicFeedRows(await response.json());
      if (rows === null) throw new Error('Unexpected public feed response format');
      // Publish the catalogue immediately; optional media must never block text resources.
      target.value = rows;
      const publicOwnerType = ({
        '/api/v1/public/youth-activities': 'youth-activities',
        '/api/v1/public/courses': 'course',
        '/api/v1/public/missions': 'mission',
        '/api/v1/public/projects': 'project',
        '/api/v1/public/testimonies': 'testimony',
        '/api/v1/public/news': 'news',
        '/api/v1/public/events': 'event'
      })[endpoint];
      if (publicOwnerType) {
        await Promise.all(rows.map(async item => {
          if (!item || !item.id) return;
          try {
            const mediaResponse = await fetch('/api/v1/public/' + publicOwnerType + '/' + encodeURIComponent(item.id) + '/media', {
              cache: 'no-store', signal: AbortSignal.timeout(8000), headers: { Accept: 'application/json' }
            });
            if (!mediaResponse.ok) return;
            const mediaRows = publicFeedRows(await mediaResponse.json());
            if (mediaRows !== null) item.media_assets = mediaRows;
          } catch (mediaError) {
            console.warn('GLD public media unavailable:', publicOwnerType, item.id, mediaError);
          }
        }));
        target.value = rows.slice();
      }
      if (endpoint === '/api/v1/resources') {
        await Promise.all(rows.map(async item => {
          if (!item || !item.id) return;
          try {
            const mediaResponse = await fetch('/api/v1/public/resources/' + encodeURIComponent(item.id) + '/media', {
              cache: 'no-store', signal: AbortSignal.timeout(8000), headers: { Accept: 'application/json' }
            });
            if (!mediaResponse.ok) return;
            const mediaRows = publicFeedRows(await mediaResponse.json());
            if (mediaRows !== null) item.media_assets = mediaRows;
          } catch (mediaError) {
            console.warn('GLD public resource media unavailable:', item.id, mediaError);
          }
        }));
        // Reassign to refresh Vue's rendered cards after optional media arrives.
        target.value = rows.slice();
      }
    } catch (error) {
      // Keep the last successful publication list visible during transient failures.
      console.warn('GLD public feed unavailable; keeping last successful data:', endpoint, error);
    } finally {
      publicFeedRequests.delete(endpoint);
    }
  })();
  publicFeedRequests.set(endpoint, request);
  return request;
}
'''
source = source.replace(api_anchor, api_anchor + '\n' + state, 1)

feeds = {
    'activites': r'''<div class="gld-public-feed" aria-label="Activités de jeunesse publiées">
  <article class="gld-public-feed-card" v-for="item in publicActivities" :key="'activity-'+(item.id || item.title)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || 'Activité GLD' }}</h3><p>{{ item.summary || item.description || item.operational_description || '' }}</p>
    <p class="gld-public-feed-meta">{{ [item.country_name, item.location_name, item.starts_on].filter(Boolean).join(' · ') }}</p>
  </article>
  <p v-if="publicActivities.length === 0" class="gld-public-feed-empty">Aucune activité autorisée à la publication pour le moment.</p>
</div>''',
    'formations': r'''<div class="gld-public-feed" aria-label="Formations publiées">
  <article class="gld-public-feed-card" v-for="item in publicCourses" :key="'course-'+(item.id || item.code || item.title)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || 'Formation GLD' }}</h3><p>{{ item.description || '' }}</p>
    <p class="gld-public-feed-meta">{{ [item.course_type, item.delivery_mode, item.language].filter(Boolean).join(' · ') }}</p>
  </article>
  <p v-if="publicCourses.length === 0" class="gld-public-feed-empty">Aucune formation publiée pour le moment.</p>
</div>''',
    'missions': r'''<div class="gld-public-feed" aria-label="Missions publiées">
  <article class="gld-public-feed-card" v-for="item in publicMissions" :key="'mission-'+(item.id || item.reference)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || 'Mission GLD' }}</h3><p>{{ item.summary || item.description || item.operational_description || item.objectives || '' }}</p>
    <p class="gld-public-feed-meta">{{ [item.country_name, item.province_or_region, item.locality].filter(Boolean).join(' · ') }}</p>
  </article>
  <p v-if="publicMissions.length === 0" class="gld-public-feed-empty">Aucune mission approuvée n’est actuellement publiée.</p>
</div>''',
    'projets': r'''<div class="gld-public-feed" aria-label="Projets publiés">
  <article class="gld-public-feed-card" v-for="item in publicProjects" :key="'project-'+(item.id || item.reference)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || item.name || 'Projet GLD' }}</h3><p>{{ item.public_summary || item.summary || item.description || item.objective || '' }}</p>
    <p class="gld-public-feed-meta">{{ [item.country_name, item.province_or_region, item.locality].filter(Boolean).join(' · ') }}</p>
  </article>
  <p v-if="publicProjects.length === 0" class="gld-public-feed-empty">Aucun projet approuvé et rendu public pour le moment.</p>
</div>''',
    'ressources': r'''<div class="gld-public-feed" aria-label="Ressources publiées">
  <article class="gld-public-feed-card" v-for="item in publicResources" :key="'resource-'+(item.id || item.slug)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || 'Ressource GLD' }}</h3><p>{{ item.description || '' }}</p>
    <p class="gld-public-feed-meta">{{ [item.resource_type, item.language, item.author_name].filter(Boolean).join(' · ') }}</p>
  </article>
  <p v-if="publicResources.length === 0" class="gld-public-feed-empty">Aucune ressource publique disponible pour le moment.</p>
</div>''',
    'temoignages': r'''<div class="gld-public-feed" aria-label="Témoignages publiés avec autorisation">
  <article class="gld-public-feed-card" v-for="item in publicTestimonies" :key="'testimony-'+(item.id || item.slug)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || 'Témoignage GLD' }}</h3><p>{{ item.summary || item.story || '' }}</p>
    <p class="gld-public-feed-meta">{{ item.use_pseudonym ? 'Témoignage partagé sous pseudonyme' : (item.person_display_name || '') }}</p>
  </article>
  <p v-if="publicTestimonies.length === 0" class="gld-public-feed-empty">Aucun témoignage autorisé n’est actuellement publié.</p>
</div>''',
    'actualites': r'''<div class="gld-public-feed" aria-label="Actualités publiées">
  <article class="gld-public-feed-card" v-for="item in publicNews" :key="'news-'+(item.id || item.slug)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || 'Actualité GLD' }}</h3><p>{{ item.summary || item.description || '' }}</p>
    <p class="gld-public-feed-meta">{{ [item.country_name, item.published_at].filter(Boolean).join(' · ') }}</p>
  </article>
  <article class="gld-public-feed-card" v-for="item in publicEvents" :key="'event-'+(item.id || item.slug)">
    <div class="gld-public-media" v-if="publicMediaItems(item).length">
      <template v-for="media in publicMediaItems(item)" :key="media.url">
        <img v-if="media.type === 'image'" :src="media.url" :alt="media.alt" loading="lazy">
        <video v-else-if="media.type === 'video'" :src="media.url" controls playsinline preload="metadata"></video>
        <a v-else :href="media.url" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>
      </template>
    </div>
    <h3>{{ item.title || 'Événement GLD' }}</h3><p>{{ item.description || '' }}</p>
    <p class="gld-public-feed-meta">{{ [item.venue, item.starts_at].filter(Boolean).join(' · ') }}</p>
  </article>
  <p v-if="publicNews.length === 0 && publicEvents.length === 0" class="gld-public-feed-empty">Aucune actualité ou aucun événement public pour le moment.</p>
</div>'''
}

for section, markup in feeds.items():
    pattern = re.compile(r'(<section\b(?=[^>]*\bid=["\']' + re.escape(section) + r'["\'])[^>]*>)', re.I)
    if len(pattern.findall(source)) != 1:
        raise SystemExit('GLD public publication feeds: section #' + section + ' not found exactly once.')
    source = pattern.sub(lambda match: match.group(1) + '\n' + markup, source, count=1)

mounted = '  loadGallery();'
if source.count(mounted) != 1:
    raise SystemExit('GLD public publication feeds: expected one gallery initialization call.')
source = source.replace(mounted, mounted + r'''
  loadPublicFeed('/api/v1/public/youth-activities', publicActivities);
  loadPublicFeed('/api/v1/public/courses', publicCourses);
  loadPublicFeed('/api/v1/public/missions', publicMissions);
  loadPublicFeed('/api/v1/public/projects', publicProjects);
  loadPublicFeed('/api/v1/resources', publicResources);
  loadPublicFeed('/api/v1/public/testimonies', publicTestimonies);
  loadPublicFeed('/api/v1/public/news', publicNews);
  loadPublicFeed('/api/v1/public/events', publicEvents);''', 1)

style += r'''

/* GLD_PUBLICATION_FEEDS_V1 */
/* GLD_PUBLIC_MEDIA_RENDER_V1 */
.gld-public-media{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:10px;margin:0 0 14px}
.gld-public-media img,.gld-public-media video{display:block;width:100%;max-height:260px;aspect-ratio:16/9;object-fit:cover;border-radius:10px;background:#eef2f7}
.gld-public-media a{display:inline-block;padding:9px 12px;border-radius:8px;background:#edf3fb;color:#234f85;font-weight:700}
.gld-public-feed{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:16px;margin:22px 0;min-width:0}
.gld-public-feed-card{min-width:0;padding:18px;border:1px solid #dfe6ef;border-radius:13px;background:#fff;box-shadow:0 3px 14px rgba(16,43,85,.05)}
.gld-public-feed-card h3{margin:0 0 8px;color:#102b55;font-size:1.05rem;line-height:1.35}
.gld-public-feed-card p{margin:0;color:#4b596c;overflow-wrap:anywhere}
.gld-public-feed-meta{margin-top:10px!important;font-size:.82rem;color:#667085!important}
.gld-public-feed-empty{grid-column:1/-1;margin:0;padding:14px 16px;border:1px dashed #cbd5e1;border-radius:10px;color:#667085;background:#f8fafc}
'''

app.write_text(source, encoding='utf-8')
css.write_text(style, encoding='utf-8')
print('GLD public publication feeds installed for youth activities, training, missions, projects, resources, testimonies, news and events.')
