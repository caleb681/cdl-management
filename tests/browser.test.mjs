// Opens the built site in a real browser. Run `npm run preview` first; no form is ever sent for real.
import {test, before, after} from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {readFile} from 'node:fs/promises';
const require = createRequire(import.meta.url);
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const AxeBuilder = require(process.env.AXE_MODULE || '@axe-core/playwright').default;
const base = process.env.PREVIEW_URL || 'http://127.0.0.1:8796';
const routes = (await readFile(new URL('../sitemap.xml', import.meta.url), 'utf8')).match(/<loc>(.*?)<\/loc>/g).map(x => new URL(x.slice(5, -6)).pathname);
const receipt = (kind, extra = {}) => JSON.stringify({ok: true, status: 'received_unverified', request_kind: kind, request_id: '12345678-1234-4234-8234-123456789012', duplicate: false, ...extra});
let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser?.close(); });

async function open(width = 390) {
  const context = await browser.newContext({bypassCSP: true, viewport: {width, height: 900}, reducedMotion: 'reduce'});
  await context.route('**/*', r => new URL(r.request().url()).origin === new URL(base).origin ? r.continue() : r.abort());
  return context.newPage();
}

for (const width of [375, 820, 1440]) {
  test(`every page fits and reads well at ${width}px`, async () => {
    const p = await open(width), errors = [];
    p.on('pageerror', e => errors.push(e.message));
    for (const route of routes) {
      assert.equal((await p.goto(base + route)).status(), 200, route);
      const over = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(over <= 0, `${route} is ${over}px too wide at ${width}`);
      const {violations} = await new AxeBuilder({page: p}).withTags(['wcag2a', 'wcag2aa', 'wcag21aa']).analyze();
      const bad = violations.filter(v => ['serious', 'critical'].includes(v.impact)).map(v => [v.id, v.nodes[0].target]);
      assert.deepEqual(bad, [], `${route} at ${width}`);
    }
    assert.deepEqual(errors, []);
    await p.context().close();
  });
}

async function send(route, reply, pick = {}) {
  const p = await open(); let sent = null;
  await p.route('**/api/intake**', r => { sent = {path: new URL(r.request().url()).pathname, body: r.request().postDataJSON()}; return r.fulfill(reply); });
  await p.goto(base + route);
  await p.fill('#name', 'Test Person'); await p.fill('#showroom', 'Test Shop'); await p.fill('#email', 'qa@example.invalid');
  if (await p.locator('#city').count()) await p.fill('#city', 'Ames, IA');
  for (const [id, value] of Object.entries(pick)) await p.selectOption(id, value);
  await p.click('.ticket [type=submit]');
  await p.waitForFunction(() => !/Please wait/.test(document.querySelector('.ticket [role=status]').textContent));
  const message = await p.textContent('.ticket [role=status]');
  await p.context().close();
  return {sent, message};
}
const good = (kind, extra) => ({status: 200, contentType: 'application/json', body: receipt(kind, extra)});

test('the audit form sends the right details and says it was received', async () => {
  const r = await send('/contact/', good('audit'), {'#trade': 'gym', '#goal': 'Better ads'});
  assert.equal(r.sent.path, '/api/intake/audit');
  assert.equal(r.sent.body.business_name, 'Test Shop (gym)');
  assert.equal(r.sent.body.biggest_goal, 'Better ads');
  assert.match(r.message, /We received/);
});
test('trade pages label the request', async () => {
  assert.equal((await send('/restoration/contact/', good('audit'))).sent.body.business_name, 'Test Shop (restoration)');
});
test('the homepage design form uses its own route', async () => {
  const r = await send('/free-mockup/', good('mockup'), {'#vertical': 'Fitness'});
  assert.equal(r.sent.path, '/api/intake'); assert.equal(r.sent.body.vertical, 'Fitness');
});
test('a duplicate, a refusal and a server error each say what happened', async () => {
  assert.match((await send('/flooring/', good('audit', {duplicate: true}))).message, /already received/);
  assert.match((await send('/pricing/', {status: 400, body: '{}'})).message, /not accepted/);
  assert.match((await send('/about/', {status: 500, body: '{}'})).message, /could not confirm/);
});
test('calculators run', async () => {
  const p = await open(820);
  await p.goto(base + '/assisted-living/referral-fees/');
  await p.fill('[data-calc] [name=rent]', '5000');
  assert.equal(await p.textContent('[data-out=low]'), '$4,400 to $6,000');
  await p.context().close();
});
