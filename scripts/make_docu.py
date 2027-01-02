"""롱폼 다큐 화면(2027-01-01, 사장님 개선 지시서 "판례 법률 다큐멘터리"). 이미 만든 롱폼의 목소리·대본은 그대로 두고 화면만 새로 그린다.
  python scripts/make_docu.py --shots input/longform/NN_*/_docuNN.py --src <원본 렌더 폴더> --out-dir <새 폴더> [--still [번호 …]] [--jobs 6]
원본 폴더는 읽기만 한다. 결과: <새 폴더>/docu.mp4 · captions.srt · shots.json. 업로드는 하지 않는다.
--shots 파일에는 IMG(그림 이름 → 경로), DOC(판결문 캡처 폴더), SHOTS(장면 목록), HUD(다섯 칸이 채워지는 때), CHAP(장 이름)이 있다.
장면 = (장면 번호, 바뀌는 낱말 또는 None, 종류, 설정). 종류: img(사진) · split(양쪽 대립) · paper(유언장 종이) · doc(판결문·법 조문 실제 화면)
설정: src, cam=[x,y,확대, x,y,확대], src_l/src_r, rows/fill/focus, doc/hl/head, tag(화면 왼쪽 위 구분표), dark, tr(들어오는 방식: cut·fade·push·zoom), ov=[겹쳐 그릴 것]
ov: big(큰 글자) · opt(퀴즈) · vs(양쪽 비교) · line(연표) · list(차례 목록) · coins(돈 나누기) · cal(한 주 달력) · homes(집 세기) · chap(장 이름) · case(판결 번호) · stamp(도장처럼 찍히는 글자)
글자 표시: {노랑} [빨강] <초록>. at = 그 낱말이 들릴 때 나온다. 효과음은 넣지 않는다."""
import argparse, glob, importlib.util, json, math, os, re, subprocess, sys, time, wave
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_longform as L
if (sys.stdout.encoding or "").lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
W, H, FPS = 1920, 1080, 30
NAVY, GOLD, RED, GREEN, WHITE = (20, 32, 56), (255, 214, 0), (255, 76, 66), (60, 214, 130), (255, 255, 255)
PAPER, INK, SEAL = (250, 245, 232), (34, 32, 40), (206, 40, 36)
HAND = ("C:/Windows/Fonts/batang.ttc", 2)
NAMES = ["도장", "주소", "날짜", "이름", "내용 전부"]
TR = 0.40
CAP_MAX, CAP_SIZE = 22, 76
COL = {"white": WHITE, "gold": GOLD, "red": RED, "green": GREEN}


@lru_cache(None)
def font(size, weight=900):
    f = ImageFont.truetype(os.path.join(L.base.BASE_DIR, "assets", "fonts", "NotoSansKR-VF.ttf"), size); f.set_variation_by_axes([weight]); return f


@lru_cache(None)
def hand(size):
    return ImageFont.truetype(HAND[0], size, index=HAND[1])


def clamp(x):
    return min(max(x, 0.0), 1.0)


def ease(x):
    return 1 - (1 - clamp(x)) ** 3


def smooth(x):
    x = clamp(x); return x * x * (3 - 2 * x)


def rich(s):
    out = []
    for m in re.finditer(r"\{(.+?)\}|\[(.+?)\]|<(.+?)>|([^{\[<]+)", s):
        out += [(t, c) for t, c in zip(m.groups(), (GOLD, RED, GREEN, None)) if t]
    return out


def plain(s):
    return "".join(t for t, _ in rich(s))


