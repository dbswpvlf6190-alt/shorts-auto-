// 구매 화면 공통. 서버 글자는 textContent로만 넣는다.
export const $ = s => document.querySelector(s);
export const say = (t, bad) => { const m = $('#msg'); m.textContent = t; m.className = bad ? 'bad' : ''; };
export async function api(path, body) {
  const r = await fetch(path, { method: body ? 'POST' : 'GET', body: body && JSON.stringify(body), headers: body ? { 'content-type': 'application/json' } : {} });
  const d = await r.json().catch(() => ({ error: '잠시 문제가 생겼습니다. 다시 해 주세요' }));
  if (!r.ok) throw new Error(d.error); return d;
}
export const won = n => n.toLocaleString('ko-KR') + '원';
export const day = s => s ? new Date(s).toLocaleDateString('ko-KR') : '';
