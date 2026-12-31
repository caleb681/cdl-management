/* The menu is optional; every link stays in the HTML. */
const menu = document.querySelector('.menu');
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary').focus(); }
});
document.addEventListener('click', e => {
  if (menu?.open && (!menu.contains(e.target) || e.target.closest('nav a'))) menu.open = false;
});
if (matchMedia('(max-width:900px)').matches) document.querySelector('.toc details')?.removeAttribute('open');
/* On a phone the section menu is one button that names the page you are on. */
const subbtn = document.querySelector('.subbtn');
if (subbtn) {
  const wide = matchMedia('(min-width:901px)'), more = document.querySelector('.more');
  subbtn.hidden = false;
  subbtn.addEventListener('click', () => subbtn.setAttribute('aria-expanded', String(subbtn.getAttribute('aria-expanded') !== 'true')));
  if (more) {
    const fit = () => { more.open = !wide.matches; };
    fit(); wide.addEventListener('change', fit);
    document.addEventListener('click', e => { if (wide.matches && more.open && !more.contains(e.target)) more.open = false; });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && wide.matches) more.open = false; });
  }
}

/* Long tables show four rows and a button. Every row stays in the page. */
for (const table of document.querySelectorAll('[data-few] .s:not(.closer) table')) {
  const rows = table.tBodies[0]?.rows.length || 0;
  if (rows < 6) continue;
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'showall'; b.textContent = `Show all ${rows}`;
  table.classList.add('cut'); table.parentElement.after(b);
  b.addEventListener('click', () => { table.classList.remove('cut'); b.remove(); });
}

/* A link to something inside a closed row opens the row. */
const reveal = () => { const t = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1))); const d = t && t.closest('details.fold'); if (d && !d.open) { d.open = true; t.scrollIntoView(); } };
addEventListener('hashchange', reveal); reveal();

/* The one moving picture: a floor going in. It plays once when it is on the screen and stops on the finished floor. */
const film = document.querySelector('[data-film]');
if (film && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion:reduce)').matches) {
  const done = film.src, load = src => { const i = new Image(); i.src = src; return i.decode().then(() => src); };
  const start = load(film.dataset.start).then(src => { film.src = src; });
  new IntersectionObserver(([x], io) => {
    if (!x.isIntersecting) return;
    io.disconnect();
    start.then(() => load(film.dataset.film)).then(src => { film.src = src; }).catch(() => { film.src = done; });
  }, { threshold: .6 }).observe(film);
}

