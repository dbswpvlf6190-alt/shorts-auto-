// 증거형 카드용: 국가법령정보센터(law.go.kr) 실제 화면에서 조문 몇 줄만 찍는다(Node 22+, 설치된 크롬을 따로 띄운 빈 창으로 씀).
// 사용: node scripts/capture_law.mjs '{"url":"https://www.law.go.kr/법령/상속세및증여세법/제53조","article":"제53조(증여재산 공제)","from":"4. 제2호","to":"1천만원","mask":"1천만원","underline":"3촌 이내의 인척"}' <항목 폴더>
// 판결문도 된다(url 끝을 /판례/(2006다25103), article을 "【이"로). 글씨를 크게 하려면 "vw":300 처럼 화면을 좁힌다(기본 390). 하급심 화면(precInfoP.do?precSeq=…)은 안쪽 칸이 스크롤되므로 "inner":true 를 붙인다.
// 결과: <항목 폴더>/evidence.png 와 meta의 card.evidence에 넣을 값(mask·underline 좌표)을 출력한다. 글자를 못 찾으면 멈춘다(지어내지 않는다).
import { spawn } from 'child_process'; import fs from 'fs'; import os from 'os'; import path from 'path';
const o = JSON.parse(process.argv[2]), out = process.argv[3], port = 9400 + (process.pid % 500);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'lawcap-')), sleep = t => new Promise(r => setTimeout(r, t));
const p = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--no-first-run', '--window-size=390,1400', 'about:blank'], { stdio: 'ignore' });
const find = o => {
  const docs = []; const walk = (d, x, y) => { docs.push([d, x, y]); for (const f of d.querySelectorAll('iframe')) try { const b = f.getBoundingClientRect(); if (f.contentDocument) walk(f.contentDocument, x + b.x, y + b.y); } catch { } }; walk(document, 0, 0);
  for (const [d, ox, oy] of docs) {
    if (!d.body) continue; const w = d.createTreeWalker(d.body, 4), ns = []; let s = '';
    for (let n; n = w.nextNode();) { if (['SCRIPT', 'STYLE'].includes(n.parentElement.tagName)) continue; ns.push([n, s.length]); s += n.data; }
    const vis = i => { const [n] = ns.findLast(z => z[1] <= i); return n.parentElement.getClientRects().length > 0; };
    let a = -1; do { a = s.indexOf(o.article, a + 1); } while (a >= 0 && !vis(a)); if (a < 0) continue;
    const at = (t, i0) => { const i = s.indexOf(t, i0); if (i < 0) return null; const j = i + t.length, A = ns.findLast(z => z[1] <= i), B = ns.findLast(z => z[1] < j), r = d.createRange(); r.setStart(A[0], i - A[1]); r.setEnd(B[0], j - B[1]); return { r, i, j }; };
    const f = at(o.from, a); if (!f) continue; const t = at(o.to, f.i), m = at(o.mask, f.i), u = at(o.underline, f.i); if (!t || !m || !u) return { err: '글자를 못 찾음', t: !!t, m: !!m, u: !!u };
    if (o.scroll) f.r.startContainer.parentElement.scrollIntoView({ block: 'center', behavior: 'instant' });
    if (o.scroll && o.inner) { const y = f.r.getClientRects()[0].top - 500; let e = f.r.startContainer.parentElement; while (e && !(e.scrollHeight > e.clientHeight + 50 && /auto|scroll/.test(getComputedStyle(e).overflowY))) e = e.parentElement; (e || document.scrollingElement).scrollTop += y; }
    const q = z => [...z.r.getClientRects()].map(b => [b.left + ox, b.top + oy, b.right + ox, b.bottom + oy]);
    return { sx: scrollX, sy: scrollY, from: q(f), to: q(t), mask: q(m), under: q(u), text: s.slice(f.i, t.j) };
  } return { err: '조문 없음' };
};
try {
  let t; for (let i = 0; i < 40 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page'); } catch { } }
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r); let id = 0; const cb = {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && cb[m.id]) { cb[m.id](m); delete cb[m.id]; } };
  const send = (method, params = {}) => new Promise(r => { cb[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
  const run = async scroll => (await send('Runtime.evaluate', { expression: `(${find})(${JSON.stringify({ ...o, scroll })})`, returnByValue: true })).result?.result?.value;
  await send('Emulation.setDeviceMetricsOverride', { width: o.vw ?? 390, height: 1400, deviceScaleFactor: 3, mobile: false });
  await send('Page.navigate', { url: o.url });
  let r; for (let i = 0; i < 80; i++) { await sleep(500); r = await run(); if (r && !r.err) break; }
  if (!r || r.err) throw new Error(JSON.stringify(r));
  await sleep(1500); let s, same = false;  // 찍기 전후의 글자 위치가 같을 때만 쓴다(늦게 뜨는 화면 때문에 한 줄 밀린 적 있음)
  const shot = async r => { const all = [...r.from, ...r.to, ...r.mask, ...r.under], y0 = Math.min(...all.map(b => b[1])) - 6, y1 = Math.max(...all.map(b => b[3])) + 6, x0 = o.x0 ?? 58; return { y0, x0, x: x0 + r.sx, y: y0 + r.sy, width: (o.vw ?? 390) - 24 - x0, height: y1 - y0, scale: 1 }; };
  if (o.hideFloat) await send('Runtime.evaluate', { expression: `(function h(d){for(const e of d.querySelectorAll('*')){const c=getComputedStyle(e),b=e.getBoundingClientRect();if((c.position==='fixed'||c.position==='sticky'||c.position==='absolute')&&b.width>0&&b.width<90&&b.height<90&&!e.innerText?.trim().match(/[가-힣]{12,}/))e.style.visibility='hidden';}for(const f of d.querySelectorAll('iframe'))try{h(f.contentDocument)}catch{}})(document)` });  // 글자를 가리는 떠 있는 단추만 숨긴다(본문은 그대로)
  let c; await run(true); for (let i = 0; i < 10 && !same; i++) { await sleep(700); const a = await run(); c = await shot(a); const { x, y, width, height, scale } = c; s = await send('Page.captureScreenshot', { format: 'png', clip: { x, y, width, height, scale } }); r = await run(); same = JSON.stringify(a) === JSON.stringify(r); if (!same) console.error('다시 찍음', a.sy, r.sy, a.from[0][1], r.from[0][1]); }
  if (!same) throw new Error('화면이 계속 움직임');
  const { x0, y0 } = c, clip = c;
  fs.mkdirSync(out, { recursive: true }); fs.writeFileSync(path.join(out, 'evidence.png'), Buffer.from(s.result.data, 'base64'));
  const box = b => [b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0].map(v => Math.round(v * 3));
  console.log(JSON.stringify({ image: 'evidence.png', mask: r.mask.map(box), underline: r.under.map(box), size: [clip.width * 3, Math.round(clip.height * 3)], text: r.text, url: o.url }, null, 1));
  send('Browser.close'); await sleep(400);
} catch (e) { console.error('ERROR', e.message); process.exitCode = 1; } finally { p.kill(); }
