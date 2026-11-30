/* World Pulse — frontend. Reads data/news.json, updates itself every minute. */

const I18N = {
  en: {
    brand: 'WORLD PULSE', brand_sub: 'the world, in one screen', live: 'LIVE',
    ticker: 'BREAKING', eyebrow: 'INDEPENDENT NEWS AGGREGATOR · AUTO UPDATED',
    hero_title: 'The important things,<br>as they happen.',
    hero_sub: 'World headlines, scored by importance and refreshed every few minutes. No account. No clicking.',
    nav_world: 'World news', nav_tech: 'Technology',
    tech_hero: 'Technology,<br>as it happens.',
    tech_sub: 'Every important tech story from around the world — AI, chips, space, cyber and science. Updated automatically.',
    stories: 'STORIES', sources: 'SOURCES', last_update: 'LAST UPDATE',
    all: 'All', world: 'World', war: 'Conflict', economy: 'Economy', tech: 'Tech',
    politics: 'Politics', climate: 'Climate', society: 'Society',
    search: 'Search headlines...', sort_importance: 'Most important', sort_newest: 'Newest first',
    no_results: 'Nothing found. Try another search.', read: 'Read full story',
    top: 'TOP STORY', source: 'SOURCE', translated: 'Auto-translated',
    footer_note: 'From BBC, CNN, NYT, Guardian, Al Jazeera, TASS, RT, UN and more. Translations are automatic.',
    auto_on: 'Auto-update is on', refresh: 'Refresh now', connect: 'CONNECT WITH ME',
    theme_light: 'Switch to light theme', theme_dark: 'Switch to dark theme',
    just: 'just now', min: 'm ago', hour: 'h ago', day: 'd ago',
    cat: { world: 'WORLD', war: 'CONFLICT', economy: 'ECONOMY', tech: 'TECH', politics: 'POLITICS', climate: 'CLIMATE', society: 'SOCIETY' }
  },
  ru: {
    brand: 'МИРОВОЙ ПУЛЬС', brand_sub: 'мир на одном экране', live: 'В ЭФИРЕ',
    ticker: 'СРОЧНО', eyebrow: 'НЕЗАВИСИМЫЙ АГРЕГАТОР НОВОСТЕЙ · АВТООБНОВЛЕНИЕ',
    hero_title: 'Главное,<br>в момент события.',
    hero_sub: 'Мировые заголовки с оценкой важности и обновлением каждые несколько минут. Без регистрации и нажатий.',
    nav_world: 'Мировые новости', nav_tech: 'Технологии',
    tech_hero: 'Технологии,<br>в момент события.',
    tech_sub: 'Все важные технологические новости мира — ИИ, чипы, космос, кибербезопасность и наука. Обновляется автоматически.',
    stories: 'НОВОСТЕЙ', sources: 'ИСТОЧНИКОВ', last_update: 'ОБНОВЛЕНО',
    all: 'Все', world: 'Мир', war: 'Конфликты', economy: 'Экономика', tech: 'Технологии',
    politics: 'Политика', climate: 'Климат', society: 'Общество',
    search: 'Поиск по заголовкам...', sort_importance: 'По важности', sort_newest: 'Сначала новые',
    no_results: 'Ничего не найдено. Попробуйте другой запрос.', read: 'Читать полностью',
    top: 'ГЛАВНАЯ ТЕМА', source: 'ИСТОЧНИК', translated: 'Автоперевод',
    footer_note: 'BBC, CNN, NYT, Guardian, Al Jazeera, ТАСС, RT, ООН и другие. Перевод автоматический.',
    auto_on: 'Автообновление включено', refresh: 'Обновить сейчас', connect: 'СВЯЗАТЬСЯ СО МНОЙ',
    theme_light: 'Переключить на светлую тему', theme_dark: 'Переключить на тёмную тему',
    just: 'только что', min: 'мин назад', hour: 'ч назад', day: 'дн назад',
    cat: { world: 'МИР', war: 'КОНФЛИКТ', economy: 'ЭКОНОМИКА', tech: 'ТЕХНОЛОГИИ', politics: 'ПОЛИТИКА', climate: 'КЛИМАТ', society: 'ОБЩЕСТВО' }
  },
  ar: {
    brand: 'نبض العالم', brand_sub: 'العالم في شاشة واحدة', live: 'مباشر',
    ticker: 'عاجل', eyebrow: 'مجمع أخبار مستقل · تحديث تلقائي',
    hero_title: 'المهمّ،<br>لحظة حدوثه.',
    hero_sub: 'عناوين عالمية مُصنّفة حسب الأهمية، تتجدد كل دقائق. بلا تسجيل أو ضغطات.',
    nav_world: 'أخبار العالم', nav_tech: 'التقنية',
    tech_hero: 'التقنية،<br>لحظة حدوثها.',
    tech_sub: 'كل الأخبار التقنية المهمة حول العالم — الذكاء الاصطناعي، الرقائق، الفضاء، الأمن السيبراني والعلوم. تتجدد تلقائياً.',
    stories: 'الأخبار', sources: 'المصادر', last_update: 'آخر تحديث',
    all: 'الكل', world: 'العالم', war: 'الصراعات', economy: 'الاقتصاد', tech: 'التقنية',
    politics: 'السياسة', climate: 'المناخ', society: 'المجتمع',
    search: 'ابحث في العناوين...', sort_importance: 'الأكثر أهمية', sort_newest: 'الأحدث أولاً',
    no_results: 'لا توجد نتائج. جرّب بحثاً آخر.', read: 'اقرأ الخبر كاملاً',
    top: 'الخبر الرئيسي', source: 'المصدر', translated: 'ترجمة آلية',
    footer_note: 'من بي بي سي وسي إن إن ونيويورك تايمز والجزيرة وروسيا اليوم والأمم المتحدة وغيرها. الترجمة آلية.',
    auto_on: 'التحديث التلقائي مفعّل', refresh: 'تحديث الآن', connect: 'تواصل معي',
    theme_light: 'التبديل إلى الوضع الفاتح', theme_dark: 'التبديل إلى الوضع الداكن',
    just: 'الآن', min: 'د مضت', hour: 'س مضت', day: 'ي مضت',
    cat: { world: 'العالم', war: 'صراع', economy: 'اقتصاد', tech: 'تقنية', politics: 'سياسة', climate: 'مناخ', society: 'مجتمع' }
  }
};

