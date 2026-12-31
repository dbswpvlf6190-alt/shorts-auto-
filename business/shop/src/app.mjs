// 주문·결제 확인·파일 전달 서버. 기본은 꺼짐(MODE=off). 화면이 보낸 금액이나 '성공' 표시는 믿지 않는다.
const TOSS = 'https://api.tosspayments.com/v1/payments';
const DL_DAYS = 7, DL_MAX = 5;
const now = () => new Date().toISOString();
const json = (d, status = 200) => new Response(JSON.stringify(d), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'referrer-policy': 'no-referrer', 'x-content-type-options': 'nosniff' } });
class Stop extends Error { constructor(status, msg) { super(msg); this.status = status; } }
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const sha = async s => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
const rand = n => hex(crypto.getRandomValues(new Uint8Array(n)));
const same = async (a, b) => { const [x, y] = await Promise.all([sha(a), sha(b)]); let d = 0; for (let i = 0; i < x.length; i++) d |= x.charCodeAt(i) ^ y.charCodeAt(i); return d === 0; };

// 결제를 열어도 되는 상태인가. 시험은 시험 열쇠로만, 실제는 승인 표시와 실제 열쇠가 둘 다 있을 때만.
export function payMode(env) {
  const k = env.TOSS_SECRET_KEY || '';
  if (env.MODE === 'test' && k.startsWith('test_')) return 'test';
  if (env.MODE === 'live' && env.LIVE_APPROVED === 'yes' && k.startsWith('live_')) return 'live';
  return null;
}
const needPay = env => { const m = payMode(env); if (!m) throw new Stop(503, '아직 판매를 시작하지 않았습니다'); return m; };

async function toss(env, path, body, idem) {
  const r = await (env.FETCH || fetch)(TOSS + path, { method: body ? 'POST' : 'GET', body: body && JSON.stringify(body), signal: AbortSignal.timeout(20000),
    headers: { authorization: 'Basic ' + btoa(env.TOSS_SECRET_KEY + ':'), 'content-type': 'application/json', ...(idem ? { 'Idempotency-Key': idem } : {}) } });
  const d = await r.json().catch(() => ({}));
  return { ok: r.ok, status: r.status, d };
}
const one = (env, sql, ...a) => env.DB.prepare(sql).bind(...a).first();
const run = async (env, sql, ...a) => (await env.DB.prepare(sql).bind(...a).run()).meta.changes;
const all = async (env, sql, ...a) => (await env.DB.prepare(sql).bind(...a).all()).results;
const log = (env, id, what) => run(env, 'INSERT INTO log VALUES (?,?,?)', now(), id, what);

const mail = s => { s = String(s || '').trim().toLowerCase(); if (s.length > 100 || !/^[^\s@<>"]+@[^\s@<>"]+\.[a-z]{2,}$/.test(s)) throw new Stop(400, '메일 주소를 확인해 주세요'); return s; };
const text = (s, max, what) => { s = String(s || '').trim(); if (!s || s.length > max) throw new Stop(400, `${what}을(를) ${max}자 안으로 적어 주세요`); return s; };
const show = o => ({ order_id: o.id, product: o.product_name, amount: o.amount, status: o.status, paid_at: o.paid_at, download_until: o.dl_until, downloads_left: Math.max(0, DL_MAX - o.dl_count), refund_requested_at: o.refund_requested_at, refunded_at: o.refunded_at });

async function body(req) {
  const t = await req.text();
  if (t.length > 8000) throw new Stop(413, '내용이 너무 깁니다');
  try { const d = JSON.parse(t); if (d && typeof d === 'object') return d; } catch { }
  throw new Stop(400, '요청을 읽을 수 없습니다');
}

async function createOrder(req, env) {
  const mode = needPay(env), b = await body(req), email = mail(b.email);
  if (b.agree_terms !== true || b.agree_refund !== true) throw new Stop(400, '이용 조건과 환불 안내에 동의해 주세요');
  const p = await one(env, 'SELECT * FROM products WHERE id=? AND on_sale=1', String(b.product_id || ''));
  if (!p) throw new Stop(404, '지금 살 수 없는 자료입니다');
  const id = 'dj_' + rand(16);
  await run(env, 'INSERT INTO orders (id,product_id,product_name,amount,email,mode,status,agreed_at,created_at) VALUES (?,?,?,?,?,?,?,?,?)', id, p.id, p.name, p.price, email, mode, 'READY', now(), now());
  return json({ order_id: id, name: p.name, amount: p.price, client_key: env.TOSS_CLIENT_KEY || '' });  // 금액은 서버가 정한다
}

