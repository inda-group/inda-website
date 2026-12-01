// Opens the booking modal from any [data-book] link; pre-selects the topic from the current page.
(() => {
  const dlg = document.querySelector('[data-book-dialog]');
  if (!dlg || typeof dlg.showModal !== 'function') return; // old browsers: links go to the contact page
  const form = dlg.querySelector('[data-book-form]');
  const wrap = dlg.querySelector('[data-book-form-wrap]');
  const done = dlg.querySelector('[data-book-done]');
  const err = dlg.querySelector('[data-book-error]');
  const title = dlg.querySelector('#bk-title');
  const intro = dlg.querySelector('.bk__intro');
  const btn = form.querySelector('button[type="submit"]');
  const select = form.querySelector('select[name="interest"]');
  let opener = null;

  const topicFromPage = () => {
    const p = location.pathname;
    const map = [['/products/infactoring', 'infactoring'], ['/products/inshipping', 'inshipping'], ['/products/retail-assistant', 'retail-assistant'],
      ['/services/sap', 'sap'], ['/who-we-work-with/enterprises-on-sap', 'sap'], ['/services/project-management', 'pmaas'], ['/services/uat-testing', 'pmaas'],
      ['/services/it-outsourcing', 'outsourcing'], ['/who-we-work-with/integrators', 'outsourcing'], ['/careers', ''],
      ['/services/', 'core-banking'], ['/banking', 'core-banking'], ['/who-we-work-with/banks', 'core-banking']];
    const hit = map.find(([k]) => p.includes(k));
    return hit ? hit[1] : '';
  };

  const open = (kind, from) => {
    opener = from;
    form.reset(); err.hidden = true; done.hidden = true; wrap.hidden = false;
    btn.disabled = false; btn.textContent = btn.dataset.send;
    form.elements.type.value = kind;
    title.textContent = title.dataset['title' + (kind === 'demo' ? 'Demo' : 'Call')];
    intro.textContent = intro.dataset['intro' + (kind === 'demo' ? 'Demo' : 'Call')];
    const key = topicFromPage();
    const opt = key && select.querySelector(`option[data-key="${key}"]`);
    select.value = opt ? opt.value : '';
    document.documentElement.classList.add('bk-open');
    dlg.showModal();
    form.elements.name.focus();
  };
  const close = () => dlg.open && dlg.close();
  dlg.addEventListener('close', () => {
    document.documentElement.classList.remove('bk-open');
    if (opener && document.contains(opener)) opener.focus();
  });
  dlg.addEventListener('click', (e) => { if (e.target === dlg) close(); }); // click on the backdrop
  dlg.querySelectorAll('[data-book-close]').forEach((b) => b.addEventListener('click', close));

  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-book]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    open(a.dataset.book === 'demo' ? 'demo' : 'call', a);
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    err.hidden = true;
    if (!form.checkValidity()) { form.reportValidity(); return; }
    btn.disabled = true; btn.textContent = btn.dataset.sending;
    try {
      const r = await fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) throw new Error(j.error || r.status);
      wrap.hidden = true; done.hidden = false; done.focus();
    } catch {
      err.hidden = false; btn.disabled = false; btn.textContent = btn.dataset.send;
    }
  });
})();