const CATEGORIES = ['all', 'world', 'war', 'economy', 'tech', 'politics', 'climate', 'society'];

// One place to manage the owner's links. Empty URL = shown as a harmless chip
// until the real address is added (no broken links, no dead clicks).
const CONNECT_LINKS = [
  { key: 'instagram', label: 'Instagram', short: 'IG', url: '' },
  { key: 'tiktok', label: 'TikTok', short: 'TT', url: '' },
  { key: 'youtube', label: 'YouTube', short: 'YT', url: '' },
  { key: 'greenfrog', label: 'Green Frog app', short: 'GF', url: '' },
];
let lang = localStorage.getItem('wp-lang') || 'en';
const TECH_PAGE = document.body.dataset.page === 'tech';
let currentFilter = TECH_PAGE ? 'tech' : 'all';
let currentSort = 'score';
let searchTerm = '';
let articles = [];
let lastUpdated = '';
let theme = localStorage.getItem('wp-theme') || 'dark';
let relativeFormatter = null;

const $ = (selector) => document.querySelector(selector);
const escapeHtml = (value) => String(value == null ? '' : value).replace(/[&<>"']/g, (c) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
})[c]);
const safeUrl = (url) => /^https?:\/\//i.test(url || '') ? url : '#';
const safeImage = (url) => (/^https?:\/\//i.test(url || '') || /^data\/images\//i.test(url || '')) ? url : '';
const t = (key) => (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
const titleOf = (a) => (lang === 'ru' && a.title_ru) || (lang === 'ar' && a.title_ar) || a.title;
const summaryOf = (a) => {
  const value = (lang === 'ru' && a.summary_ru) || (lang === 'ar' && a.summary_ar) || (lang === 'en' && a.summary_en) || a.summary;
  if (value) return value;
  return lang === 'ar' ? `تقرير من ${a.domain}` : lang === 'ru' ? `Материал от ${a.domain}` : `Report from ${a.domain}`;
};

const SUN_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"></circle><path d="M12 2v2.2M12 19.8V22M2 12h2.2M19.8 12H22M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M19.1 4.9l-1.6 1.6M6.5 17.5l-1.6 1.6"></path></svg>';
const MOON_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"></path></svg>';

function applyTheme(next) {
  theme = next;
  localStorage.setItem('wp-theme', next);
  document.documentElement.dataset.theme = next;
  const btn = $('#theme-toggle');
  if (btn) {
    btn.innerHTML = next === 'light' ? SUN_ICON : MOON_ICON;
    const label = t(next === 'light' ? 'theme_dark' : 'theme_light');
    btn.setAttribute('aria-label', label);
    btn.title = label;
  }
}

function setLang(next) {
  lang = next;
  localStorage.setItem('wp-lang', next);
  document.documentElement.lang = next;
  document.documentElement.dir = next === 'ar' ? 'rtl' : 'ltr';
  relativeFormatter = null;
  applyTheme(theme);
  document.title = TECH_PAGE ? `${t('nav_tech')} — ${t('brand')}` : `${t('brand')} — ${t('brand_sub')}`;

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const value = t(el.dataset.i18n);
    if (['hero_title', 'hero_sub', 'tech_hero'].includes(el.dataset.i18n)) el.innerHTML = value;
    else el.textContent = value;
  });
  document.querySelectorAll('[data-i18n-ph]').forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
  document.querySelectorAll('.lang-btn').forEach((btn) => btn.classList.toggle('active', btn.dataset.lang === next));
  render();
}