async function link(env, o) {
  const t = rand(32); await run(env, 'INSERT INTO tokens VALUES (?,?)', await sha(t), o.id);
  return json({ ...show(o), download: '/dl/' + t });
}
// 토스가 돌려준 결제가 우리 주문과 정말 같은가
const matches = (d, o) => d.status === 'DONE' && d.orderId === o.id && Number(d.totalAmount) === o.amount && (d.currency || 'KRW') === 'KRW';
async function markPaid(env, o, key) {
  const until = new Date(Date.now() + DL_DAYS * 864e5).toISOString();
  if (await run(env, "UPDATE orders SET status='PAID', payment_key=?, paid_at=?, dl_until=? WHERE id=? AND status='READY'", key, now(), until, o.id)) await log(env, o.id, 'PAID');
  return one(env, 'SELECT * FROM orders WHERE id=?', o.id);
}
async function confirm(req, env) {
  const mode = needPay(env), b = await body(req), key = String(b.paymentKey || '');
  const o = await one(env, 'SELECT * FROM orders WHERE id=?', String(b.orderId || ''));
  if (!o || !key || key.length > 200 || o.mode !== mode) throw new Stop(404, '주문을 찾을 수 없습니다');
  if (o.status !== 'READY') { if (o.payment_key === key && o.status === 'PAID') return link(env, o); throw new Stop(409, '이미 처리된 주문입니다'); }
  if (Number(b.amount) !== o.amount) { await log(env, o.id, 'AMOUNT_MISMATCH'); throw new Stop(400, '결제 금액이 주문과 다릅니다. 결제되지 않았습니다'); }
  let r;
  try { r = await toss(env, '/confirm', { paymentKey: key, orderId: o.id, amount: o.amount }, o.id); } catch { r = null; }
  if (!r || !r.ok) { try { r = await toss(env, '/' + encodeURIComponent(key)); } catch { r = null; } }  // 답이 끊겼으면 실제 결과를 다시 물어본다
  if (!r) throw new Stop(502, '결제 결과를 확인하는 중입니다. 잠시 뒤 이 화면을 새로고침해 주세요');
  if (!r.ok || !matches(r.d, o)) { await log(env, o.id, 'CONFIRM_FAIL ' + String(r.d.code || r.d.status || '').slice(0, 60)); throw new Stop(402, '결제가 완료되지 않았습니다'); }
  return link(env, await markPaid(env, o, key));
}

async function owned(req, env) {
  const b = await body(req), o = await one(env, 'SELECT * FROM orders WHERE id=? AND email=?', String(b.order_id || ''), mail(b.email));
  if (!o || o.status === 'READY') throw new Stop(404, '주문번호와 메일을 확인해 주세요');
  return [o, b];
}
const lookup = async (req, env) => { const [o] = await owned(req, env); return o.status === 'PAID' ? link(env, o) : json(show(o)); };
async function askRefund(req, env) {
  const [o, b] = await owned(req, env), why = text(b.reason, 500, '이유');
  if (!await run(env, "UPDATE orders SET status='REFUND_REQUESTED', refund_reason=?, refund_requested_at=? WHERE id=? AND status='PAID'", why, now(), o.id)) throw new Stop(409, '이미 접수됐거나 환불된 주문입니다');
  await log(env, o.id, 'REFUND_REQUESTED');
  return json({ ok: true, message: '환불 신청을 받았습니다. 확인 뒤 처리합니다' });
}
async function inquiry(req, env) {
  const b = await body(req), id = 'q_' + rand(8);
  await run(env, 'INSERT INTO inquiries (id,order_id,email,message,created_at) VALUES (?,?,?,?,?)', id, String(b.order_id || '').slice(0, 64), mail(b.email), text(b.message, 1000, '내용'), now());
  return json({ ok: true, id, message: '문의를 받았습니다. 개별 사건에 대한 법률상담은 답해 드릴 수 없습니다' });
}

