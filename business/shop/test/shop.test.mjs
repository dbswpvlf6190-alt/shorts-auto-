// node --test : 가짜 토스와 메모리 창고로 돈이 걸린 길을 모두 걸어 본다. 인터넷에 나가지 않는다.
import test from 'node:test'; import assert from 'node:assert/strict'; import { DatabaseSync } from 'node:sqlite'; import { readFileSync } from 'node:fs'; import { createHmac } from 'node:crypto';
import { handle, payMode } from '../src/app.mjs';
const schema = readFileSync(new URL('../schema.sql', import.meta.url), 'utf8'), O = 'https://shop.example';
function make(over = {}) {
  const db = new DatabaseSync(':memory:'); db.exec(schema);
  db.exec("INSERT INTO products VALUES ('guide-will','유언장 가이드',9900,'live/guide-will.pdf',1),('hidden','비공개',9900,'x',0)");
  const DB = { prepare: sql => ({ bind: (...a) => ({ first: async () => db.prepare(sql).get(...a) ?? null, all: async () => ({ results: db.prepare(sql).all(...a) }), run: async () => ({ meta: { changes: Number(db.prepare(sql).run(...a).changes) } }) }) }) };
  const pays = {}, calls = [];
  const env = { MODE: 'test', TOSS_SECRET_KEY: 'test_sk_x', TOSS_CLIENT_KEY: 'test_ck_x', TOSS_SECURITY_KEY: 'k'.repeat(64), ADMIN_TOKEN: 'a'.repeat(40), DB, pays, calls, db, served: [],
    FILES: { get: async k => { env.served.push(k); return { body: 'PDF' }; } },
    FETCH: async (url, o) => {
      const path = url.split('/v1/payments')[1], b = o.body && JSON.parse(o.body); calls.push([path, b, o.headers['Idempotency-Key']]);
      const ok = d => new Response(JSON.stringify(d)), no = c => new Response(JSON.stringify({ code: c }), { status: 400 });
      if (path === '/confirm') { const p = pays[b.paymentKey]; if (!p) return no('NOT_FOUND_PAYMENT'); if (p.amount !== b.amount) return no('INVALID'); p.status = 'DONE'; if (p.cut) throw new Error('끊김'); }
      const key = path === '/confirm' ? b.paymentKey : decodeURIComponent(path.split('/')[1]), p = pays[key]; if (!p) return no('NOT_FOUND_PAYMENT');
      if (path.endsWith('/cancel')) { if (p.nocancel) return no('NOT_CANCELABLE'); p.status = 'CANCELED'; }
      return ok({ status: p.status, orderId: p.orderId, totalAmount: p.amount, currency: 'KRW' });
    }, ...over };
  return env;
}
const call = async (env, path, b, h = {}) => { const r = await handle(new Request(O + path, { method: b ? 'POST' : 'GET', body: b && (typeof b === 'string' ? b : JSON.stringify(b)), headers: { origin: O, ...h } }), env); const t = await r.text(); let d; try { d = JSON.parse(t); } catch { d = t; } return { s: r.status, d, h: r.headers }; };
const buy = { product_id: 'guide-will', email: 'a@test.example', agree_terms: true, agree_refund: true }, AD = { authorization: 'Bearer ' + 'a'.repeat(40) };
async function paid(env, key = 'pk1', extra = {}) { const o = (await call(env, '/api/orders', buy)).d; env.pays[key] = { orderId: o.order_id, amount: o.amount, status: 'IN_PROGRESS', ...extra }; return [o, await call(env, '/api/pay/confirm', { paymentKey: key, orderId: o.order_id, amount: o.amount })]; }
const status = (env, id) => env.db.prepare('SELECT * FROM orders WHERE id=?').get(id);