function relativeTime(iso) {
  if (!iso) return '—';
  const diff = (Date.now() - new Date(iso).getTime()) / 60000;
  if (!isFinite(diff)) return '—';
  if (!relativeFormatter) {
    try { relativeFormatter = new Intl.RelativeTimeFormat(lang, { numeric: 'auto', style: 'short' }); }
    catch (err) { relativeFormatter = null; }
  }
  if (relativeFormatter) {
    if (diff < 1) return relativeFormatter.format(0, 'minute');
    if (diff < 60) return relativeFormatter.format(-Math.floor(diff), 'minute');
    if (diff < 1440) return relativeFormatter.format(-Math.floor(diff / 60), 'hour');
    return relativeFormatter.format(-Math.floor(diff / 1440), 'day');
  }
  if (diff < 1) return t('just');
  if (diff < 60) return `${Math.floor(diff)} ${t('min')}`;
  if (diff < 1440) return `${Math.floor(diff / 60)} ${t('hour')}`;
  return `${Math.floor(diff / 1440)} ${t('day')}`;
}

function clockLocale() {
  return lang === 'ru' ? 'ru-RU' : lang === 'ar' ? 'ar-EG-u-ca-gregory' : 'en-GB';
}

function formatClock(iso) {
  if (!iso) return '--:--';
  return new Date(iso).toLocaleTimeString(clockLocale(), { hour: '2-digit', minute: '2-digit' });
}

function visibleArticles() {
  const term = searchTerm.trim().toLowerCase();
  return articles
    .filter((a) => currentFilter === 'all' || a.category === currentFilter)
    .filter((a) => !term || [a.title, a.title_ru, a.title_ar, a.summary, a.summary_ru, a.summary_ar, a.domain].some((v) => (v || '').toLowerCase().includes(term)))
    .sort((a, b) => currentSort === 'date' ? b.date.localeCompare(a.date) : b.score - a.score || b.date.localeCompare(a.date));
}

function media(a, className) {
  const imageUrl = safeImage(a.image);
  const image = imageUrl ? `<img src="${escapeHtml(imageUrl)}" alt="" loading="lazy" onerror="this.style.display='none'">` : '';
  return `<div class="${className}"><span class="cat-tag ${escapeHtml(a.category)}">${escapeHtml(t('cat')[a.category] || a.category)}</span>${image}</div>`;
}

function renderLead() {
  const el = $('#lead');
  if (!articles.length) { el.classList.add('hidden'); return; }
  const a = articles[0];
  el.classList.remove('hidden');
  el.innerHTML = `
    ${media(a, 'lead-visual')}
    <div class="lead-body">
      <span class="badge"><span class="live-dot"></span>${escapeHtml(t('top'))}</span>
      <h2>${escapeHtml(titleOf(a))}</h2>
      <p class="lead-summary">${escapeHtml(summaryOf(a))}</p>
      <p class="lead-meta">${escapeHtml(a.domain)} · ${escapeHtml(relativeTime(a.date))} · ${escapeHtml(a.country || t('world'))}</p>
      <div class="lead-foot">
        <a class="read-link" href="${safeUrl(a.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t('read'))} <span aria-hidden="true">↗</span></a>
        <span class="score-pill">${escapeHtml(t('sort_importance'))}: ${a.score}</span>
      </div>
    </div>`;
}

function renderTicker() {
  const items = articles.slice(0, 8);
  const html = items.map((a) => `<a href="${safeUrl(a.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(titleOf(a))}</a>`).join('');
  $('#ticker').innerHTML = items.length ? html + html : '';
}

function renderFilters() {
  $('#filters').innerHTML = CATEGORIES.map((cat) =>
    `<button type="button" class="filter-btn ${cat === currentFilter ? 'active' : ''}" data-filter="${cat}">${escapeHtml(t(cat))}</button>`
  ).join('');
  $('#filters').querySelectorAll('button').forEach((btn) => {
    btn.addEventListener('click', () => { currentFilter = btn.dataset.filter; render(); });
  });
}

