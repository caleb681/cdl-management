/* The menu is optional; every link stays in the HTML. */
const menu = document.querySelector('.menu');
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary').focus(); }
});
document.addEventListener('click', e => {
  if (menu?.open && (!menu.contains(e.target) || e.target.closest('nav a'))) menu.open = false;
});
if (matchMedia('(max-width:900px)').matches) document.querySelector('.toc details')?.removeAttribute('open');
const here = document.querySelector('.sub [aria-current]');
if (here) here.parentElement.scrollLeft = here.offsetLeft - 40;

/* Two small animations on the home page. Both start from a finished picture, so nothing is missing if this never runs. */
const moves = 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion:reduce)').matches;
const year = moves && document.querySelector('[data-year]');
if (year) {
  const svg = year.querySelector('svg'), days = [...svg.querySelectorAll('rect')], day = year.querySelector('[data-day]'), edits = year.querySelector('[data-edits]');
  let n = 0, e = 0, t0 = 0;
  const step = t => {
    t0 ||= t;
    const to = Math.min(days.length, Math.ceil((t - t0) / 4200 * days.length));
    for (; n < to; n++) { days[n].classList.add('d'); if (days[n].classList.contains('hit')) e++; }
    day.textContent = n; edits.textContent = e;
    if (n < days.length) requestAnimationFrame(step);
  };
  new IntersectionObserver(([x], io) => {
    if (!x.isIntersecting) return;
    io.disconnect(); svg.classList.add('run'); requestAnimationFrame(step);
  }, { threshold: .55 }).observe(svg);
}
const floor = moves && document.querySelector('[data-floor]');
if (floor) {
  const steps = [...floor.closest('section').querySelectorAll('.steps>li')], count = floor.querySelector('.cap b'), name = floor.querySelector('.cap span');
  let at = 0, want = 0, timer = 0;
  const show = () => {
    count.textContent = Math.max(1, at) + ' of ' + steps.length;
    name.textContent = steps[Math.max(1, at) - 1].querySelector('b').textContent;
    steps.forEach((li, i) => li.classList.toggle('on', i === at - 1));
  };
  // One step at a time, however fast the page is scrolled, so the floor always finishes in order.
  const next = () => {
    timer = 0;
    if (at >= want) return;
    at++; floor.classList.add('s' + at); show();
    timer = setTimeout(next, [0, 750, 700, 2300, 1500, 0][at]);
  };
  const aim = n => { if (n > want) { want = n; if (!timer) next(); } };
  const reset = () => { clearTimeout(timer); at = want = timer = 0; floor.className = 'floor live'; show(); };
  reset();
  new IntersectionObserver(([x]) => { if (x.isIntersecting) aim(1); else reset(); }, { threshold: .5 }).observe(floor);
  const seen = new IntersectionObserver(list => { for (const x of list) if (x.isIntersecting) aim(steps.indexOf(x.target) + 1); }, { rootMargin: '0px 0px -20% 0px', threshold: .4 });
  steps.forEach(li => seen.observe(li));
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
