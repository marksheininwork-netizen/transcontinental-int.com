export function contactPayload(values, inquiryId, turnstileToken, site) {
  const clean = key => String(values.get(key) ?? '').trim();
  const subject = clean('subject');
  const service = clean('service');
  const message = [subject && 'Subject: ' + subject, service && 'Service: ' + service, clean('message')].filter(Boolean).join('\n\n');
  return {
    site, kind: 'contact', inquiryId, turnstileToken, message,
    name: clean('name'), email: clean('email'), phone: clean('phone'), company: ''
  };
}
export async function deliver(endpoint, payload, fetcher = fetch) {
  try {
    const response = await fetcher(endpoint, {
      method: 'POST', credentials: 'omit', redirect: 'error',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload), signal: AbortSignal.timeout(20000)
    });
    const data = await response.json();
    if (response.status === 200 && data?.ok === true && data.inquiryId === payload.inquiryId) return 'accepted';
    if (data?.code === 'delivery_unconfirmed' || response.status === 200 || response.status >= 500) return 'unknown';
    return 'rejected';
  } catch { return 'unknown'; }
}

export function mountContact(form, config, deps) {
  if (!form || !config?.site || typeof deps?.challenge !== 'function') return false;
  let endpoint;
  try { endpoint = new URL(config.endpoint); } catch { return false; }
  if (endpoint.protocol !== 'https:' || endpoint.pathname !== '/contact' || endpoint.search || endpoint.hash || endpoint.username || endpoint.password) return false;
  const status = form.querySelector('[data-contact-state]');
  const fallback = form.querySelector('[data-contact-fallback]');
  const button = form.querySelector('[type=submit]');
  if (!status || !fallback || !button) return false;
  let busy = false;
  let uncertain = false;
  form.addEventListener('submit', async event => {
    event.preventDefault();
    event.stopImmediatePropagation();
    if (busy || uncertain || !form.reportValidity()) return;
    busy = true;
    button.disabled = true;
    fallback.hidden = true;
    status.textContent = 'Checking your request…';
    const id = (deps.uuid ?? (() => crypto.randomUUID()))();
    try {
      const values = new FormData(form);
      if (contactPayload(values, id, '', config.site).message.length > 3000) {
        status.textContent = 'Please shorten the message, then try again.';
        return;
      }
      let token;
      try { token = await deps.challenge(); }
      catch {
        status.textContent = 'The spam check did not finish. Your message was not sent.';
        fallback.hidden = false;
        return;
      }
      status.textContent = 'Sending your request…';
      const result = await deliver(endpoint.href, contactPayload(values, id, token, config.site), deps.fetch);
      if (result === 'accepted') {
        form.reset();
        status.textContent = 'Your request was accepted. Reference: ' + id;
      } else {
        fallback.hidden = false;
        uncertain = result === 'unknown';
        status.textContent = uncertain
          ? 'We could not confirm delivery. Please call with reference ' + id + ' instead of sending again.'
          : 'Your request was not accepted. Please check the form or call us.';
      }
    } finally { busy = false; button.disabled = uncertain; }
  }, true);
  return true;
}