function renderCards() {
  const list = visibleArticles();
  $('#empty').classList.toggle('hidden', list.length > 0);
  $('#grid').innerHTML = list.map((a) => {
    const missing = lang !== 'en' && !a[`title_${lang}`];
    const chip = missing ? `<span class="original-chip">${escapeHtml((a.language || 'en').toUpperCase())}</span>` : '';
    return `
    <article class="card">
      <a href="${safeUrl(a.url)}" target="_blank" rel="noopener noreferrer" aria-label="${escapeHtml(titleOf(a))}">
        ${media(a, 'card-media')}
        <div class="card-body">
          <h3>${chip}${escapeHtml(titleOf(a))}</h3>
          <p class="card-summary">${escapeHtml(summaryOf(a))}</p>
          <div class="card-foot">
            <span class="src">${escapeHtml(t('source'))}: ${escapeHtml(a.domain)}</span>
            <span class="heat"><span class="heat-bar"><span style="width:${a.score}%"></span></span>${a.score}</span>
          </div>
          <div class="card-foot" style="margin-top:7px"><span>${escapeHtml(relativeTime(a.date))}</span><span>${a.sources > 1 ? '×' + a.sources : ''}</span></div>
        </div>
      </a>
    </article>`;
  }).join('');
}

function renderStats() {
  $('#stat-stories').textContent = articles.length || '—';
  $('#stat-sources').textContent = new Set(articles.map((a) => a.domain)).size || '—';
  $('#stat-updated').textContent = formatClock(lastUpdated);
}

function renderConnect() {
  const box = $('#connect-links');
  if (!box) return;
  box.innerHTML = CONNECT_LINKS.map((link) => {
    const safe = /^https?:\/\//i.test(link.url) ? link.url : '';
    if (!safe) return `<span class="connect-link pending" title="${escapeHtml(link.label)}">${escapeHtml(link.short)}</span>`;
    return `<a class="connect-link" href="${escapeHtml(safe)}" target="_blank" rel="noopener noreferrer" aria-label="${escapeHtml(link.label)}" title="${escapeHtml(link.label)}">${escapeHtml(link.short)}</a>`;
  }).join('');
}

function render() {
  setLangStringsOnly();
  renderFilters();
  renderLead();
  renderTicker();
  renderCards();
  renderStats();
  renderConnect();
}

function setLangStringsOnly() {
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const value = t(el.dataset.i18n);
    if (['hero_title', 'hero_sub', 'tech_hero'].includes(el.dataset.i18n)) el.innerHTML = value;
    else el.textContent = value;
  });
  document.querySelectorAll('[data-i18n-ph]').forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
  document.title = TECH_PAGE ? `${t('nav_tech')} — ${t('brand')}` : `${t('brand')} — ${t('brand_sub')}`;
}

async function loadNews(force = false) {
  const file = TECH_PAGE ? 'data/tech.json' : 'data/news.json';
  const url = `${file}${force ? '?t=' + Date.now() : ''}`;
  try {
    const response = await fetch(url, { cache: 'no-store' });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (data.updated_at !== lastUpdated || force) {
      lastUpdated = data.updated_at;
      articles = data.articles || [];
      render();
    }
  } catch (err) {
    const inline = TECH_PAGE ? window.TECH_DATA : window.NEWS_DATA;
    if (inline && !articles.length) {
      lastUpdated = inline.updated_at;
      articles = inline.articles || [];
      render();
    }
    console.warn('News load failed (showing cached copy):', err);
  }
}

function init() {
  if (TECH_PAGE) {
    $('#filters').classList.add('hidden');
    document.body.classList.add('tech-page');
  }
  document.querySelectorAll('.lang-btn').forEach((btn) => btn.addEventListener('click', () => setLang(btn.dataset.lang)));

  // Language/theme are saved in localStorage. Keep the other open tab in sync
  // when you switch here, so checking World and Technology never looks stuck.
  window.addEventListener('storage', (event) => {
    if (event.key === 'wp-lang' && event.newValue && event.newValue !== lang) setLang(event.newValue);
    if (event.key === 'wp-theme' && event.newValue && event.newValue !== theme) applyTheme(event.newValue);
  });

  $('#theme-toggle').addEventListener('click', () => applyTheme(theme === 'dark' ? 'light' : 'dark'));
  $('#search').addEventListener('input', (event) => { searchTerm = event.target.value; renderCards(); });
  $('#sort').addEventListener('change', (event) => { currentSort = event.target.value; renderCards(); });
  $('#refresh').addEventListener('click', () => loadNews(true));

  setInterval(() => {
    $('#clock').textContent = new Date().toLocaleTimeString(clockLocale());
  }, 1000);

  // Re-check every minute; the page only re-renders when the file changed.
  setInterval(() => loadNews(true), 60_000);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) return;
    const savedLang = localStorage.getItem('wp-lang');
    if (savedLang && savedLang !== lang) setLang(savedLang);
    loadNews(true);
  });

  setLang(lang);
  loadNews(true);
}

init();
