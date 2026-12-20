import { mountContact } from './contact-delivery.mjs';

const form = document.querySelector('#contact-form[data-contact-endpoint][data-contact-sitekey]');
if (form) {
  const { contactEndpoint: endpoint, contactSitekey: sitekey } = form.dataset;
  if (endpoint && sitekey && mountContact(form, {endpoint, site: form.dataset.contactSite}, {
    challenge: () => challenge(form, sitekey, form.dataset.contactAction)
  })) {
    const panel = form.closest('[data-new-contact]');
    if (panel) panel.hidden = false;
  }
}

let scriptReady;
function loadChallenge() {
  if (window.turnstile) return Promise.resolve(window.turnstile);
  scriptReady ??= new Promise((resolve, reject) => {
    const script = document.createElement('script');
    const timer = setTimeout(fail, 7000);
    function fail() {
      clearTimeout(timer);
      script.remove();
      reject(new Error('Verification did not load'));
    }
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
    script.async = true;
    script.onload = () => {
      clearTimeout(timer);
      if (window.turnstile) resolve(window.turnstile);
      else fail();
    };
    script.onerror = fail;
    document.head.append(script);
  }).catch(error => {
    scriptReady = undefined;
    throw error;
  });
  return scriptReady;
}

async function challenge(form, sitekey, action) {
  const api = await loadChallenge();
  const status = form.querySelector('[data-contact-state]');
  const container = document.createElement('div');
  status.before(container);
  return new Promise((resolve, reject) => {
    let widget;
    let finished = false;
    const finish = (error, token) => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      try { if (widget != null) api.remove(widget); } finally { container.remove(); }
      if (error) reject(error);
      else resolve(token);
    };
    const fail = () => finish(new Error('Verification incomplete'));
    const timer = setTimeout(fail, 120000);
    try {
      widget = api.render(container, {
        sitekey, action, execution: 'execute', appearance: 'interaction-only',
        callback: token => token ? finish(null, token) : fail(),
        'error-callback': fail, 'expired-callback': fail, 'timeout-callback': fail
      });
      if (finished) api.remove(widget);
      else api.execute(widget);
    } catch { fail(); }
  });
}