for (const form of document.querySelectorAll('[data-lead-form]')) {
  const status = form.querySelector('[role=status]');
  const button = form.querySelector('[type=submit]');
  const fields = form.querySelector('.form-fields');
  const website = form.querySelector('[name=website]');
  const email = form.querySelector('[name=email]');
  const kind = form.dataset.leadForm;
  if (!['audit', 'mockup'].includes(kind)) continue;
  const goal = form.querySelector('[name=goal]');
  let busy = false, complete = false, uncertain = false, offlineWarning = false;
  const label = button.textContent;
  const shown = form.querySelector('[data-for]');
  form.querySelector('[name=showroom]')?.addEventListener('input', e => { shown.textContent = e.target.value.trim() ? 'For ' + e.target.value.trim() : 'No cost. No contract.'; });
  const requiredInputs = [...form.querySelectorAll('input[required]')];
  for (const input of requiredInputs) input.addEventListener('input', () => input.setCustomValidity(''));
  website?.addEventListener('input', () => website.setCustomValidity(''));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (busy || complete || uncertain) return;
    for (const input of requiredInputs) input.setCustomValidity(input.value.trim() ? '' : 'Please enter a value.');
    // Match the intake policy before sending so the invalid field is identified.
    if (email) email.setCustomValidity(validEmail(email.value.trim()) ? '' : 'Enter a complete email address, such as name@example.com.');
    if (website) website.setCustomValidity(validWebsite(website.value) ? '' : 'Enter a website address such as ' + (website.placeholder || 'yourshowroom.com') + ', or leave this optional field blank.');
    if (!form.reportValidity()) return;
    const values = Object.fromEntries([...new FormData(form)].map(([name, value]) => [name, String(value).trim()]));
    if (values.company_website_hp) return;
    // Connectivity hints can be wrong. Warn before making any request, but let
    // the visitor explicitly attempt sending anyway instead of trapping them.
    if (navigator.onLine === false && !offlineWarning) {
      offlineWarning = true;
      showFormStatus(status, 'Your browser reports no connection. We have not sent your request. Reconnect and send, or choose Try sending anyway if your connection is working. Your details remain here.');
      button.textContent = 'Try sending anyway';
      return;
    }
    offlineWarning = false;
    busy = true; button.disabled = true; button.textContent = 'Sending…';
    status.textContent = 'Sending your request. Please wait.';
    status.tabIndex = -1; status.focus();
    fields.disabled = true;
    fields.setAttribute('aria-busy', 'true');
    const trade = form.dataset.industry || values.trade;
    const payload = {
      business_name: values.showroom + (trade ? ' (' + trade + ')' : ''), name: values.name, contact_name: values.name,
      email: values.email, phone: values.phone, website: normalizeWebsite(values.website),
      company_website_hp: '',
      ...(kind === 'audit' ? {city: values.city, monthly_revenue: '', biggest_goal: values.goal} : {vertical: values.vertical})
    };
    const requestLabel = kind === 'mockup' ? 'design request' : 'audit request';
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 18000);
    try {
      const response = await fetch(kind === 'audit' ? '/api/intake/audit' : '/api/intake', {
        method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},
        body:JSON.stringify(payload),signal:controller.signal
      });
      if (!response.ok) {
        // Explicit rejection is recoverable even when an error page is not JSON.
        // A server/network failure may have saved the request, so it remains uncertain.
        if ([400,401,403,404,405,408,413,415,422,429].includes(response.status)) throw new Error('rejected');
        throw new Error('uncertain');
      }
      let result; try { result = await response.json(); } catch { throw new Error('uncertain'); }
      if (!validReceipt(result, kind)) throw new Error('uncertain');
      const duplicate = result.duplicate === true;
      complete = true;
      fields.hidden = true;
      status.classList.add('ok');
      showFormStatus(status, duplicate ? `We already received this ${requestLabel}. There is no need to send it again. Contact us below if you need to correct anything.` : `We received your ${requestLabel}. Caleb will look at your business and get back to you. If it can’t wait, call us.`);
      { const stamp = document.createElement('div'); stamp.className = 'stamp'; stamp.textContent = duplicate ? 'On file' : 'Received'; status.prepend(stamp); }
      if (!duplicate) try { window.cdlTrackLead?.(kind === 'audit' ? 'Growth Audit' : 'Free Mockup'); } catch {}
      // Tell our sales system a request just arrived so someone hears about it right away.
      // It carries no details: the system reads the saved request itself.
      if (!duplicate) try { navigator.sendBeacon?.('/hq/api/records/public/website-request'); } catch {}
    } catch(error) {
      uncertain = error.message !== 'rejected';
      showFormStatus(status, uncertain ? 'We could not confirm delivery. Your request may have arrived. Please call or email us before sending again. Your details remain here.' : 'Your request was not accepted. Check your details or try again later, or contact us below. Your details remain here.');
      button.disabled = uncertain; button.textContent = uncertain ? 'Delivery unconfirmed' : label;
    } finally { clearTimeout(timer); busy = false; fields.disabled = false; fields.removeAttribute('aria-busy'); }
  });
  // Enable only after the handler is ready; the initial HTML remains usable if
  // this script is delayed or missing, without submitting details into a URL.
  button.disabled = false;
  form.querySelector('.form-fallback').hidden = true;
}
function validReceipt(result, kind) {
  return result?.ok === true && result.status === 'received_unverified' && result.request_kind === kind &&
    typeof result.duplicate === 'boolean' && typeof result.request_id === 'string' &&
    /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(result.request_id);
}
function validEmail(value) {
  return /^[^\s@<>()"\\,;:]+@[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$/i.test(value);
}
function showFormStatus(status, message) {
  status.textContent = message;
  const recovery = document.createElement('span');
  recovery.className = 'form-recovery';
  for (const [href, label] of [['tel:+12172171705', 'Call (217) 217-1705'], ['mailto:caleb@cdl1.net', 'Email caleb@cdl1.net']]) {
    const link = document.createElement('a');
    link.href = href; link.textContent = label; recovery.append(link);
  }
  status.append(recovery);
  status.tabIndex = -1; status.focus();
}
function normalizeWebsite(value) {
  const text = String(value || '').trim();
  if (!text) return '';
  return /^https?:\/\//i.test(text) ? text : 'https://' + text.replace(/^\/+/, '');
}
function validWebsite(value) {
  const text = String(value || '').trim();
  if (!text) return true;
  if (/[\u0000-\u0020\u007f]/.test(text)) return false;
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(text) && !/^https?:\/\//i.test(text)) return false;
  try {
    const url = new URL(normalizeWebsite(text));
    return ['http:', 'https:'].includes(url.protocol) && Boolean(url.hostname) && !url.username && !url.password;
  } catch { return false; }
}
