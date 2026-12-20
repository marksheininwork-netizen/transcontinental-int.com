(() => {
  'use strict';
  if (new URLSearchParams(location.search).get('delivery-check') === '1') {
    const qa = document.querySelector('#contact-form');
    if (qa) qa.hidden = false;
    // Leave the existing dedicated test script in charge of the fake fields.
    if (qa) qa.querySelector('button[type="submit"]').disabled = false;
    return;
  }
  const form = document.querySelector('form[data-wholewren-contact]');
  if (!form) return;
  const button = form.querySelector('button[type="submit"]');
  const status = form.querySelector('[data-wholewren-status]');
  const challenge = form.querySelector('[data-wholewren-challenge]');
  if (!button || !status || !challenge) return;

  const route = { site: 'transcontinental-int.com', action: 'tcl_contact' };
  const endpoint = 'https://contact-relay-check.marksheininwork.workers.dev/live-contact';
  const sitekey = '0x4AAAAAAG5QMCdHiihB0rko';
  let previous, verification, turnstileLoader, busy = false;
  const fixture = {
    name: 'Wholewren QA', email: 'fixture@example.test',
    message: 'Synthetic website contact test. No reply needed.'
  };
  const get = (data, key) => String(data.get(key) || '').trim();
  function read() {
    const fields = new FormData(form);
    const name = get(fields, 'name') || [get(fields, 'first'), get(fields, 'last')].filter(Boolean).join(' ');
    const email = get(fields, 'email');
    const phone = get(fields, 'phone');
    const company = get(fields, 'company');
    const original = get(fields, 'message') || get(fields, 'comments');
    const subject = get(fields, 'subject').replace(/[\r\n]+/g, ' ');
    const client = get(fields, 'client').replace(/[\r\n]+/g, ' ');
    const qa = name === fixture.name && email === fixture.email && original === fixture.message && !phone && !company;
    const message = qa ? original : [subject && ('Subject: ' + subject), client && ('Client number: ' + client), original].filter(Boolean).join('\n');
    return { original, qa, data: {site: route.site, kind: 'contact', name, email, phone, company, message, consent: get(fields, 'contact_permission'), honeypot: get(fields, '_honey')} };
  }
  function loadTurnstile() {
    if (window.turnstile) return Promise.resolve(window.turnstile);
    if (!turnstileLoader) turnstileLoader = new Promise(resolve => {
      const script = document.createElement('script');
      const stop = setTimeout(() => {script.remove(); turnstileLoader = null; resolve(null);}, 12000);
      script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      script.async = true;
      script.onload = () => {clearTimeout(stop); resolve(window.turnstile || null);};
      script.onerror = () => {clearTimeout(stop); script.remove(); turnstileLoader = null; resolve(null);};
      document.head.append(script);
    });
    return turnstileLoader;
  }
  function dispose(entry) {
    if (!entry) return;
    clearTimeout(entry.timer);
    if (entry.widget != null) try { entry.cf.remove(entry.widget); } catch {}
    if (verification === entry) verification = null;
  }
  function prepare() {
    if (verification && !verification.failed && (!verification.issuedAt || Date.now() - verification.issuedAt < 240000)) return verification;
    dispose(verification);
    const entry = {cf: null, failed: false, issuedAt: 0, widget: null, timer: null, promise: null};
    verification = entry;
    entry.promise = (async () => {
      entry.cf = await loadTurnstile();
      if (!entry.cf) throw new Error('Verification did not load.');
      const token = await new Promise((resolve, reject) => {
        const fail = () => { entry.failed = true; reject(new Error('Verification did not finish.')); };
        entry.timer = setTimeout(fail, 90000);
        entry.widget = entry.cf.render(challenge, {
          sitekey, action: route.action, appearance: 'interaction-only', execution: 'execute',
          callback: value => { entry.issuedAt = Date.now(); resolve(value); },
          'error-callback': fail, 'expired-callback': fail, 'timeout-callback': fail
        });
        entry.cf.execute(entry.widget);
      });
      clearTimeout(entry.timer);
      return token;
    })().catch(() => { entry.failed = true; dispose(entry); return null; });
    return entry;
  }
  async function submit(event) {
    if (event.target !== form) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (busy) return;
    const {original, qa, data} = read();
    if (data.honeypot) { status.textContent = 'Message not sent.'; return; }
    const phone = form.elements.namedItem('phone');
    const restore = qa && !!phone?.required;
    if (restore) phone.required = false;
    let valid;
    try { valid = form.reportValidity(); } finally { if (restore) phone.required = true; }
    if (!valid) return;
    if (!data.name || data.name.length > 100 || !data.email || data.email.length > 254 || data.company.length > 120 ||
        (data.phone && !/^[+0-9(). x#-]{3,40}$/i.test(data.phone)) || original.length < 15 || data.message.length > 2850 ||
        data.consent !== 'yes') {
      status.textContent = 'Check your contact details, consent, and message (15 to 2,850 characters).';
      return;
    }
    const snapshot = JSON.stringify(data);
    if (previous?.snapshot !== snapshot) previous = {snapshot, id: crypto.randomUUID()};
    const inquiryId = previous.id;
    let entry;
    busy = true;
    button.disabled = true;
    button.setAttribute('aria-busy', 'true');
    status.textContent = 'Step 1 of 3: Verifying…';
    try {
      entry = prepare();
      const turnstileToken = await entry.promise;
      if (!turnstileToken || entry.failed || Date.now() - entry.issuedAt >= 240000) throw new Error('Verification incomplete');
      if (verification === entry) verification = null;
      status.textContent = 'Step 2 of 3: Saving and sending…';
      const response = await fetch(endpoint, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, credentials: 'omit',
        body: JSON.stringify({...data, inquiryId, turnstileToken}), signal: AbortSignal.timeout(45000)
      });
      const result = await response.json().catch(() => null);
      if (!response.ok || result?.ok !== true || result.inquiryId !== inquiryId) throw new Error('Receipt not confirmed');
      status.textContent = 'Step 3 of 3: Confirmed. Reference: ' + inquiryId;
      if (JSON.stringify(read().data) === snapshot) form.reset();
      previous = null;
    } catch {
      status.textContent = 'Delivery wasn’t confirmed. Your message is still here. Try again or use the direct contact details on this page.';
    } finally {
      dispose(entry);
      busy = false;
      button.disabled = false;
      button.removeAttribute('aria-busy');
    }
  }
  // Capture before legacy site's form handler; retain other forms on the page.
  document.addEventListener('submit', submit, true);
  form.addEventListener('focusin', (event) => { if (event.target.name !== '_honey') prepare(); }, {once: true});
  button.disabled = false;
})();