test('기본은 꺼짐, 실제 결제는 승인 표시와 실제 열쇠가 둘 다 있어야 열린다', async () => {
  assert.equal(payMode({}), null); assert.equal(payMode({ MODE: 'live', TOSS_SECRET_KEY: 'live_sk' }), null); assert.equal(payMode({ MODE: 'live', LIVE_APPROVED: 'yes', TOSS_SECRET_KEY: 'test_sk' }), null);
  assert.equal(payMode({ MODE: 'test', TOSS_SECRET_KEY: 'live_sk' }), null); assert.equal(payMode({ MODE: 'live', LIVE_APPROVED: 'yes', TOSS_SECRET_KEY: 'live_sk' }), 'live');
  const env = make({ MODE: 'off' }); for (const [p, b] of [['/api/orders', buy], ['/api/pay/confirm', {}], ['/api/toss/webhook', {}]]) assert.equal((await call(env, p, b)).s, 503);
  assert.deepEqual((await call(env, '/api/products')).d, { open: false, products: [] }); assert.equal(env.calls.length, 0);
});
test('정상 구매: 금액은 서버가 정하고 파일을 받을 수 있다', async () => {
  const env = make(), o = (await call(env, '/api/orders', { ...buy, amount: 1, price: 1 })).d; assert.equal(o.amount, 9900);
  const [, r] = await paid(env); assert.equal(r.s, 200); assert.equal(r.d.status, 'PAID'); assert.equal(env.calls[0][2], r.d.order_id);
  const f = await call(env, r.d.download); assert.equal(f.d, 'PDF'); assert.deepEqual(env.served, ['test/sample.pdf']);  // 시험 결제에 진짜 자료가 나가지 않는다
});
test('화면이 금액을 바꿔 보내면 토스에 묻지도 않고 막는다', async () => {
  const env = make(), o = (await call(env, '/api/orders', buy)).d; env.pays.pk = { orderId: o.order_id, amount: 100, status: 'IN_PROGRESS' };
  assert.equal((await call(env, '/api/pay/confirm', { paymentKey: 'pk', orderId: o.order_id, amount: 100 })).s, 400); assert.equal(env.calls.length, 0); assert.equal(status(env, o.order_id).status, 'READY');
});
test('결제하지 않은 사람, 다른 주문의 결제, 승인 안 된 결제는 파일을 못 받는다', async () => {
  const env = make(), a = (await call(env, '/api/orders', buy)).d, b = (await call(env, '/api/orders', buy)).d, c = x => call(env, '/api/pay/confirm', { orderId: a.order_id, amount: 9900, ...x });
  assert.equal((await c({ paymentKey: 'none' })).s, 402); env.pays.other = { orderId: b.order_id, amount: 9900, status: 'DONE' }; assert.equal((await c({ paymentKey: 'other' })).s, 402);
  assert.equal(status(env, a.order_id).status, 'READY'); assert.equal((await call(env, '/api/order', { order_id: a.order_id, email: buy.email })).s, 404);
});
test('답이 끊겨도 실제 결과를 다시 물어 돈만 나가는 일을 막는다', async () => { const [, r] = await paid(make(), 'pk', { cut: true }); assert.equal(r.d.status, 'PAID'); });
test('새로고침해도 한 번만 결제되고, 같은 결제 번호로만 다시 받을 수 있다', async () => {
  const env = make(), [o] = await paid(env), c = k => call(env, '/api/pay/confirm', { paymentKey: k, orderId: o.order_id, amount: 9900 }), n = env.calls.length;
  assert.equal((await c('pk1')).s, 200); assert.equal((await c('pk2')).s, 409); assert.equal(env.calls.length, n);
  const env2 = make(), q = (await call(env2, '/api/orders', buy)).d; env2.pays.p = { orderId: q.order_id, amount: 9900 };
  await Promise.all([1, 2, 3].map(() => call(env2, '/api/pay/confirm', { paymentKey: 'p', orderId: q.order_id, amount: 9900 }))); assert.equal(env2.db.prepare("SELECT count(*) n FROM log WHERE what='PAID'").get().n, 1);
});
test('다섯 번, 7일이 지나면 받을 수 없고 주소를 지어내도 안 된다', async () => {
  const env = make(), [o, r] = await paid(env); for (let i = 0; i < 5; i++) assert.equal((await call(env, r.d.download)).s, 200); assert.equal((await call(env, r.d.download)).s, 410);
  const e2 = make(), [o2, r2] = await paid(e2); e2.db.prepare("UPDATE orders SET dl_until='2020-01-01' WHERE id=?").run(o2.order_id); assert.equal((await call(e2, r2.d.download)).s, 410);
  for (const t of ['x', '0'.repeat(64), '../a']) assert.equal((await call(env, '/dl/' + t)).s, 404); assert.ok(o);
});
test('진짜 자료는 실제 결제에만 나간다', async () => { const env = make({ MODE: 'live', LIVE_APPROVED: 'yes', TOSS_SECRET_KEY: 'live_sk_fake' }), [, r] = await paid(env); await call(env, r.d.download); assert.deepEqual(env.served, ['live/guide-will.pdf']); });
test('시험 때 만든 주문은 실제로 바뀐 뒤에 쓸 수 없다', async () => { const env = make(), o = (await call(env, '/api/orders', buy)).d; Object.assign(env, { MODE: 'live', LIVE_APPROVED: 'yes', TOSS_SECRET_KEY: 'live_sk_fake' }); assert.equal((await call(env, '/api/pay/confirm', { paymentKey: 'p', orderId: o.order_id, amount: 9900 })).s, 404); });
test('구매 이력은 주문번호와 메일이 모두 맞아야 보인다', async () => {
  const env = make(), [o] = await paid(env), q = e => call(env, '/api/order', { order_id: o.order_id, email: e }); assert.equal((await q('A@test.example ')).d.status, 'PAID'); assert.equal((await q('b@test.example')).s, 404); assert.ok(!JSON.stringify((await q(buy.email)).d).includes('@'));
});
test('환불: 신청하면 내려받기가 멈추고, 관리자가 토스에서 취소해야 끝난다', async () => {
  const env = make(), [o, r] = await paid(env), ask = () => call(env, '/api/refund-request', { order_id: o.order_id, email: buy.email, reason: '파일이 안 열려요' });
  assert.equal((await ask()).s, 200); assert.equal((await ask()).s, 409); assert.equal((await call(env, r.d.download)).s, 404); assert.equal(status(env, o.order_id).status, 'REFUND_REQUESTED');
  const adm = (b, h = AD) => call(env, '/api/admin/refund', b, h), ok = { order_id: o.order_id, amount: 9900, reason: '고객 요청' };
  assert.equal((await adm(ok, {})).s, 401); assert.equal((await adm({ ...ok, amount: 1 })).s, 400); env.pays.pk1.nocancel = true; assert.equal((await adm(ok)).s, 502); assert.equal(status(env, o.order_id).status, 'REFUND_REQUESTED');
  delete env.pays.pk1.nocancel; assert.equal((await adm(ok)).s, 200); assert.equal(status(env, o.order_id).status, 'REFUNDED'); assert.equal((await adm(ok)).s, 404);
});
test('알림(웹훅)은 서명·시간이 맞아야 하고, 내용은 토스에 다시 확인한다', async () => {
  const env = make(), [o] = await paid(env), raw = JSON.stringify({ eventType: 'PAYMENT_STATUS_CHANGED', data: { orderId: o.order_id, paymentKey: 'pk1', status: 'CANCELED' } });
  const send = (at = new Date().toISOString(), key = env.TOSS_SECURITY_KEY, b = raw) => call(env, '/api/toss/webhook', b, { 'tosspayments-webhook-transmission-time': at, 'tosspayments-webhook-signature': 'v1:' + createHmac('sha256', key).update(`${raw}:${at}`).digest('base64') });
  assert.equal((await send(undefined, 'wrong')).s, 401); assert.equal((await send(new Date(Date.now() - 6e5).toISOString())).s, 401); assert.equal((await send(undefined, undefined, raw + ' ')).s, 401); assert.equal((await call(env, '/api/toss/webhook', raw)).s, 401);
  assert.equal((await send()).s, 200); assert.equal(status(env, o.order_id).status, 'PAID');  // 토스에 물어보니 취소가 아니다
  env.pays.pk1.status = 'CANCELED'; await send(); assert.equal(status(env, o.order_id).status, 'REFUNDED');
});
test('잘못된 입력과 다른 사이트의 요청을 막는다', async () => {
  const env = make(), bad = b => call(env, '/api/orders', b).then(r => r.s);
  for (const x of [{ email: 'x' }, { email: '' }, { agree_refund: false }, { agree_terms: 'true' }]) assert.equal(await bad({ ...buy, ...x }), 400);
  for (const p of ['hidden', 'nope', "' OR 1=1 --"]) assert.equal(await bad({ ...buy, product_id: p }), 404); assert.equal(await bad('{'), 400); assert.equal(await bad('x'.repeat(9000)), 413);
  assert.equal((await call(env, '/api/orders', buy, { origin: 'https://evil.example' })).s, 403); assert.equal(env.db.prepare('SELECT count(*) n FROM orders').get().n, 0);
});
test('관리자 숫자에는 메일이 없고, 짧은 열쇠는 받지 않는다', async () => {
  const env = make(); await paid(env); const r = await call(env, '/api/admin/summary', null, AD); assert.equal(r.d.orders.length, 1); assert.ok(!JSON.stringify(r.d).includes('@'));
  assert.equal((await call(make({ ADMIN_TOKEN: 'short' }), '/api/admin/summary', null, { authorization: 'Bearer short' })).s, 401); assert.equal((await call(make({ ADMIN_TOKEN: '' }), '/api/admin/summary', null, { authorization: 'Bearer ' })).s, 401);
});
test('방문은 숫자만 세고 문의를 받는다', async () => {
  const env = make(), h = k => call(env, '/api/hit', { product_id: 'guide-will', kind: k, video: 'fABFBdVNCIU' }); await h(); await h(); await h('click'); await call(env, '/api/hit', { product_id: 'nope' });
  const r = env.db.prepare('SELECT * FROM hits').all(); assert.equal(r.length, 1); assert.deepEqual([r[0].visits, r[0].clicks], [2, 1]);
  assert.equal((await call(env, '/api/inquiries', { email: buy.email, message: '파일이 어디 있나요' })).s, 200); assert.equal((await call(env, '/api/admin/support', null, AD)).d.inquiries.length, 1);
});
