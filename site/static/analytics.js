/* Optional analytics: basic consent mode, no form values or search text. */
(() => {
  'use strict';
  const ID = 'G-3YKQN491FW';
  const KEY = 'ewb-analytics-consent-v1';
  const $ = id => document.getElementById(id);
  const notice = $('analytics-notice');
  if (!notice) return;

  let preference = null, loaded = false, enabled = false;
  try { preference = localStorage.getItem(KEY); } catch {}
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  const consent = allowed => ({
    analytics_storage: allowed ? 'granted' : 'denied',
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied'
  });
  gtag('consent', 'default', consent(false));

  function load() {
    if (loaded) return;
    enabled = true;
    loaded = true;
    gtag('consent', 'update', consent(true));
    gtag('js', new Date());
    // Explicit destination; no second GTM container or automatic duplicate page_view.
    gtag('config', ID, {
      send_page_view: true,
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      page_location: location.origin + location.pathname
    });
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(script);
  }
  function save(value) {
    preference = value;
    try { localStorage.setItem(KEY, value); } catch {}
  }
  $('analytics-allow').addEventListener('click', () => {
    save('allow'); notice.hidden = true; load();
  });
  $('analytics-deny').addEventListener('click', () => {
    save('deny'); notice.hidden = true;
    if (loaded) {
      enabled = false;
      gtag('consent', 'update', consent(false));
      // Removing a script cannot undo its execution. Reload without Google Analytics.
      location.reload();
    }
  });
  $('analytics-settings').addEventListener('click', () => {
    notice.hidden = !notice.hidden;
    if (!notice.hidden) $('analytics-deny').focus();
  });
  if (preference === 'allow') load();
  else if (preference !== 'deny') notice.hidden = false;

  const eventNames = new Set(['calculator_start','calculator_complete','site_search','chapter_navigation','support_open','support_qr_click','wechat_qr_click','scroll_depth']);
  const calculatorTypes = new Set(['compensation','tax','cashflow']);
  window.ewbTrack = (name, detail) => {
    if (!enabled || !eventNames.has(name)) return;
    const event = {send_to: ID};
    if ((name === 'calculator_start' || name === 'calculator_complete') && calculatorTypes.has(detail)) event.calculator_type = detail;
    if (name === 'scroll_depth' && [25,50,75,90].includes(detail)) event.percent_scrolled = detail;
    gtag('event', name, event);
  };

  const started = new Set();
  const forms = {'comp-form':'compensation','tax-form':'tax','cash-form':'cashflow'};
  document.addEventListener('input', e => {
    const form = e.target.closest('form');
    if (!form || !Object.hasOwn(forms, form.id) || started.has(form.id) || !enabled) return;
    started.add(form.id);
    window.ewbTrack('calculator_start', forms[form.id]);
  });
  document.addEventListener('click', e => {
    const a = e.target.closest('a');
    if (!a) return;
    if (a.classList.contains('footer-support')) window.ewbTrack('support_open');
    else if (a.classList.contains('support-code')) {
      if (a.getAttribute('href') === 'assets/wechat-contact.png') window.ewbTrack('wechat_qr_click');
      if (a.getAttribute('href') === 'assets/wechat-thanks.webp') window.ewbTrack('support_qr_click');
    } else if (a.closest('.pager') || a.classList.contains('nav-item')) window.ewbTrack('chapter_navigation');
  });

  const article = document.querySelector('.main.article .prose');
  const reached = new Set();
  let scheduled = false;
  function readDepth() {
    scheduled = false;
    if (!enabled || !article) return;
    const box = article.getBoundingClientRect();
    const progress = Math.max(0, Math.min(100, (innerHeight - box.top) / Math.max(1, box.height) * 100));
    for (const pct of [25,50,75,90]) {
      if (progress >= pct && !reached.has(pct)) {
        reached.add(pct);
        window.ewbTrack('scroll_depth', pct);
      }
    }
  }
  if (article) addEventListener('scroll', () => {
    if (!scheduled) { scheduled = true; requestAnimationFrame(readDepth); }
  }, {passive: true});
})();