@lru_cache(300)
def text_layer(s, size, base=WHITE, weight=900, stroke=None):
    """글자 한 줄을 투명 바탕에. 그림 위에서도 읽히게 검은 테두리와 번진 그림자를 넣는다"""
    f = font(size, weight); segs = rich(s); st = max(3, size // 18) if stroke is None else stroke; pad = st * 4 + 6
    w = int(sum(f.getlength(t) for t, _ in segs)); im = Image.new("RGBA", (w + pad * 2, int(size * 1.42) + pad * 2), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((pad, im.height // 2), plain(s), font=f, fill=210, anchor="lm", stroke_width=st)
    im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(st * 1.3))); d = ImageDraw.Draw(im); x = pad
    for t, c in segs:
        d.text((x, im.height // 2), t, font=f, fill=(c or base) + (255,), anchor="lm", stroke_width=st, stroke_fill=(6, 8, 14, 255)); x += f.getlength(t)
    return im


def put(im, lay, cx, cy, a=1.0, z=1.0, anchor="c"):
    """투명 층을 (cx,cy)에 붙인다"""
    if a <= 0.01: return
    if abs(z - 1) > 0.004: lay = lay.resize((max(1, int(lay.width * z)), max(1, int(lay.height * z))), Image.BILINEAR)
    x = int(cx - lay.width / 2) if anchor == "c" else int(cx) if anchor == "l" else int(cx - lay.width)
    m = lay.getchannel("A"); m = m if a >= 0.99 else m.point(lambda v: int(v * a)); im.paste(lay.convert("RGB"), (x, int(cy - lay.height / 2)), m)


@lru_cache(300)
def pill(s, size, bg, fg, radius=14, px=22, py=10, a=235):
    f = font(size, 800); w = int(f.getlength(s)) + px * 2; h = int(size * 1.3) + py * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=bg + (a,)); d.text((w / 2, h / 2), s, font=f, fill=fg + (255,), anchor="mm"); return im


@lru_cache(300)
def box(w, h, fill, a, outline=None, width=4, radius=26):
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), radius * 2, fill=fill + (a,), outline=outline and outline + (255,), width=width * 2)
    return im.resize((w, h), Image.LANCZOS)


# ── 바탕 ───────────────────────────────────────────────
@lru_cache(10)
def photo(path, dark=1.0, blur=0):
    im = Image.open(path).convert("RGB")
    if im.width < 2200: im = im.resize((2240, int(im.height * 2240 / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return ImageEnhance.Brightness(im).enhance(dark) if dark != 1 else im


def crop(im, x, y, z, w=W, h=H):
    iw, ih = im.size; z = max(z, 1.0); cw = min(iw, ih * w / h) / z; ch = cw * h / w
    x0 = min(max(x * iw - cw / 2, 0), iw - cw); y0 = min(max(y * ih - ch / 2, 0), ih - ch)
    return im.resize((w, h), Image.BICUBIC if cw < w else Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def cam_at(cam, p):
    p = 0.55 * p + 0.45 * smooth(p); return [a + (b - a) * p for a, b in zip(cam[:3], cam[3:])]


@lru_cache(None)
def shade():
    """가장자리와 자막 자리를 어둡게 눌러 글자가 읽히게 한다"""
    y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]; v = np.clip((x ** 2 * 0.75 + y ** 2 * 0.65) - 0.42, 0, 1) * 150
    a = np.maximum(v, np.clip((np.arange(H) - 760) / 260, 0, 1)[:, None] * 165); a = np.maximum(a, np.clip((130 - np.arange(H)) / 130, 0, 1)[:, None] * 130)
    return Image.fromarray(a.astype("uint8"))


PW, PH = 3000, 1700; PX0, PX1, PY0, RH = 730, 2270, 250, 200


def row_y(i):
    return PY0 + 60 + RH * i + RH / 2


@lru_cache(24)
def sheet(js, bg):
    """유언장 종이 한 장(큰 바탕). rows = 다섯 칸의 글, 상태 ok·bad·empty·seal"""
    rows = json.loads(js); im = photo(bg, 0.5, 22).resize((PW, PH)).convert("RGB"); y1 = PY0 + 120 + RH * 5
    sh = Image.new("L", (PW, PH), 0); ImageDraw.Draw(sh).rectangle((PX0 + 16, PY0 + 26, PX1 + 20, y1 + 34), fill=210); im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(26)))
    n = np.random.default_rng(4).normal(0, 1.5, (24, 24)); tex = Image.fromarray(np.clip(244 + n, 0, 255).astype("uint8")).resize((PX1 - PX0, y1 - PY0), Image.BICUBIC)
    im.paste(Image.merge("RGB", [tex, tex.point(lambda v: v - 5), tex.point(lambda v: v - 18)]), (PX0, PY0)); d = ImageDraw.Draw(im)
    for i, (v, s) in enumerate(rows):
        y = row_y(i)
        if s == "bad": d.rectangle((PX0 + 24, y - RH / 2 + 8, PX1 - 24, y + RH / 2 - 8), fill=(252, 216, 208))
        if s == "now": d.rectangle((PX0 + 24, y - RH / 2 + 8, PX1 - 24, y + RH / 2 - 8), fill=(255, 238, 176))
        if i: d.line((PX0 + 50, y - RH / 2, PX1 - 50, y - RH / 2), fill=(212, 200, 176), width=3)
        col = {"ok": (24, 150, 88), "seal": (24, 150, 88), "bad": SEAL, "empty": (160, 150, 134), "now": (160, 150, 134)}[s]
        d.ellipse((PX0 + 56, y - 46, PX0 + 148, y + 46), fill=col); d.text((PX0 + 102, y), str(i + 1), font=font(56), fill=WHITE, anchor="mm")
        d.text((PX0 + 184, y), NAMES[i], font=font(66), fill=INK if s != "empty" else (150, 142, 128), anchor="lm"); vx = PX0 + 500
        if s in ("empty", "now") or (s == "bad" and not v): d.line((vx, y + 46, PX1 - 90, y + 46), fill=SEAL if s == "bad" else (176, 166, 146), width=4)
        if s == "bad" and not v: d.text((vx + 10, y), "비어 있음", font=font(70), fill=SEAL, anchor="lm")
        if s in ("ok", "bad") and v:
            sz = 90
            while hand(sz).getlength(v) > PX1 - 70 - vx: sz -= 2
            d.text((vx, y), v, font=hand(sz), fill=SEAL if s == "bad" else INK, anchor="lm")
        if s == "seal": paste_seal(im, vx + 90, y, 1)
    return im


def paste_seal(im, cx, cy, z):
    s = int(150 * z); q = Image.new("RGBA", (320, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.ellipse((10, 10, 310, 310), outline=SEAL + (240,), width=22); d.text((160, 160), "인", font=hand(190), fill=SEAL + (240,), anchor="mm")
    q = q.rotate(-7, resample=Image.BICUBIC).resize((s, s), Image.LANCZOS); im.paste(q, (int(cx - s / 2), int(cy - s / 2)), q)


def draw_paper(s, t):
    """fill = {칸: 나오는 때}: 그 칸이 비어 있다가 글씨가 써지거나 도장이 찍힌다. focus = 카메라가 다가갈 칸"""
    rows = [list(r) for r in s["rows"]]; fills = {int(k): v for k, v in s.get("fill", {}).items()}; before = [list(r) for r in rows]
    for i, at in fills.items():
        if t < at + (0.14 if rows[i][1] == "seal" else 0.0): before[i] = ["", "now" if at - t < 0.9 else "empty"]
    im = sheet(json.dumps(before, ensure_ascii=False), s["bg"]); shake = 0; live = []
    for i, at in fills.items():
        q = t - at
        if rows[i][1] == "seal" and 0 <= q < 0.14: live.append((i, q))
        if rows[i][1] == "seal" and 0.14 <= q < 0.5: shake = math.exp(-(q - 0.14) * 12) * math.sin((q - 0.14) * 70) * 11
        if rows[i][1] in ("ok", "bad") and 0 <= q < 0.7: live.append((i, q))
    if live:
        im = im.copy()
        for i, q in live:
            y = row_y(i); vx = PX0 + 500
            if rows[i][1] == "seal": paste_seal(im, vx + 90, y - 60 * (1 - q / 0.14), 2.2 - 1.2 * q / 0.14)
            else:  # 글씨가 왼쪽부터 써지는 모습: 아직 안 쓴 쪽을 빈칸으로 덮는다
                x = int(vx + (PX1 - 60 - vx) * ease(q / 0.7)); d = ImageDraw.Draw(im); d.rectangle((x, y - RH / 2 + 12, PX1 - 30, y + RH / 2 - 10), fill=(252, 216, 208) if rows[i][1] == "bad" else (244, 239, 226))
    a = s.get("focus"); wide = (PW / 2, 884, 2830)
    def view(f): return wide if f is None else (PX0 + 745, row_y(f) + 100, 1610)
    v0, v1 = view(s.get("focus0", None)), view(a); p = smooth(t / min(s["dur"], s.get("move", 1.6))); cx, cy, cw = [q0 + (q1 - q0) * p for q0, q1 in zip(v0, v1)]; cw *= 1 - 0.035 * t / s["dur"]
    ch = cw * H / W; x0 = min(max(cx - cw / 2 + shake, 0), PW - cw); y0 = min(max(cy - ch / 2 + shake * 0.6, 0), PH - ch)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


@lru_cache(8)
def doc_card(folder):
    info = json.load(open(os.path.join(folder, "info.json"), encoding="utf-8")); im = Image.open(os.path.join(folder, "clip.png")).convert("RGB"); z = min(1560 / im.width, 560 / im.height)
    im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS); return im, [[v * z for v in b] for b in info["mask"]]


def draw_doc(s, t):
    """국가법령정보센터 실제 화면. hl 때부터 형광펜이 그어진다"""
    im = crop(photo(s["bg"], 0.34, 14), *cam_at(s["cam"], t / s["dur"])); card, boxes = doc_card(s["doc"]); cw, ch = card.width + 96, card.height + 150
    c = card.copy(); tot = sum(b[2] - b[0] for b in boxes); done = tot * smooth((t - s["hl"]) / 0.9) if t > s["hl"] else 0
    for b in boxes:
        w = min(done, b[2] - b[0]); done -= w
        if w > 2:
            reg = (int(b[0]) - 4, int(b[1]) + 4, int(b[0] + w) + 4, int(b[3]) - 2); part = c.crop(reg); c.paste(Image.composite(part, Image.new("RGB", part.size, (255, 226, 60)), part.convert("L").point(lambda v: 255 if v < 150 else 0)), reg[:2])
    p = box(cw, ch, (248, 249, 252), 255, None, 0, 18).copy(); p.paste(c, (48, 104)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, cw - 1, 74), 18, fill=NAVY + (255,)); d.rectangle((0, 40, cw - 1, 74), fill=NAVY + (255,))
    site = s.get("site", "국가법령정보센터") + " 실제 화면"; hs = 38
    while font(hs, 800).getlength(s["head"]) > cw - 100 - font(28, 600).getlength(site): hs -= 1
    d.text((40, 37), s["head"], font=font(hs, 800), fill=GOLD + (255,), anchor="lm"); d.text((cw - 36, 37), site, font=font(28, 600), fill=(200, 210, 230, 255), anchor="rm")
    q = ease(t / 0.45); sh = Image.new("RGBA", (cw + 80, ch + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, cw + 40, ch + 50), 20, fill=(0, 0, 0, 190)); z = (0.94 + 0.06 * q) * (1 + 0.028 * t / s["dur"])
    cy = 470 + 50 * (1 - q); put(im, _blur(cw, ch), W / 2 + 6, cy + 14, q, z); put(im, p, W / 2, cy, q, z); return im


@lru_cache(20)
def _blur(cw, ch):
    sh = Image.new("RGBA", (cw + 120, ch + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((60, 60, cw + 60, ch + 60), 20, fill=(0, 0, 0, 200)); return sh.filter(ImageFilter.GaussianBlur(22))


def draw_base(s, t):
    k = s["kind"]; p = clamp(t / s["dur"])
    if k == "paper": return draw_paper(s, t)
    if k == "doc": return draw_doc(s, t)
    if k == "split":
        q = ease(t / 0.5); im = Image.new("RGB", (W, H)); im.paste(crop(photo(s["src_l"], s.get("dark", 0.72)), *cam_at(s.get("cam_l", [.5, .5, 1.08, .5, .5, 1.2]), p), W // 2, H), (int(-W / 2 * (1 - q)), 0))
        im.paste(crop(photo(s["src_r"], s.get("dark", 0.72)), *cam_at(s.get("cam_r", [.5, .5, 1.2, .5, .5, 1.08]), p), W // 2, H), (int(W - W / 2 * q), 0)); ImageDraw.Draw(im).rectangle((W // 2 - 4, 0, W // 2 + 4, int(H * q)), fill=GOLD); return im
    x, y, z = cam_at(s["cam"], p); return crop(photo(s["src"], s.get("dark", 1.0)), x + 0.0022 * math.sin(t * 1.1), y + 0.0026 * math.sin(t * 0.8 + 1), z)


# ── 겹쳐 그리기 ────────────────────────────────────────
POS = {"c": (W / 2, 470, "c"), "l": (110, 470, "l"), "r": (W - 110, 470, "r"), "t": (W / 2, 250, "c"), "b": (W / 2, 720, "c")}


def ov_big(im, o, q):
    x, y, an = POS[o.get("pos", "c")]; n = len(o["lines"]); sz = o.get("size", 130); y = o.get("y", y)
    for i, ln in enumerate(o["lines"]):
        k = q - 0.22 * i
        if k < 0: continue
        if o.get("count") and i == 0: v = o["count"] * ease(k / 0.7); ln = ln.replace("#", f"{v:,.0f}")
        put(im, text_layer(ln, sz), x, y + (i - (n - 1) / 2) * sz * 1.28 + 26 * (1 - ease(k / 0.3)), ease(k / 0.25), 1 + 0.02 * min(q, 4) / 4, an)


def ov_stamp(im, o, q):
    """판결 결과가 도장처럼 찍힌다"""
    x, y, an = POS[o.get("pos", "c")]; y = o.get("y", y); c = COL[o.get("col", "red")]; f = text_stamp(o["text"], o.get("size", 210), c); z = 1 + 1.1 * (1 - clamp(q / 0.16)) ** 2; put(im, f, x, y, clamp(q / 0.1), z, an)


@lru_cache(20)
def text_stamp(s, size, c):
    f = font(size); w = int(f.getlength(s)) + size; h = int(size * 1.55); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, w - 9, h - 9), 30, fill=(10, 12, 20, 150), outline=c + (255,), width=max(10, size // 15)); d.text((w / 2, h / 2 - size * 0.04), s, font=f, fill=c + (255,), anchor="mm")
    return im.rotate(4, expand=True, resample=Image.BICUBIC)


def ov_opt(im, o, q):
    """퀴즈: 질문 → 두 갈래 → 남은 시간 고리. ans가 있으면 정답에 불이 들어온다"""
    for i, ln in enumerate(o["q"]): put(im, text_layer(ln, 92), W / 2, 205 + i * 118, ease((q - 0.1 * i) / 0.3))
    w, h = 760, 210; top = 330 + 118 * len(o["q"]) - 20
    for i, s in enumerate(o["o"]):
        k = ease((q - o.get("o_at", 0.5) - 0.18 * i) / 0.35)
        if k <= 0: continue
        on = o.get("ans") == i; off = o.get("ans") is not None and not on; c = (GREEN if o.get("good", True) else RED) if on else (120, 132, 160); cx = W / 2 + (-1 if i == 0 else 1) * (w / 2 + 24) + (-1 if i == 0 else 1) * 120 * (1 - k)
        put(im, box(w, h, (16, 64, 44) if on and o.get("good", True) else (92, 20, 22) if on else NAVY, 225, c, 7 if on else 4), cx, top + h / 2, k * (0.45 if off else 1), 1 + (0.05 * math.exp(-q * 5) if on else 0))
        put(im, text_layer(s, 74, stroke=3), cx, top + h / 2, k * (0.45 if off else 1))
    if o.get("wait"):
        a, b = o["wait"]; t = q + o["t0"]
        if a <= t <= b:
            r = 64; cx, cy = W / 2, top + h + 92; lay = Image.new("RGBA", (r * 4 + 40, r * 4 + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.ellipse((20, 20, r * 4 + 20, r * 4 + 20), fill=(10, 14, 26, 215)); d.arc((32, 32, r * 4 + 8, r * 4 + 8), -90, -90 + 360 * (b - t) / (b - a), fill=GOLD + (255,), width=20)
            d.text((r * 2 + 20, r * 2 + 16), str(min(3, int(math.ceil((b - t) / (b - a) * 3)))), font=font(140), fill=WHITE + (255,), anchor="mm"); put(im, lay.resize((r * 2 + 20, r * 2 + 20), Image.LANCZOS), cx, cy)


def ov_vs(im, o, q):
    """양쪽 비교: 왼쪽·오른쪽 제목과 결론. r_at = 오른쪽이 나오는 때(장면 안 초)"""
    if o.get("title"): put(im, text_layer(o["title"], 72), W / 2, 190, ease(q / 0.3))
    for i, sd in enumerate(("l", "r")):
        k = q + o["t0"] - o.get(sd + "_at", o["t0"] + 0.3 * i)
        if k < 0: continue
        name, lines, c = o[sd]; cx = W * (0.25 if i == 0 else 0.75); e = ease(k / 0.35); put(im, pill(name, 52, NAVY, WHITE, 16, 30, 12), cx, 320, e)
        for j, ln in enumerate(lines): put(im, text_layer(ln, o.get("size", 92), COL[c]), cx, 470 + j * 122 + 20 * (1 - ease((k - 0.15 * j) / 0.3)), ease((k - 0.15 * j) / 0.3))


def ov_line(im, o, q):
    """연표: 점이 말에 맞춰 켜지고 선이 이어진다"""
    n = len(o["pts"]); xs = [W * (0.2 + 0.6 * i / max(n - 1, 1)) for i in range(n)]; y = 430; t = q + o["t0"]; ks = [clamp((t - p["at"]) / 0.45) for p in o["pts"]]; d = ImageDraw.Draw(im)
    put(im, box(1760, 430, (8, 12, 24), 175, None, 0, 30), W / 2, 455, ease(q / 0.3)); d.line((xs[0], y, xs[-1], y), fill=(96, 106, 130), width=8)
    for i in range(1, n): d.line((xs[i - 1], y, xs[i - 1] + (xs[i] - xs[i - 1]) * smooth(ks[i]), y), fill=GOLD, width=10)
    for i, p in enumerate(o["pts"]):
        r = 20 + 14 * ease(ks[i]); d.ellipse((xs[i] - r, y - r, xs[i] + r, y + r), fill=COL[p.get("c", "gold")] if ks[i] > 0 else (96, 106, 130))
        if ks[i] > 0:
            put(im, text_layer(p["d"], 66, GOLD), xs[i], y - 100, ease(ks[i]))
            for j, ln in enumerate(p["l"].split("\n")): put(im, text_layer(ln, 62), xs[i], y + 88 + j * 78, ease(ks[i]))


def ov_list(im, o, q):
    n = len(o["items"]); sz = o.get("size", 78); gap = sz * 1.72; t = q + o["t0"]; y0 = o.get("y", 480) - (n - 1) * gap / 2; x0 = o.get("x", 250); w = o.get("w", 1420)
    if o.get("title"): put(im, text_layer(o["title"], 76, GOLD), W / 2, y0 - gap * 1.05, ease(q / 0.3))
    for i, it in enumerate(o["items"]):
        k = t - it["at"]
        if k < 0: continue
        e = ease(k / 0.35); y = y0 + i * gap; c = COL[it.get("c", "green")]; put(im, box(w, int(gap * 0.86), (10, 16, 32), 205, c, 3, 22), x0 - 50 * (1 - e), y, e, 1, "l"); cx = x0 + 74 - 50 * (1 - e); d = ImageDraw.Draw(im)
        if e > 0.5:
            r = sz * 0.42; d.ellipse((cx - r, y - r, cx + r, y + r), fill=c)
            if it.get("m") == "x": d.line((cx - r / 2.4, y - r / 2.4, cx + r / 2.4, y + r / 2.4), fill=WHITE, width=9); d.line((cx - r / 2.4, y + r / 2.4, cx + r / 2.4, y - r / 2.4), fill=WHITE, width=9)
            elif it.get("m"): d.text((cx, y), it["m"], font=font(int(sz * 0.62)), fill=NAVY, anchor="mm")
            else: d.line((cx - r * .45, y, cx - r * .1, y + r * .38, cx + r * .5, y - r * .4), fill=WHITE, width=10, joint="curve")
        put(im, text_layer(it["s"], sz, stroke=3), x0 + 122 - 50 * (1 - e), y, e, 1, "l")


def ov_coins(im, o, q):
    """유류분 그림: 4억 막대가 2억씩 나뉘고, 한쪽이 0이 된 뒤 절반(1억)이 돌아온다. st = 단계가 바뀌는 때(장면 안 초)"""
    t = q + o["t0"]; st = o["st"]; bw, h, y = 1240, 150, 455; x0 = (W - bw) / 2; d = ImageDraw.Draw(im); put(im, box(1560, 520, (8, 12, 24), 190, None, 0, 30), W / 2, 445, ease(q / 0.3))
    s1, s2, s3 = [smooth((t - a) / 0.7) for a in st]; u = bw / 4
    put(im, text_layer(o["title"], 66), W / 2, 250, ease(q / 0.3))
    a = 2 * u + 2 * u * s2 - u * s3 if s1 or s2 else 2 * u; gap = 14 * s1 * (1 if s2 < 1 or s3 > 0 else 0)  # 왼쪽(큰아이) 몫
    left = max(a - gap / 2, 1); d.rounded_rectangle((x0, y, x0 + left, y + h), 18, fill=(214, 160, 20))
    if x0 + a + gap / 2 < x0 + bw - 2: d.rounded_rectangle((x0 + a + gap / 2, y, x0 + bw, y + h), 18, fill=(38, 150, 92) if s3 > 0 else (214, 160, 20) if s1 < 1 else (70, 110, 190))
    def lab(s, x, yy, al, sz=70): put(im, text_layer(s, sz), x, yy, al)
    if s1 < 0.5: lab("4억 원", W / 2, y + h / 2, 1 - s1 * 2)
    elif s2 == 0: lab("2억", x0 + u, y + h / 2, 1); lab("2억", x0 + 3 * u, y + h / 2, 1)
    elif s3 == 0: lab("4억", x0 + 2 * u, y + h / 2, s2)
    else: lab("3억", x0 + 1.5 * u, y + h / 2, s3); lab("1억", x0 + 3.5 * u, y + h / 2, s3)
    if s1 > 0: lab("큰아이", x0 + u, y - 62, s1, 58); lab("작은아이" if s2 == 0 or s3 > 0 else "작은아이 [0원]", x0 + 3 * u + (u / 2) * s3, y - 62, s1, 58)
    cap = o["caps"][0 if s1 == 0 else 1 if s2 == 0 else 2 if s3 == 0 else 3]; lab(cap, W / 2, y + h + 72, 1, 60)


def ov_cal(im, o, q):
    """한 주 달력: days=[날짜…], head=위 글, marks=[{i: 몇째 칸, l: 글, c, at}], band={i: 시작 칸, l, c, at}(그날부터 끝까지 칠한다)"""
    t = q + o["t0"]; n = len(o["days"]); w, h = 206, 250; x0 = W / 2 - n * w / 2; y0 = o.get("y", 290); e = ease(q / 0.35)
    put(im, box(n * w + 60, 520, (246, 243, 234), 246, None, 0, 26), W / 2, y0 + 178, e)
    if e < 0.95: return
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0 - 30, y0 - 82, x0 + n * w + 30, y0 - 6), 24, fill=SEAL); d.rectangle((x0 - 30, y0 - 40, x0 + n * w + 30, y0 - 6), fill=SEAL); d.text((W / 2, y0 - 44), o["head"], font=font(46, 800), fill=WHITE, anchor="mm")
    b = o.get("band")
    if b and t > b["at"]:
        k = smooth((t - b["at"]) / 0.8); c = COL[b.get("c", "gold")]; xa = x0 + b["i"] * w + 8; xb = xa + (n - b["i"]) * w * k - 16
        if xb > xa + 30: d.rounded_rectangle((xa, y0 + 12, xb, y0 + h - 8), 18, fill=tuple(int(v * 0.35 + 250 * 0.65) for v in c), outline=c, width=6)
    for i, (day, wk) in enumerate(o["days"]):
        x = x0 + (i + 0.5) * w
        if i: d.line((x0 + i * w, y0 + 6, x0 + i * w, y0 + h), fill=(206, 198, 180), width=3)
        d.text((x, y0 + 42), wk, font=font(34, 700), fill=(200, 60, 50) if wk == "일" else (110, 104, 96), anchor="mm"); d.text((x, y0 + 138), day, font=font(92 if len(day) < 3 else 72), fill=INK, anchor="mm")
    for m in o.get("marks", []):
        k = t - m["at"]
        if k < 0: continue
        x = x0 + (m["i"] + 0.5) * w; c = COL[m.get("c", "gold")]; z = 1 + 0.5 * (1 - clamp(k / 0.18)) ** 2; d.ellipse((x - 74, y0 + 66, x + 74, y0 + 210), outline=c if c != GOLD else (214, 150, 0), width=9); put(im, pill(m["l"], 46, NAVY, WHITE if c == GOLD else c, 14, 20, 10, 255), x, y0 + h + 52, clamp(k / 0.15), z)
    if b and t > b["at"] + 0.5: put(im, pill(b["l"], 46, COL[b.get("c", "gold")] if b.get("c") != "gold" else (214, 150, 0), WHITE, 14, 24, 8, 255), min(x0 + (b["i"] + n) * w / 2, x0 + n * w - 120), y0 + h + 134, ease((t - b["at"] - 0.5) / 0.3))


def ov_homes(im, o, q):
    """집 세기: items=[{l: 이름, d: 날짜, at, out: 사라지는 때, ghost: 분양권처럼 아직 집이 아님}]. 집이 하나씩 생기고, 판 집은 꺼진다"""
    t = q + o["t0"]; its = o["items"]; n = len(its); z = o.get("z", 1.0 if n <= 4 else 0.62); w = 400 * z; y = o.get("y", 430); x0 = W / 2 - (n - 1) * w / 2
    put(im, box(int(min(n * w + 120, 1800)), int(470 * z), (8, 12, 24), 185, None, 0, 30), W / 2, y + 20 * z, ease(q / 0.3)); d = ImageDraw.Draw(im)
    if o.get("title"): put(im, text_layer(o["title"], 76), W / 2, y - 235 * z - 66, ease(q / 0.3))
    for i, h in enumerate(its):
        k = ease((t - h["at"]) / 0.35)
        if k <= 0: continue
        off = smooth((t - h["out"]) / 0.4) if h.get("out") is not None and t > h["out"] else 0; c = tuple(int(a + (b - a) * off) for a, b in zip(COL[h.get("c", "gold")], (78, 84, 100))); x = x0 + i * w; r = 92 * z * (0.7 + 0.3 * k); cy = y - 20 * z
        roof = [(x - r * 1.3, cy - r * 0.15), (x, cy - r * 1.25), (x + r * 1.3, cy - r * 0.15)]; body_ = (x - r, cy - r * 0.15, x + r, cy + r)
        if h.get("ghost"): d.line(roof + [roof[0]], fill=c, width=int(9 * z), joint="curve"); d.rectangle(body_, outline=c, width=int(9 * z))
        else: d.polygon(roof, fill=c); d.rectangle(body_, fill=tuple(int(v * 0.82) for v in c)); d.rectangle((x - r * 0.24, cy + r * 0.3, x + r * 0.24, cy + r), fill=NAVY)
        if off > 0.5: put(im, text_layer("X", int(190 * z), RED), x, cy, (off - 0.5) * 2)
        if h.get("l"): put(im, text_layer(h["l"], int(58 * z), WHITE if off < 0.5 else (150, 156, 170)), x, cy + r + 52 * z, k)
        if h.get("d"): put(im, text_layer(h["d"], int(48 * z), GOLD if off < 0.5 else (150, 156, 170)), x, cy + r + 118 * z, k)


def ov_chap(im, o, q):
    a = ease(q / 0.5) * (1 - ease((q - o.get("hold", 2.6)) / 0.4))
    if a <= 0: return
    put(im, box(20, 150, GOLD, 255, None, 0, 6), 110, 690, a, 1, "l"); put(im, text_layer(o["no"], 50, GOLD), 150 - 40 * (1 - ease(q / 0.5)), 642, a, 1, "l"); put(im, text_layer(o["name"], 100), 150 - 60 * (1 - ease(q / 0.5)), 728, a, 1, "l")


def ov_case(im, o, q):
    put(im, pill(o["text"], 40, (10, 14, 26), GOLD, 12, 24, 10, 215), W - 60, 150, ease(q / 0.4), 1, "r")


OV = dict(big=ov_big, stamp=ov_stamp, opt=ov_opt, vs=ov_vs, line=ov_line, list=ov_list, coins=ov_coins, cal=ov_cal, homes=ov_homes, chap=ov_chap, case=ov_case)
TAG = {"재연": ("재연 그림", (70, 78, 98), WHITE), "판결": ("판결문 내용", (18, 104, 66), WHITE), "원문": ("판결문 원문", (18, 104, 66), WHITE), "법": ("법 조문", (28, 74, 140), WHITE), "예시": ("계산 예시(가정)", (150, 92, 10), WHITE), "설명": ("이해를 돕는 그림", (70, 78, 98), WHITE), "의견": ("제작진 의견", (112, 54, 130), WHITE)}


def hud(im, T, H_):
    """오른쪽 위: 칸이 얼마나 찼는지(HUD["names"]가 없으면 유언장 다섯 칸). 이야기 속에서 칸이 채워질 때 같이 켜진다"""
    on = [i for i, a in enumerate(H_["at"]) if T >= a]
    if not any(a <= T <= b for a, b in H_["show"]): return
    ns = H_.get("names") or ("도장", "주소", "날짜", "이름", "내용"); w, g = H_.get("w", 92), 8; x0 = W - 60 - len(ns) * w - (len(ns) - 1) * g
    for i, nm in enumerate(ns):
        x = x0 + i * (w + g); k = i in on; z = 1 + 0.25 * math.exp(-(T - H_["at"][i]) * 4) if k and T - H_["at"][i] < 2 else 1
        put(im, pill(nm, 32, (24, 150, 88) if k else (34, 42, 62), WHITE if k else (150, 160, 182), 10, int((w - font(32, 800).getlength(nm)) / 2), 5, 240 if k else 190), x + w / 2, 66, 1, z)


# ── 자막 ───────────────────────────────────────────────
def captions(words, keys):
    """한 번에 한 줄(최대 20자 안팎). 낱말이 들리는 때에 맞춰 바뀐다"""
    out = []
    for g in L.sentence_groups(words, max_chars=CAP_MAX, max_dur=3.2): out.append([g[0][0], g[-1][1] + 0.12, " ".join(w for *_, w in g)])
    for i in range(len(out) - 1):
        if out[i + 1][0] - out[i][1] < 0.35: out[i][1] = out[i + 1][0]
    pat = re.compile(r"(?<!\d)(" + "|".join(sorted(map(re.escape, keys), key=len, reverse=True)) + ")"); return [(a, b, s, pat.sub(r"{\1}", s)) for a, b, s in out]


@lru_cache(60)
def cap_layer(s):
    sz = CAP_SIZE
    while font(sz, 800).getlength(plain(s)) > 1660: sz -= 2
    t = text_layer(s, sz, WHITE, 800, 4); w = t.width + 28; b = box(w, 126, (4, 6, 14), 190, None, 0, 20).copy(); b.alpha_composite(t, (14, 63 - t.height // 2)) if t.height <= 126 else b.alpha_composite(t.crop((0, (t.height - 126) // 2, t.width, (t.height - 126) // 2 + 126)), (14, 0)); return b


# ── 한 장면 그리기 ─────────────────────────────────────
def scene_frame(s, t):
    im = draw_base(s, t)
    if s["kind"] != "doc": im.paste((0, 0, 0), (0, 0), shade())
    if s.get("dim"): im = Image.blend(im, Image.new("RGB", (W, H), (6, 9, 20)), s["dim"] * ease(t / 0.4))
    for o in s.get("ov", []):
        q = t - o["t0"]
        if q >= 0 and t <= o.get("end", 1e9): OV[o["k"]](im, o, q)
    hit = [t - o["t0"] for o in s.get("ov", []) if o["k"] == "stamp" and 0.12 <= t - o["t0"] < 0.5]
    if hit: dx = int(14 * math.exp(-(hit[0] - 0.12) * 12) * math.sin(hit[0] * 75)); im = im.transform((W, H), Image.AFFINE, (1 / 1.02, 0, 19 + dx, 0, 1 / 1.02, 10 + dx // 2), Image.BILINEAR)
    return im


def frame_at(S, CAPS, H_, T):
    i = max(j for j in range(len(S)) if S[j]["t"] <= T + 1e-6); s = S[i]; t = T - s["t"]; im = scene_frame(s, t); tr = s.get("tr", "fade")
    if i and t < TR and tr != "cut":
        p = S[i - 1]; old = scene_frame(p, T - p["t"]); k = smooth(t / TR)
        if tr == "fade": im = Image.blend(old, im, k)
        elif tr == "push": n = Image.new("RGB", (W, H)); x = int(W * (1 - k)); n.paste(old, (x - W, 0)); n.paste(im, (x, 0)); im = n
        elif tr == "zoom": z = 1 + 0.5 * k; old = old.resize((W, H), Image.BILINEAR, box=(W / 2 - W / 2 / z, H / 2 - H / 2 / z, W / 2 + W / 2 / z, H / 2 + H / 2 / z)); im = Image.blend(old, im, k)
    brand = pill("도장찍기전에", 34, NAVY, GOLD, 14, 20, 8); put(im, brand, 60, 66, 1, 1, "l")
    if s.get("tag"): n, bg, fg = TAG[s["tag"]]; put(im, pill(n, 32, bg, fg, 12, 18, 8, 235), 60 + brand.width + 14, 66, 1, 1, "l")
    hud(im, T, H_)
    for a, b, _, s_ in CAPS:
        if a - 0.02 <= T < b: put(im, cap_layer(s_), W / 2, 962); break
    return im


def part(job):
    n, f0, f1, S, CAPS, H_, out = job; p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame_at(S, CAPS, H_, f / FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(out)
    return n


def still(job):
    T, S, CAPS, H_, out = job; frame_at(S, CAPS, H_, T).save(out, quality=90); return out


# ── 장면 목록 준비 ─────────────────────────────────────
def load_words(meta, src):
    """원본 롱폼과 똑같은 시간 계산: 장 사이 쉼 + 퀴즈를 읽은 뒤의 쉼(pause)까지 더한다"""
    t0, per, allw = 0.0, [], []
    for ci, c in enumerate(meta["chapters"]):
        v = os.path.join(src, "_work", f"voice_ch{ci:02d}"); w = json.load(open(os.path.join(v, "words.json"), encoding="utf-8")); f = wave.open(os.path.join(v, "voice.wav")); n = 0; add = 0.0
        if sum(len(s["voice"].split()) for s in c["scenes"]) != len(w): raise SystemExit(f"{ci}장: 대본 낱말 수와 녹음 낱말 수가 다릅니다")
        for s in c["scenes"]: k = len(s["voice"].split()); per.append([(t0 + add + a, t0 + add + b, x) for a, b, x in w[n:n + k]]); allw += per[-1]; n += k; add += float(s.get("pause", 0))
        t0 += f.getnframes() / f.getframerate() + add + L.CHAPTER_GAP
    return per, allw, t0


def snap(per, mixed):
    """문장 첫 낱말의 시작을 실제로 소리가 나는 순간으로 맞춘다(받아쓰기 시간은 앞의 쉼까지 낱말에 넣는 일이 있어 자막이 0.3~0.8초 먼저 떴다)"""
    f = wave.open(mixed); sr = f.getframerate(); y = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float); h = int(0.02 * sr); q = np.array([np.abs(y[i:i + h]).mean() for i in range(0, len(y) - h, h)]) < 90
    on = [i * 0.02 for i in range(8, len(q)) if not q[i] and q[i - 8:i].all()]; prev, n, out = ".", 0, []
    for ws in per:
        ws = list(ws)
        for i, (a, b, x) in enumerate(ws):
            if prev[-1] in ".?!,":
                c = [o for o in on if a + 0.12 < o < b - 0.04]
                if c: ws[i] = (c[-1], b, x); n += 1
            prev = x
        out.append(ws)
    return out, [w for ws in out for w in ws], n


def build(M, per, total):
    def when(sc, key, lo=None):
        if isinstance(key, (int, float)): return per[sc][0][0] + key
        sc2, key = (int(key.split(":")[0]), key.split(":", 1)[1]) if re.match(r"\d+:", key) else (sc, key)
        for a, _, x in per[sc2]:
            if key in x and (lo is None or a >= lo - 0.05): return a
        raise SystemExit(f"{sc}번 장면에 '{key}' 낱말이 없습니다: {' '.join(x for *_, x in per[sc])}")
    S = []
    for sc, at, kind, o in M.SHOTS: S.append({**json.loads(json.dumps(o)), "kind": kind, "sc": sc, "t": 0.0 if not S else max(0, when(sc, at) if at is not None else per[sc][0][0] - 0.12)})
    ends = [x["t"] for x in S[1:]] + [total]; short = [f"{i}번({x['sc']} {x['kind']}) {e - x['t']:.2f}초" for i, (x, e) in enumerate(zip(S, ends)) if e - x["t"] < 0.7]
    if short: raise SystemExit("너무 짧은 장면: " + ", ".join(short))
    for i, s in enumerate(S):
        s["dur"] = round((S[i + 1]["t"] if i + 1 < len(S) else total) - s["t"], 3)
        rel = lambda key: max(0.0, when(s["sc"], key, s["t"]) - s["t"])
        for k in ("src", "src_l", "src_r", "bg"):
            if k in s: s[k] = M.IMG(s[k])
        if kind_of(s) == "doc": s["doc"] = os.path.join(M.DOC, s["doc"]); s["hl"] = rel(s.get("hl", 0.8)) if isinstance(s.get("hl"), str) else s.get("hl", 0.8); s.setdefault("cam", [.5, .5, 1.05, .55, .5, 1.2])
        s.setdefault("cam", [.5, .5, 1.04, .5, .5, 1.16])
        if "fill" in s: s["fill"] = {k: rel(v) if isinstance(v, str) else v for k, v in s["fill"].items()}
        for o in s.get("ov", []):
            o["t0"] = rel(o["at"]) if isinstance(o.get("at"), str) else o.get("at", 0.0)
            for k in ("l_at", "r_at", "end"):
                if isinstance(o.get(k), str): o[k] = rel(o[k])
            for it in o.get("items", []) + o.get("pts", []) + o.get("marks", []) + ([o["band"]] if o.get("band") else []):
                for k in ("at", "out"):
                    if isinstance(it.get(k), str): it[k] = rel(it[k])
            if "st" in o: o["st"] = [rel(v) if isinstance(v, str) else v for v in o["st"]]
            if o.get("wait"): e = max(b for _, b, _ in per[s["sc"]]) - s["t"] + 0.1; o["wait"] = [e, min(s["dur"], e + 3.1)] if s["dur"] - e > 1.8 else None
            if o["k"] == "opt" and isinstance(o.get("o_at"), str): o["o_at"] = rel(o["o_at"]) - o["t0"]
    return S, {"at": [when(*a) for a in M.HUD["at"]], "show": [[per[a][0][0], per[b][-1][1]] for a, b in M.HUD["show"]], **{k: M.HUD[k] for k in ("names", "w") if k in M.HUD}}


def kind_of(s):
    return s["kind"]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--shots", required=True); ap.add_argument("--src", required=True); ap.add_argument("--out-dir", required=True); ap.add_argument("--still", nargs="*", type=int); ap.add_argument("--redo", nargs="*", type=float, help="이 초가 들어 있는 조각만 다시 만든다(나머지 조각은 그대로 씀)"); ap.add_argument("--jobs", type=int, default=6); a = ap.parse_args(); T0 = time.time()
    if os.path.abspath(a.src) == os.path.abspath(a.out_dir): raise SystemExit("원본 폴더에는 쓰지 않습니다")
    sp = importlib.util.spec_from_file_location("shots", a.shots); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
    meta = json.load(open(os.path.join(os.path.dirname(a.shots), "meta.json"), encoding="utf-8")); mixed = os.path.join(a.src, "_work", "mixed.wav"); work = os.path.join(a.out_dir, "_work"); os.makedirs(work, exist_ok=True)
    per, words, want = load_words(meta, a.src); f = wave.open(mixed); total = f.getnframes() / f.getframerate()
    if abs(want - total) > 0.1: raise SystemExit(f"원본 소리 길이 {total:.2f}초와 계산한 길이 {want:.2f}초가 달라 자막이 밀립니다")
    per, words, n = snap(per, mixed); print(f"말 시작에 맞춘 문장 {n}개"); S, H_ = build(M, per, total); CAPS = captions(words, M.KEYS)
    json.dump([{k: s[k] for k in ("sc", "kind", "t", "dur", "src", "tag", "doc") if k in s} for s in S], open(os.path.join(a.out_dir, "shots.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    ts = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
    open(os.path.join(a.out_dir, "captions.srt"), "w", encoding="utf-8").write("".join(f"{i + 1}\n{ts(x)} --> {ts(y)}\n{s}\n\n" for i, (x, y, s, _) in enumerate(CAPS)))
    print(f"장면 {len(S)}개, 평균 {total / len(S):.1f}초, 가장 긴 장면 {max(s['dur'] for s in S[:-1]):.1f}초, 자막 {len(CAPS)}개", flush=True)
    if a.still is not None:
        ids = a.still or range(len(S)); jobs = [(S[i]["t"] + S[i]["dur"] * r, S, CAPS, H_, os.path.join(work, f"st_{i:03d}_{n}.jpg")) for i in ids for n, r in enumerate((0.35, 0.93))]
        with ProcessPoolExecutor(a.jobs) as ex: list(ex.map(still, jobs, chunksize=4))
        return print(f"정지 그림 {len(jobs)}장 {time.time() - T0:.0f}초", work)
    F = int(round(total * FPS)); n = 48; cut = [F * i // n for i in range(n + 1)]; clips = [os.path.join(work, f"p{i:02d}.mp4") for i in range(n)]
    todo = [i for i in range(n) if a.redo is None or any(cut[i] <= int(x * FPS) < cut[i + 1] for x in a.redo) or not os.path.exists(clips[i])]
    with ProcessPoolExecutor(a.jobs) as ex:
        for k, i in enumerate(ex.map(part, [(i, cut[i], cut[i + 1], S, CAPS, H_, clips[i]) for i in todo])): print(f"{k + 1}/{len(todo)} {time.time() - T0:.0f}초", flush=True) if k % 8 == 7 else None
    open(os.path.join(work, "l.txt"), "w", encoding="utf-8").write("".join(f"file '{os.path.basename(c)}'\n" for c in clips)); mp4 = os.path.join(a.out_dir, "docu.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "l.txt"), "-i", mixed, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", L.level_filter(mixed), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    print("완성(업로드 안 함)", mp4, f"{total:.1f}초, 소리 {L.loudness(mp4):.1f} LUFS, 걸린 시간 {time.time() - T0:.0f}초")


if __name__ == "__main__":
    main()
