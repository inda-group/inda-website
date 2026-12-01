// Page transition. Three looks, chosen by html[data-pt] (set in Layout; try ?pt=shapes|curtain|fade):
//   shapes  – the four brand shapes grow out of the 2x2 grid and fill the screen, then shrink away
//   curtain – one ink panel with the mark slides up and off
//   fade    – the page fades and lifts slightly
// close over the page on an internal link click and open again on the next page.
// Skipped for reduced motion, new tabs, downloads, anchors on the same page and modifier clicks.
(() => {
  const d = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const OUT = { shapes: 560, curtain: 460, fade: 220 }[d.dataset.pt] || 480; // longest stripe: duration + last delay

  const open = () => {
    if (!d.classList.contains('pt-enter')) return;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      d.classList.add('pt-open');
      d.classList.remove('pt-enter');
      setTimeout(() => d.classList.remove('pt-open'), OUT + 250);
    }));
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', open); else open();
  setTimeout(() => d.classList.remove('pt-enter'), 1500); // never leave the page covered
  addEventListener('pageshow', (e) => { if (e.persisted) d.classList.remove('pt-enter', 'pt-close', 'pt-open'); });

  if (reduce) return;
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (a.target && a.target !== '_self') return;
    if (a.hasAttribute('download') || a.dataset.noTransition !== undefined) return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin || !/^(https?|file):$/.test(url.protocol)) return; // file: = local preview
    if (url.pathname === location.pathname && url.search === location.search) return; // same page / anchor
    if (/\.(pdf|zip|vcf|docx?|xlsx?|pptx?|png|jpe?g|mp4)$/i.test(url.pathname)) return;
    e.preventDefault();
    d.classList.add('pt-close');
    try { sessionStorage.setItem('inda-pt', '1'); } catch {}
    setTimeout(() => { location.href = url.href; }, OUT);
  });
})();