async function download(env, token) {
  const t = /^[0-9a-f]{64}$/.test(token) && await one(env, 'SELECT order_id FROM tokens WHERE hash=?', await sha(token));
  const o = t && await one(env, 'SELECT * FROM orders WHERE id=?', t.order_id);
  if (!o || o.status !== 'PAID') throw new Stop(404, '내려받을 수 없는 주소입니다');
  const p = await one(env, 'SELECT file_key FROM products WHERE id=?', o.product_id);
  const f = await env.FILES.get(o.mode === 'live' ? p.file_key : 'test/sample.pdf');  // 시험 결제에는 진짜 자료를 주지 않는다
  if (!f) { await log(env, o.id, 'FILE_MISSING'); throw new Stop(500, '파일을 준비하지 못했습니다. 문의를 남겨 주세요'); }
  if (!await run(env, "UPDATE orders SET dl_count=dl_count+1, first_dl_at=COALESCE(first_dl_at,?) WHERE id=? AND status='PAID' AND dl_count<? AND dl_until>?", now(), o.id, DL_MAX, now())) throw new Stop(410, '내려받을 수 있는 기간이나 횟수가 끝났습니다');
  return new Response(f.body, { headers: { 'content-type': 'application/pdf', 'content-disposition': `attachment; filename*=UTF-8''${encodeURIComponent(o.product_name)}.pdf`, 'cache-control': 'private, no-store', 'referrer-policy': 'no-referrer', 'x-robots-tag': 'noindex' } });
}

async function webhook(req, env) {
  needPay(env);
  const raw = await req.text(), at = req.headers.get('tosspayments-webhook-transmission-time') || '', sig = req.headers.get('tosspayments-webhook-signature') || '';
  if (raw.length > 60000 || !env.TOSS_SECURITY_KEY || !(Math.abs(Date.now() - Date.parse(at)) < 300000)) throw new Stop(401, 'no');
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(env.TOSS_SECURITY_KEY), { name: 'HMAC', hash: 'SHA-256' }, false, ['verify']);
  let ok = false;
  for (const s of sig.split(',')) { const m = s.trim().match(/^(?:v1[:=])?([A-Za-z0-9+/=]{40,})$/); if (m) try { ok ||= await crypto.subtle.verify('HMAC', k, Uint8Array.from(atob(m[1]), c => c.charCodeAt(0)), new TextEncoder().encode(`${raw}:${at}`)); } catch { } }
  if (!ok) throw new Stop(401, 'no');
  let d = {}; try { d = JSON.parse(raw).data || {}; } catch { }
  const o = await one(env, 'SELECT * FROM orders WHERE id=?', String(d.orderId || ''));
  if (!o || !d.paymentKey) return json({ ok: true });
  const r = await toss(env, '/' + encodeURIComponent(d.paymentKey));  // 알림 내용도 그대로 믿지 않고 다시 물어본다
  if (!r.ok) throw new Stop(502, 'retry');
  if (matches(r.d, o)) await markPaid(env, o, d.paymentKey);
  else if (r.d.status === 'CANCELED' && r.d.orderId === o.id && o.payment_key === d.paymentKey) await refunded(env, o.id);
  return json({ ok: true });
}
async function refunded(env, id) { if (await run(env, "UPDATE orders SET status='REFUNDED', refunded_at=? WHERE id=? AND status IN ('PAID','REFUND_REQUESTED')", now(), id)) await log(env, id, 'REFUNDED'); }

