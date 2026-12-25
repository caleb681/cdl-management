// Small calculators. Everything runs in the visitor's browser: nothing is stored, sent or tracked.
const money = n => !isFinite(n) ? '$0' : '$' + Math.round(n).toLocaleString('en-US');
const num = (n, d = 0) => !isFinite(n) ? '0' : n.toLocaleString('en-US', { maximumFractionDigits: d, minimumFractionDigits: 0 });
const calc = {
  'lead-cost': v => {
    const perJob = v.ticket * v.margin / 100 * v.share / 100;
    return { job: money(perJob), lead: money(perJob * v.close / 100) };
  },
  'gym-members': v => {
    const worth = v.dues * v.months;
    const need = worth > 0 ? (v.fee + v.ads) / worth : 0;
    return { worth: money(worth), need: num(Math.ceil(need * 10) / 10, 1) };
  },
  'gym-market': v => ({ members: num(v.people * .261), each: num(v.people * .261 / Math.max(1, v.gyms)) }),
  'referral-fee': v => ({
    low: money(v.rent * .88) + ' to ' + money(v.rent * 1.2),
    year: money(v.rent * .88 * v.moves) + ' to ' + money(v.rent * 1.2 * v.moves)
  }),
  'ad-breakeven': v => {
    const per = v.lead * v.ratio;
    return { move: money(per), fee: money(v.rent * .88) + ' to ' + money(v.rent * 1.2), spend: money(v.ads / Math.max(1, per) * 1) && num(v.ads / Math.max(1, per), 1) };
  },
  'call-value': v => {
    const perJob = v.job * v.margin / 100 * v.share / 100;
    const perCall = perJob * v.close / 100;
    return { call: money(perCall), missed: money(v.calls * (1 - v.answer / 100) * v.close / 100 * v.job * v.margin / 100) };
  },
  'bid-math': v => {
    const bids = v.jobs / Math.max(.01, v.win / 100);
    return { bids: num(Math.ceil(bids)), cost: money(bids * v.price), per: money(v.price / Math.max(.01, v.win / 100)) };
  }
};
for (const tool of document.querySelectorAll('[data-calc]')) {
  const run = calc[tool.dataset.calc];
  if (!run) continue;
  const update = () => {
    const v = {};
    for (const el of tool.querySelectorAll('[name]')) v[el.name] = Math.max(0, parseFloat(String(el.value).replace(/[^0-9.]/g, '')) || 0);
    const out = run(v);
    for (const [k, text] of Object.entries(out)) { const el = tool.querySelector('[data-out=' + k + ']'); if (el) el.textContent = text; }
  };
  tool.addEventListener('input', update);
  tool.addEventListener('submit', e => e.preventDefault());
  update();
}
// Phone score against the 831 store study. Bands come straight from the published table.
for (const tool of document.querySelectorAll('[data-speed]')) {
  const input = tool.querySelector('input'), big = tool.querySelector('[data-out=big]'), text = tool.querySelector('[data-out=text]');
  const bands = [
    [90, 'Top 10%', 'You are ahead of 9 in 10 of the 831 flooring store sites we tested. Keep it that way.'],
    [79, 'Top 25%', 'Faster than three out of four stores we tested, and still short of the 90 Google calls good.'],
    [66, 'Top half', 'At or above the middle store, which scored 66. The middle store still took 6.6 seconds to show its main content.'],
    [52, 'Bottom half', 'Below the middle store. Most of this is usually big photos and add-ons, and both can be fixed.'],
    [50, 'Bottom 25%', 'Three out of four stores we tested are faster on a phone.'],
    [0, 'Bottom 21%', 'Under 50 is the range Google calls poor. About one store in five lands here.']
  ];
  const update = () => {
    const n = Math.min(100, Math.max(0, parseInt(input.value, 10)));
    if (isNaN(n)) { big.textContent = '...'; text.textContent = 'Type your phone score to see where it lands.'; return; }
    const b = bands.find(x => n >= x[0]); big.textContent = b[1]; text.textContent = b[2];
  };
  input.addEventListener('input', update); update();
}
// Would an owner shortlist you?
for (const tool of document.querySelectorAll('[data-shortlist]')) {
  const boxes = [...tool.querySelectorAll('input[type=checkbox]')], big = tool.querySelector('[data-out=big]'), text = tool.querySelector('[data-out=text]');
  const update = () => {
    const left = boxes.filter(b => !b.checked), n = boxes.length - left.length;
    big.textContent = n + ' of ' + boxes.length;
    text.textContent = n === boxes.length ? 'An owner can check you out in a minute. Now make sure they can find you.' : n === 0 ? 'Check every line that is true of your website today.' : 'Fix this one first: ' + left[0].dataset.fix;
  };
  tool.addEventListener('change', update); update();
}
// Capability statement builder: fills a printable page as you type.
for (const tool of document.querySelectorAll('[data-capability]')) {
  const sheet = tool.querySelector('.sheet');
  const fill = () => {
    for (const el of sheet.querySelectorAll('[data-from]')) {
      const field = tool.querySelector('[name=' + el.dataset.from + ']'), value = field.value.trim();
      el.classList.toggle('empty', !value);
      if (el.tagName === 'UL') {
        const lines = (value || field.placeholder).split('\n').filter(x => x.trim());
        el.replaceChildren(...lines.map(l => Object.assign(document.createElement('li'), { textContent: l.trim() })));
      } else el.textContent = value || field.placeholder;
    }
  };
  tool.addEventListener('input', fill);
  tool.addEventListener('submit', e => e.preventDefault());
  tool.querySelector('[data-print]').addEventListener('click', () => window.print());
  tool.querySelector('[data-copy]').addEventListener('click', async e => {
    const b = e.currentTarget;
    try { await navigator.clipboard.writeText(sheet.innerText); b.textContent = 'Copied'; } catch { b.textContent = 'Select the page and copy it'; }
    setTimeout(() => { b.textContent = 'Copy the text'; }, 2500);
  });
  fill();
}
