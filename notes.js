(() => {
  'use strict';

  /* ========================================================================
     1. Interactive WebGIS Topographic Elevation Mesh (Hero Canvas)
     ======================================================================== */
  const canvas = document.getElementById('terrain-canvas');
  const hero = canvas?.closest('.hero');
  const coordEl = document.getElementById('coord-readout');

  if (canvas && hero) {
    const ctx = canvas.getContext('2d');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let width = 0;
    let height = 0;
    let dpr = 1;
    let pointer = { x: 0.72, y: 0.48, active: false };
    let smoothPtr = { x: 0.72, y: 0.48 };
    let visible = true;
    let rafId = 0;
    let time = 0;

    function palette() {
      const light = document.documentElement.dataset.theme === 'light';
      return light
        ? {
            base: [2, 132, 199],
            peak: [79, 70, 229],
            alphaMin: 0.14,
            alphaMax: 0.56,
            fill: 'rgba(244, 247, 251, 0.72)',
          }
        : {
            base: [56, 189, 248],
            peak: [129, 140, 248],
            alphaMin: 0.13,
            alphaMax: 0.68,
            fill: 'rgba(13, 19, 34, 0.78)',
          };
    }

    function resize() {
      const rect = hero.getBoundingClientRect();
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = Math.max(1, Math.floor(rect.width));
      height = Math.max(1, Math.floor(rect.height));
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw(time);
    }

    function elevation(nx, ny, t) {
      // Twin topographic ridges + subtle ambient drift + interactive cursor peak
      const ridge1 = Math.exp(-((nx - 0.68) ** 2 / 0.042 + (ny - 0.46) ** 2 / 0.095));
      const ridge2 = 0.56 * Math.exp(-((nx - 0.44) ** 2 / 0.032 + (ny - 0.64) ** 2 / 0.085));
      const wave = 0.11 * Math.sin(nx * 7.5 + t * 0.85 + ny * 3.1) * Math.cos(ny * 4.2 - t * 0.5);
      const dx = nx - smoothPtr.x;
      const dy = ny - smoothPtr.y;
      const dist2 = dx * dx * 1.4 + dy * dy;
      const ripple = (pointer.active ? 0.46 : 0.18) * Math.exp(-dist2 / 0.022) * (1 + 0.18 * Math.cos(Math.sqrt(dist2) * 26 - t * 3.2));
      return ridge1 + ridge2 + wave + ripple;
    }

    function draw(t) {
      if (!ctx || !width || !height) return;
      const pal = palette();
      ctx.clearRect(0, 0, width, height);

      const rows = 22;
      const cols = 68;
      const startX = -48;
      const spanX = width + 96;
      const topPad = height * 0.28;
      const rowGap = (height * 0.76) / rows;

      for (let j = 0; j < rows; j++) {
        const ny = j / (rows - 1);
        const depthFade = 0.32 + 0.68 * Math.sin(ny * Math.PI * 0.88 + 0.12);
        const shiftX = (ny - 0.5) * 34;

        ctx.beginPath();
        let maxElev = 0;
        for (let i = 0; i <= cols; i++) {
          const nx = i / cols;
          const e = elevation(nx, ny, t);
          if (e > maxElev) maxElev = e;
          const x = startX + nx * spanX + shiftX;
          const y = topPad + j * rowGap - e * (height * 0.34);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }

        // Subtle horizon occlusion fill for crisp 3D ridge depth
        ctx.save();
        ctx.lineTo(startX + spanX + shiftX, height + 20);
        ctx.lineTo(startX + shiftX, height + 20);
        ctx.closePath();
        ctx.fillStyle = pal.fill;
        ctx.fill();
        ctx.restore();

        const blend = Math.min(1, Math.max(0, (maxElev - 0.35) * 0.85));
        const r = Math.round(pal.base[0] + (pal.peak[0] - pal.base[0]) * blend);
        const g = Math.round(pal.base[1] + (pal.peak[1] - pal.base[1]) * blend);
        const b = Math.round(pal.base[2] + (pal.peak[2] - pal.base[2]) * blend);
        const a = (pal.alphaMin + (pal.alphaMax - pal.alphaMin) * depthFade * (0.55 + 0.45 * blend)).toFixed(3);

        ctx.strokeStyle = `rgba(${r},${g},${b},${a})`;
        ctx.lineWidth = j % 4 === 0 ? 1.35 : 0.9;
        ctx.stroke();
      }
    }

    function tick() {
      if (!visible || reducedMotion) {
        rafId = 0;
        return;
      }
      time += 0.016;
      smoothPtr.x += (pointer.x - smoothPtr.x) * 0.09;
      smoothPtr.y += (pointer.y - smoothPtr.y) * 0.09;
      draw(time);
      rafId = requestAnimationFrame(tick);
    }

    hero.addEventListener('pointermove', (e) => {
      const rect = hero.getBoundingClientRect();
      const nx = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
      const ny = Math.min(1, Math.max(0, (e.clientY - rect.top) / rect.height));
      pointer = { x: nx, y: ny, active: true };
      if (coordEl) {
        const elev = (96 + elevation(nx, ny, time) * 185).toFixed(1);
        const lon = (104.02 + nx * 0.14).toFixed(2);
        const lat = (30.61 + (1 - ny) * 0.11).toFixed(2);
        coordEl.textContent = `${lat}°N ${lon}°E · ELEV ${elev}m`;
      }
      if (reducedMotion) {
        smoothPtr = { x: nx, y: ny };
        draw(time);
      }
    });

    hero.addEventListener('pointerleave', () => {
      pointer.active = false;
    });

    window.addEventListener('resize', resize);
    window.addEventListener('alanwhy:theme', () => draw(time));

    if ('IntersectionObserver' in window) {
      new IntersectionObserver((entries) => {
        visible = entries[0]?.isIntersecting ?? true;
        if (visible && !rafId && !reducedMotion) rafId = requestAnimationFrame(tick);
      }).observe(hero);
    }

    resize();
    if (!reducedMotion) rafId = requestAnimationFrame(tick);
  }

  /* ========================================================================
     2. Cursor-Aware Spotlight Effect for Bento Project Cards
     ======================================================================== */
  const worksGrid = document.getElementById('works-grid');
  if (worksGrid) {
    const cards = [...worksGrid.querySelectorAll('.work')];
    worksGrid.addEventListener('pointermove', (e) => {
      for (const card of cards) {
        const rect = card.getBoundingClientRect();
        card.style.setProperty('--mx', `${e.clientX - rect.left}px`);
        card.style.setProperty('--my', `${e.clientY - rect.top}px`);
      }
    });
  }

  /* ========================================================================
     3. Articles Search, Custom Topic Popover & Quick Chip Filter
     ======================================================================== */
  const notesSection = document.getElementById('notes');
  if (!notesSection) return;

  const rows = [...notesSection.querySelectorAll('.row')];
  const rowMeta = rows.map((el) => {
    const titleEl = el.querySelector('.row-title');
    const rawTitle = titleEl ? titleEl.textContent : '';
    const topic = el.dataset.topic || el.querySelector('.tag')?.textContent || '';
    const timeText = el.querySelector('time')?.textContent || '';
    return {
      el,
      titleEl,
      rawTitle,
      topic,
      haystack: `${rawTitle} ${topic} ${timeText}`.toLowerCase(),
    };
  });

  const searchInput = document.getElementById('search-input');
  const searchClear = document.getElementById('search-clear');
  const jumpSearch = document.getElementById('jump-search');
  const notesCount = document.getElementById('notes-count');
  const filterStatus = document.getElementById('filter-status');
  const resetInline = document.getElementById('reset-inline');
  const emptyBox = document.getElementById('empty');
  const emptyTitle = document.getElementById('empty-title');
  const emptyReset = document.getElementById('empty-reset');
  const moreBtn = document.getElementById('more-btn');
  const archiveList = document.getElementById('archive-list');

  const dropdown = document.getElementById('topic-dropdown');
  const trigger = document.getElementById('topic-trigger');
  const triggerLabel = document.getElementById('topic-trigger-label');
  const triggerCount = document.getElementById('topic-trigger-count');
  const popover = document.getElementById('topic-popover');
  const topicFilterInput = document.getElementById('topic-filter-input');
  const topicOptions = [...popover.querySelectorAll('.topic-opt')];
  const quickChips = [...document.querySelectorAll('#chip-rail .chip')];

  const DEFAULT_LIMIT = 15;
  let limit = DEFAULT_LIMIT;
  let activeTopic = '';
  let focusedIndex = -1;

  const topicCountMap = new Map();
  for (const opt of topicOptions) {
    topicCountMap.set(opt.dataset.topic || '', opt.querySelector('.topic-opt-count')?.textContent || '');
  }

  function renderHighlightedTitle(el, text, words) {
    if (!el) return;
    if (!words.length) {
      if (el.firstChild?.nodeType !== 3 || el.childNodes.length !== 1 || el.textContent !== text) {
        el.textContent = text;
      }
      return;
    }
    const escaped = words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|');
    const regex = new RegExp(`(${escaped})`, 'gi');
    const parts = text.split(regex);
    const frag = document.createDocumentFragment();
    for (let i = 0; i < parts.length; i++) {
      const part = parts[i];
      if (!part) continue;
      if (i % 2 === 1) {
        const mark = document.createElement('mark');
        mark.textContent = part;
        frag.appendChild(mark);
      } else {
        frag.appendChild(document.createTextNode(part));
      }
    }
    el.textContent = '';
    el.appendChild(frag);
  }

  function syncTopicControls() {
    const label = activeTopic || '全部主题';
    triggerLabel.textContent = label;
    triggerCount.textContent = topicCountMap.get(activeTopic) || String(rows.length);
    trigger.classList.toggle('has-topic', Boolean(activeTopic));

    for (const opt of topicOptions) {
      const isSelected = (opt.dataset.topic || '') === activeTopic;
      opt.classList.toggle('active', isSelected);
      opt.setAttribute('aria-selected', String(isSelected));
    }
    for (const chip of quickChips) {
      chip.classList.toggle('active', (chip.dataset.topic || '') === activeTopic);
    }
  }

  function show(resetLimit = false) {
    if (resetLimit) limit = DEFAULT_LIMIT;
    const rawQuery = searchInput.value.trim();
    const words = rawQuery ? rawQuery.toLowerCase().split(/\s+/).filter(Boolean) : [];
    const hasFilter = Boolean(rawQuery || activeTopic);

    let matched = 0;
    for (const item of rowMeta) {
      const okTopic = !activeTopic || item.topic === activeTopic;
      const okQuery = words.every((w) => item.haystack.includes(w));
      const ok = okTopic && okQuery;
      if (ok) {
        matched++;
        item.el.hidden = matched > limit;
        if (!item.el.hidden) {
          renderHighlightedTitle(item.titleEl, item.rawTitle, words);
        }
      } else {
        item.el.hidden = true;
      }
    }

    // Strictly update ONLY #notes-count (never #projects-count)
    notesCount.textContent = String(matched);
    searchClear.hidden = !searchInput.value;
    resetInline.hidden = !hasFilter;

    if (hasFilter) {
      filterStatus.hidden = false;
      filterStatus.textContent = activeTopic
        ? `专题「${activeTopic}」· 共 ${matched} / ${rows.length} 篇`
        : `命中 ${matched} / ${rows.length} 篇`;
    } else {
      filterStatus.hidden = true;
    }

    archiveList.hidden = matched === 0;
    emptyBox.hidden = matched !== 0;
    if (matched === 0) {
      emptyTitle.textContent = rawQuery
        ? `没有找到包含「${rawQuery}」的文章`
        : `专题「${activeTopic}」下暂无匹配文章`;
    }

    if (matched > limit) {
      moreBtn.hidden = false;
      moreBtn.textContent = `展开其余 ${matched - limit} 篇 ↓`;
    } else if (limit === Infinity && matched > DEFAULT_LIMIT) {
      moreBtn.hidden = false;
      moreBtn.textContent = '收起文章列表 ↑';
    } else {
      moreBtn.hidden = true;
    }

    syncTopicControls();

    const state = new URLSearchParams();
    if (searchInput.value) state.set('q', searchInput.value);
    if (activeTopic) state.set('topic', activeTopic);
    if (limit > DEFAULT_LIMIT) state.set('all', '1');
    history.replaceState(null, '', location.pathname + (state.size ? '?' + state : '') + location.hash);
  }

  function openPopover() {
    popover.hidden = false;
    trigger.setAttribute('aria-expanded', 'true');
    topicFilterInput.value = '';
    filterTopicOptions('');
    focusedIndex = topicOptions.findIndex((o) => (o.dataset.topic || '') === activeTopic);
    updatePopoverFocus();
    requestAnimationFrame(() => topicFilterInput.focus());
  }

  function closePopover(returnFocus = false) {
    if (popover.hidden) return;
    popover.hidden = true;
    trigger.setAttribute('aria-expanded', 'false');
    focusedIndex = -1;
    updatePopoverFocus();
    if (returnFocus) trigger.focus();
  }

  function visibleOptions() {
    return topicOptions.filter((o) => !o.hidden);
  }

  function filterTopicOptions(query) {
    const q = query.trim().toLowerCase();
    for (const opt of topicOptions) {
      const name = (opt.dataset.topic || '全部主题').toLowerCase();
      opt.hidden = Boolean(q && !name.includes(q));
    }
    const vis = visibleOptions();
    focusedIndex = vis.length ? 0 : -1;
    updatePopoverFocus();
  }

  function updatePopoverFocus() {
    const vis = visibleOptions();
    for (const opt of topicOptions) opt.classList.remove('is-focused');
    if (focusedIndex >= 0 && vis[focusedIndex]) {
      vis[focusedIndex].classList.add('is-focused');
      vis[focusedIndex].scrollIntoView({ block: 'nearest' });
    }
  }

  function selectTopic(topic) {
    activeTopic = topic || '';
    closePopover(false);
    show(true);
  }

  function resetAll() {
    searchInput.value = '';
    activeTopic = '';
    closePopover(false);
    show(true);
  }

  // Event bindings
  trigger.addEventListener('click', () => {
    if (popover.hidden) openPopover();
    else closePopover(false);
  });

  topicFilterInput.addEventListener('input', () => {
    filterTopicOptions(topicFilterInput.value);
  });

  popover.addEventListener('keydown', (e) => {
    const vis = visibleOptions();
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      closePopover(true);
    } else if (e.key === 'ArrowDown' && vis.length) {
      e.preventDefault();
      focusedIndex = (focusedIndex + 1) % vis.length;
      updatePopoverFocus();
    } else if (e.key === 'ArrowUp' && vis.length) {
      e.preventDefault();
      focusedIndex = (focusedIndex - 1 + vis.length) % vis.length;
      updatePopoverFocus();
    } else if (e.key === 'Enter' && focusedIndex >= 0 && vis[focusedIndex]) {
      e.preventDefault();
      selectTopic(vis[focusedIndex].dataset.topic || '');
    }
  });

  for (const opt of topicOptions) {
    opt.addEventListener('click', () => selectTopic(opt.dataset.topic || ''));
  }

  for (const chip of quickChips) {
    chip.addEventListener('click', () => selectTopic(chip.dataset.topic || ''));
  }

  // Clicking a tag badge on an article row filters directly by that topic
  archiveList.addEventListener('click', (e) => {
    const tag = e.target.closest('.tag');
    if (!tag) return;
    const row = tag.closest('.row');
    if (!row) return;
    e.preventDefault();
    selectTopic(row.dataset.topic || tag.textContent.trim());
    notesSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  document.addEventListener('click', (e) => {
    if (!popover.hidden && !dropdown.contains(e.target)) {
      closePopover(false);
    }
  });

  searchInput.addEventListener('input', () => show(true));
  searchClear.addEventListener('click', () => {
    searchInput.value = '';
    show(true);
    searchInput.focus();
  });

  resetInline.addEventListener('click', resetAll);
  emptyReset.addEventListener('click', () => {
    resetAll();
    searchInput.focus();
  });

  jumpSearch?.addEventListener('click', () => {
    notesSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    setTimeout(() => searchInput.focus({ preventScroll: true }), 240);
  });

  moreBtn.addEventListener('click', () => {
    if (limit === Infinity) {
      limit = DEFAULT_LIMIT;
      show(false);
      notesSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    const lastVisible = rows.filter((r) => !r.hidden).at(-1);
    limit = Infinity;
    show(false);
    rows.slice(rows.indexOf(lastVisible) + 1).find((r) => !r.hidden)?.focus();
  });

  document.addEventListener('keydown', (e) => {
    const inField = e.target === searchInput || e.target === topicFilterInput;
    if ((e.key === '/' && !e.ctrlKey && !e.metaKey && !inField) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) {
      e.preventDefault();
      notesSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      searchInput.focus({ preventScroll: true });
      searchInput.select();
    } else if (e.key === 'Escape') {
      if (!popover.hidden) {
        closePopover(true);
      } else if (searchInput.value || activeTopic) {
        resetAll();
        searchInput.blur();
      } else if (inField) {
        searchInput.blur();
      }
    }
  });

  // Restore URL query state
  const saved = new URLSearchParams(location.search);
  searchInput.value = saved.get('q') || '';
  activeTopic = saved.get('topic') || '';
  if (activeTopic && !topicCountMap.has(activeTopic)) activeTopic = '';
  if (saved.has('all')) limit = Infinity;

  show(false);
})();
