/* ═══════════════════════════════════════════
   Camtel SOC — Shared App Shell
   Primary nav, theme persistence helpers, shared clock.
   Loaded as a classic (non-module) script by every page so it
   works the same whether the page's own script is a module
   (globe.html) or classic (map.html / submit.html / dashboard.html).

   Each page keeps its own toolbar + theme-toggle click handling
   (they're too different to force into one generic component, and
   map.html's toggle also has to resync Leaflet tiles / Chart.js
   colors) — this file only centralizes what's genuinely shared:
   the nav row, theme persistence, and the clock tick.
   ═══════════════════════════════════════════ */
(function (global) {
  'use strict';

  var THEME_KEY = 'soc-theme';

  var NAV_ITEMS = [
    {
      id: 'dashboard', href: '/', label: 'Dashboard',
      icon: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>'
    },
    {
      id: 'map', href: '/map', label: 'Map',
      icon: '<polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/>'
    },
    {
      id: 'globe', href: '/globe', label: 'Globe',
      icon: '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'
    },
    {
      id: 'submit', href: '/submit', label: 'Submit',
      icon: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>'
    }
  ];

  function getTheme() {
    try { return localStorage.getItem(THEME_KEY); } catch (e) { return null; }
  }
  function setTheme(value) {
    try { localStorage.setItem(THEME_KEY, value); } catch (e) { /* storage unavailable — theme just won't persist */ }
  }

  function iconSvg(pathData) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + pathData + '</svg>';
  }

  function renderNav(activeId) {
    return NAV_ITEMS.map(function (item) {
      var isActive = item.id === activeId;
      var cls = 'tb-btn' + (isActive ? ' active' : '');
      return '<a href="' + item.href + '" class="' + cls + '"' + (isActive ? ' aria-current="page"' : '') + '>' +
        iconSvg(item.icon) + '<span>' + item.label + '</span></a>';
    }).join('');
  }

  function mountNav(activeId, mountId) {
    var el = document.getElementById(mountId || 'shellNav');
    if (el) el.innerHTML = renderNav(activeId);
  }

  function startClock(elId) {
    var el = document.getElementById(elId || 'clock');
    if (!el) return null;
    function tick() {
      var d = new Date();
      el.textContent = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', second: '2-digit' }) +
        ' — ' + d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
    }
    tick();
    return setInterval(tick, 1000);
  }

  function notifyThemeChange(isDark) {
    document.dispatchEvent(new CustomEvent('socthemechange', { detail: { isDark: isDark } }));
  }

  // Renders a tiny inline trend line for KPI cards from a rolling array of numbers.
  // Returns an SVG string sized for a KPI card footer — caller sets innerHTML.
  function sparklineSvg(values, opts) {
    opts = opts || {};
    var w = opts.width || 64, h = opts.height || 20;
    if (!values || values.length < 2) {
      return '<svg class="sparkline" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '"></svg>';
    }
    var min = Math.min.apply(null, values), max = Math.max.apply(null, values);
    var range = max - min || 1;
    var step = w / (values.length - 1);
    var pts = values.map(function (v, i) {
      var x = i * step;
      var y = h - ((v - min) / range) * (h - 2) - 1;
      return x.toFixed(1) + ',' + y.toFixed(1);
    });
    var fillPts = '0,' + h + ' ' + pts.join(' ') + ' ' + w + ',' + h;
    return '<svg class="sparkline" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" preserveAspectRatio="none">' +
      '<polyline class="fill" points="' + fillPts + '"></polyline>' +
      '<polyline points="' + pts.join(' ') + '"></polyline>' +
      '</svg>';
  }

  // Rolling-history helper: push a value, cap length, return the array (for sparklines).
  function pushHistory(arr, value, max) {
    arr.push(value);
    if (arr.length > (max || 20)) arr.shift();
    return arr;
  }

  global.SocShell = {
    NAV_ITEMS: NAV_ITEMS,
    getTheme: getTheme,
    setTheme: setTheme,
    mountNav: mountNav,
    startClock: startClock,
    notifyThemeChange: notifyThemeChange,
    sparklineSvg: sparklineSvg,
    pushHistory: pushHistory,
    init: function (opts) {
      opts = opts || {};
      mountNav(opts.active, opts.navMount);
      if (opts.clock !== false) startClock(opts.clockId);
    }
  };
})(window);
