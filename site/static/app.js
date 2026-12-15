(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const html = document.documentElement;
  $('theme').addEventListener('click', () => {
    html.dataset.theme = html.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('ewb-theme', html.dataset.theme); } catch {}
  });

  const drawer = $('drawer');
  const sidebar = $('sidebar');
  const dialog = $('search-dialog');
  const input = $('search-input');
  const results = $('search-results');
  const searchURL = new URL(document.body.dataset.root, document.baseURI);
  let index;

  if (sidebar) {
    drawer.querySelector('nav').insertAdjacentHTML('beforeend', sidebar.innerHTML);
    const active = sidebar.querySelector('[aria-current]');
    if (active) sidebar.scrollTop = active.offsetTop - sidebar.clientHeight / 2;
  }
  if (document.querySelector('.home')) {
    const links = document.querySelectorAll('.desktop a, #drawer a');
    function updateNav() {
      const hash = [...links].some(link => link.hash === location.hash) ? location.hash : '';
      for (const link of links) {
        if (link.hash === hash) link.setAttribute('aria-current', hash ? 'location' : 'page');
        else link.removeAttribute('aria-current');
      }
    }
    addEventListener('hashchange', updateNav);
    updateNav();
  }
  $('menu').addEventListener('click', () => drawer.showModal());
  for (const modal of [drawer, dialog]) {
    modal.querySelector('button').addEventListener('click', () => modal.close());
    modal.addEventListener('click', event => {
      if (event.target === modal || event.target.closest('a')) modal.close();
    });
  }

  function message(text) {
    const p = document.createElement('p');
    p.textContent = text;
    results.replaceChildren(p);
  }

  function search() {
    if (!index) return;
    const query = input.value.trim().toLowerCase();
    const terms = query.split(/\s+/);
    results.replaceChildren();
    if (!query) {
      message('常用搜索');
      for (const name of ['经济补偿计算器', '离职前行动清单', '离职现金流计算器', '离职决策表']) {
        const page = index.find(item => item.title === name && !item.page);
        if (page) addResult(page);
      }
      return;
    }
    const matches = [];
    for (const item of index) {
      const title = item.title.toLowerCase();
      const text = (item.page + ' ' + item.text).toLowerCase();
      if (!terms.every(term => title.includes(term) || text.includes(term))) continue;
      const score = terms.reduce((n, term) => n + (title.includes(term) ? 8 : 0) +
        (text.includes(term) ? 1 : 0), 0);
      matches.push({item, score});
    }
    matches.sort((a, b) => b.score - a.score);
    if (!matches.length) message('没找到，试试更短的关键词。');
    for (const {item} of matches.slice(0, 24)) addResult(item);
  }

  function addResult(item) {
    const link = document.createElement('a');
    link.href = new URL(item.url, searchURL).href;
    const title = document.createElement('strong');
    title.textContent = item.title;
    link.append(title);
    if (item.page) {
      const page = document.createElement('small');
      page.textContent = item.page;
      link.append(page);
    }
    results.append(link);
  }

  async function openSearch() {
    if (dialog.open) return;
    drawer.close();
    window.ewbTrack?.('site_search');
    dialog.showModal();
    input.select();
    if (!index) {
      message('正在加载目录…');
      try {
        const response = await fetch(searchURL);
        if (!response.ok) throw Error();
        index = await response.json();
      } catch {
        message('搜索暂不可用，请查看目录。');
        return;
      }
    }
    search();
  }

  $('search-open').addEventListener('click', openSearch);
  input.addEventListener('input', search);
  dialog.addEventListener('keydown', event => {
    if (event.key === 'Enter' && event.target === input && !event.isComposing) {
      results.querySelector('a')?.click();
    }
    if (!['ArrowUp', 'ArrowDown'].includes(event.key)) return;
    event.preventDefault();
    const links = [input, ...results.querySelectorAll('a')];
    const next = links.indexOf(event.target) + (event.key === 'ArrowDown' ? 1 : -1);
    links[(next + links.length) % links.length].focus();
  });
  document.addEventListener('keydown', event => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      openSearch();
    }
  });
  if (!/Mac|iPhone|iPad/.test(navigator.platform)) document.querySelector('kbd').textContent = 'Ctrl K';

  const local = document.querySelector('.local');
  local?.addEventListener('click', event => {
    if (event.target.closest('a')) local.open = false;
  });
  const sections = [...document.querySelectorAll('.toc a')].map(link => ({
    link, heading: $(link.hash.slice(1))
  }));
  if (sections.length) {
    let active;
    function followReading() {
      const limit = document.querySelector('header').offsetHeight + 50;
      const current = sections.findLast(section => section.heading.getBoundingClientRect().top <= limit);
      if (current === active) return;
      active?.link.removeAttribute('aria-current');
      active = current;
      if (!active) return;
      active.link.setAttribute('aria-current', 'location');
      const toc = active.link.parentElement;
      const y = active.link.offsetTop - toc.scrollTop;
      if (y < 0 || y + active.link.offsetHeight > toc.clientHeight) {
        toc.scrollTop = active.link.offsetTop - toc.clientHeight / 2;
      }
    }
    addEventListener('scroll', followReading, {passive: true});
    followReading();
  }
})();
