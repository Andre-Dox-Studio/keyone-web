(() => {
  'use strict';
  function resolveLegacyLink() {
    const key = location.hash.slice(1);
    // The former one-page links should keep working after the switch to pages.
    const menuKey = key === 'finder-manager' ? 'projekty' : key;
    if (['sluzby', 'projekty', 'kontakt'].includes(menuKey)) {
      const link = document.querySelector(`.studio-nav [data-legacy-section="${menuKey}"]`);
      if (link) {
        const to = new URL(link.getAttribute('href'), location.origin);
        if (to.origin === location.origin && to.pathname !== location.pathname) {
          to.search = location.search;
          to.hash = key;
          location.replace(to.href);
          return;
        }
      }
    }
    if (key === 'finder-manager') {
      const target = document.getElementById('finder-manager');
      const detail = target?.closest('details');
      if (detail && !detail.open) {
        detail.open = true;
        requestAnimationFrame(() => target.scrollIntoView({block:'start'}));
      }
    }
  }
  resolveLegacyLink();
  window.addEventListener('hashchange', resolveLegacyLink);
})();