async function admin(req, env, path) {
  const t = (req.headers.get('authorization') || '').replace(/^Bearer /, '');
  if (!env.ADMIN_TOKEN || env.ADMIN_TOKEN.length < 32 || !await same(t, env.ADMIN_TOKEN)) throw new Stop(401, '관리자만 볼 수 있습니다');
  if (path === 'summary' && req.method === 'GET') return json({  // 메일 주소 없이 숫자만. 관리 화면 장부로 옮길 때 쓴다
    mode: payMode(env) || 'off', orders: await all(env, "SELECT id, product_id, amount, status, mode, paid_at, refunded_at FROM orders WHERE status<>'READY' ORDER BY paid_at DESC LIMIT 500"), hits: await all(env, 'SELECT * FROM hits ORDER BY day DESC LIMIT 1000') });
  if (path === 'support' && req.method === 'GET') return json({ refunds: await all(env, "SELECT id,email,product_name,amount,refund_reason,refund_requested_at,first_dl_at FROM orders WHERE status='REFUND_REQUESTED'"), inquiries: await all(env, "SELECT * FROM inquiries WHERE status='OPEN' ORDER BY created_at") });
  if (path === 'refund' && req.method === 'POST') {
    needPay(env); const b = await body(req), o = await one(env, "SELECT * FROM orders WHERE id=? AND status IN ('PAID','REFUND_REQUESTED')", String(b.order_id || ''));
    if (!o || o.mode !== payMode(env)) throw new Stop(404, '환불할 주문이 없습니다');
    if (Number(b.amount) !== o.amount) throw new Stop(400, '확인용 금액이 주문과 다릅니다');
    const r = await toss(env, `/${encodeURIComponent(o.payment_key)}/cancel`, { cancelReason: text(b.reason, 200, '이유') }, 'refund-' + o.id);
    if (!r.ok || r.d.status !== 'CANCELED') { await log(env, o.id, 'REFUND_FAIL'); throw new Stop(502, '환불이 끝나지 않았습니다. 토스 화면에서 확인해 주세요'); }
    await refunded(env, o.id); return json({ ok: true });
  }
  if (path === 'inquiry-done' && req.method === 'POST') return json({ ok: !!await run(env, "UPDATE inquiries SET status='DONE' WHERE id=?", String((await body(req)).id || '')) });
  throw new Stop(404, '없는 기능입니다');
}

async function hit(req, env) {  // 누가 왔는지는 저장하지 않고 하루 몇 번인지만 센다
  const b = await body(req), video = /^[\w-]{11}$/.test(b.video || '') ? b.video : '', c = b.kind === 'click' ? 1 : 0;
  if (!await one(env, 'SELECT id FROM products WHERE id=?', String(b.product_id || ''))) return json({ ok: false });
  await run(env, 'INSERT INTO hits VALUES (?,?,?,?,?) ON CONFLICT(day,product_id,video) DO UPDATE SET visits=visits+excluded.visits, clicks=clicks+excluded.clicks', new Date(Date.now() + 324e5).toISOString().slice(0, 10), b.product_id, video, 1 - c, c);
  return json({ ok: true });
}

const POST = { '/api/orders': createOrder, '/api/pay/confirm': confirm, '/api/order': lookup, '/api/refund-request': askRefund, '/api/inquiries': inquiry, '/api/hit': hit, '/api/toss/webhook': webhook };
export async function handle(req, env) {
  const u = new URL(req.url), path = u.pathname;
  try {
    if (path.startsWith('/api/admin/')) return await admin(req, env, path.slice(11));
    if (path.startsWith('/dl/') && req.method === 'GET') return await download(env, path.slice(4));
    if (path === '/api/products' && req.method === 'GET') return json({ open: !!payMode(env), products: payMode(env) ? await all(env, 'SELECT id,name,price FROM products WHERE on_sale=1 ORDER BY price') : [] });
    if (POST[path] && req.method === 'POST') {
      const from = req.headers.get('origin');
      if (path !== '/api/toss/webhook' && from !== u.origin) throw new Stop(403, '이 화면에서는 할 수 없습니다');
      return await POST[path](req, env);
    }
    if (path.startsWith('/api/')) throw new Stop(404, '없는 주소입니다');
    return env.ASSETS ? env.ASSETS.fetch(req) : new Response('not found', { status: 404 });
  } catch (e) {
    if (e instanceof Stop) return json({ error: e.message }, e.status);
    console.error('error', e?.name); return json({ error: '잠시 문제가 생겼습니다. 다시 해 주세요' }, 500);  // 메일·열쇠가 기록에 남지 않게 이름만
  }
}
export default { fetch: handle };
