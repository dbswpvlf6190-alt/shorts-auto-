"""이야기형 쇼츠 v2(2026-12-31, 기획서 "조회수 1만 회 목표 개선"): 카메라가 계속 움직이고, 장면이 '말하는 낱말'에 맞춰 바뀐다. 업로드는 하지 않는다.
  python scripts/make_story_v2.py --meta input/story/NN_*/meta.json --out-dir <폴더> [--still | --audio-only]
scenes[].voice = 말, shots[] = 그 말 동안 나올 장면들. shot["at"] = 이 낱말이 나올 때 바뀐다(없으면 말 시작).
shot kind: img(사진) · will(종이) · split(유족/대학 대립) · doc(판결문 실제 화면). in = 들어오는 방식(cut/punch/whip).
img 위에 겹쳐 그리기(2027-01-02): cal(한 주 달력) · homes(집 세기) · word(도장처럼 찍히는 낱말, word_c = green/red) · dim(배경 어둡게). 안쪽의 at은 초 또는 낱말.
cam = [시작 x, y, 확대, 끝 x, y, 확대] (x·y는 0~1). title 표시: {노랑} [빨강]. 자세한 규칙은 docs/growth/STORY_SHORT_TEMPLATE_V2.md.
효과음은 하나도 쓰지 않는다(띵·휙·틱·쿵, 2026-12-31 사장님 "넘어갈때 특수 음향 틱 이런거 빼자"). 목소리와 박자 없는 낮은 배경음만."""
import argparse, json, math, os, re, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_story_short as S
from make_story_short import FPS, GOLD, H, INK, PAPER, RED, W, WHITE, brush, dashed, ease, font, seal
SR_RED, GREEN = (255, 74, 62), (38, 150, 86)
CW, CH = 1620, 2880  # 종이 장면의 큰 바탕(확대해도 또렷하게)
RIGHT, CAP_Y = 1010, 1400


def smooth(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def crop(im, x, y, z):
    """im의 (x,y) 비율 지점을 중심으로 z배 확대해 1080x1920으로. 돌려주는 값: 그림, 좌표 변환"""
    iw, ih = im.size; z = max(z, 1.0); w = min(iw, ih * W / H) / z; h = w * H / W
    x0 = min(max(x * iw - w / 2, 0), iw - w); y0 = min(max(y * ih - h / 2, 0), ih - h)
    return im.resize((W, H), Image.BICUBIC if z * W / iw > 1.2 else Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)), lambda p: ((p[0] - x0) * W / w, (p[1] - y0) * W / w)


@lru_cache(None)
def photo(path, dark=1.0):
    im = Image.open(path).convert("RGB"); im = im.resize((1536, int(im.height * 1536 / im.width)), Image.LANCZOS)
    return ImageEnhance.Brightness(im).enhance(dark) if dark != 1 else im


@lru_cache(None)
def shade():
    """위아래를 어둡게 눌러 글자가 읽히게 한다"""
    y = np.arange(H); a = np.clip((620 - y) / 620, 0, 1) * 150 + np.clip((y - 1150) / 500, 0, 1) * 150
    return Image.fromarray(np.repeat(a.astype("uint8")[:, None], W, 1))


SEAL = (1120, 1745); PBOX = (240, 760, 1380, 1930)


@lru_cache(6)
def will(js, folder, written, nchk, stamp):
    """종이. lines = 큰 글씨, checks = 아랫줄, seal = 이미 찍힌 도장, hide = [x, 줄 번호] 자리에 빨간 빈칸 다섯 개, bg = 뒤 배경 그림"""
    m = json.loads(js); bg = photo(os.path.join(folder, m.get("bg", "seal_b.jpg")), 0.62).resize((CW, CH)).filter(ImageFilter.GaussianBlur(26))
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x0, y0, x1, y1 = PBOX; d.rectangle(PBOX, fill=PAPER + (255,))
    n = np.random.default_rng(4).normal(0, 1.0, (18, 18)); tex = Image.fromarray(np.clip(240 + n * 1.6, 0, 255).astype("uint8")).resize((x1 - x0, y1 - y0), Image.BICUBIC)
    lay.paste(Image.merge("RGB", [tex, tex.point(lambda v: v - 4), tex.point(lambda v: v - 16)]), (x0, y0))
    for y in range(y0 + 190, y1 - 40, 150): d.line((x0 + 60, y, x1 - 60, y), fill=(206, 196, 176, 255), width=3)
    for i, ln in enumerate(m["lines"]):
        k = min(max(written * len(m["lines"]) - i, 0), 1)
        if k > 0:
            sz = 118
            while brush(sz).getlength(ln) > 1010: sz -= 2
            t = Image.new("RGBA", (1100, 190), (0, 0, 0, 0)); ImageDraw.Draw(t).text((10, 130), ln, font=brush(sz), fill=INK + (255,), anchor="ls"); wd = ImageDraw.Draw(t).textlength(ln, font=brush(sz))
            t = t.crop((0, 0, int(10 + wd * k) + 1, 190)); lay.alpha_composite(t, (x0 + 60, y0 + 172 - 120 + i * 150))
    if written >= 1:
        for i, ln in enumerate(m["checks"]): d.text((x0 + m.get("check_x", 90), y0 + 520 + i * 188), ln, font=brush(m.get("check_size", 76)), fill=INK + (255,), anchor="lm")
        if m.get("hide"):
            hx, row = m["hide"]; hy = y0 + 520 + row * 188
            for k in range(5): d.rounded_rectangle((hx + k * 78, hy - 36, hx + k * 78 + 66, hy + 36), 10, outline=SR_RED + (255,), width=7)
        if m.get("seal"):
            c = seal("인", 170, True).rotate(-8, expand=True, resample=Image.BICUBIC); lay.alpha_composite(c, (int(SEAL[0] - c.width / 2), int(SEAL[1] - c.height / 2)))
    for i in range(nchk):
        cx, cy = m["check_at"][i] if m.get("check_at") else (x0 + 900, y0 + 520 + i * 188) if i < 2 else (x0 + 690, y0 + 520 + i * 188)
        d.ellipse((cx - 52, cy - 52, cx + 52, cy + 52), fill=GREEN + (255,)); d.line((cx - 26, cy, cx - 6, cy + 22, cx + 28, cy - 24), fill=WHITE + (255,), width=13, joint="curve")
    d.text((x1 - 24, y1 - 26), "재현 그림", font=font(26, 500), fill=(140, 130, 112, 255), anchor="rm")
    sh = Image.new("L", (CW, CH), 0); ImageDraw.Draw(sh).rectangle((x0 + 14, y0 + 26, x1 + 18, y1 + 34), fill=200); out = bg.copy(); out.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(28)))
    out.paste(lay, (0, 0), lay); return out


@lru_cache(None)
def title_layer(lines, size=118):
    im = Image.new("RGBA", (W, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 0
    for ln in lines:
        parts = [(p.strip("{}[]"), GOLD if p[0] == "{" else SR_RED if p[0] == "[" else WHITE) for p in re.findall(r"\{[^}]*\}|\[[^\]]*\]|[^{}\[\]]+", ln)]; sz = size
        while sum(d.textlength(p, font=font(sz)) for p, _ in parts) > 930: sz -= 2
        x = 66
        for p, c in parts: d.text((x, y + 76), p, font=font(sz), fill=c, anchor="lm", stroke_width=9, stroke_fill=(12, 11, 13)); x += d.textlength(p, font=font(sz))
        y += int(sz * 1.24)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.75))); sh.alpha_composite(im); return sh


def stamp_at(im, c, t, z=1.0):
    p = min(t / 0.16, 1)
    if p <= 0: return
    s = seal("무효", int(470 * z * (2.3 - 1.3 * ease(p))), True).rotate(-12, expand=True, resample=Image.BICUBIC)
    if p < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * p)))
    im.paste(s, (int(c[0] - s.width / 2), int(c[1] - s.height / 2)), s)


def over_cal(im, o, t):
    """한 주 달력. days=[[날짜, 요일]…], marks=[{i, l, c, at}], band={i, c, at, l}"""
    n = len(o["days"]); w = 940 / n; x0, y0 = 65, o.get("y", 690); d = ImageDraw.Draw(im); C = {"gold": (214, 150, 0), "red": SR_RED, "green": GREEN}
    d.rounded_rectangle((x0 - 14, y0 - 96, x0 + 954, y0 + 370), 26, fill=(246, 243, 234)); d.rounded_rectangle((x0 - 14, y0 - 96, x0 + 954, y0 - 10), 26, fill=RED); d.rectangle((x0 - 14, y0 - 44, x0 + 954, y0 - 10), fill=RED); d.text((535, y0 - 54), o["head"], font=font(50, 800), fill=WHITE, anchor="mm")
    b = o.get("band")
    if b and t > b["at"]:
        c = C[b.get("c", "gold")]; xa = x0 + b["i"] * w + 3; xb = xa + (n - b["i"]) * w * smooth((t - b["at"]) / 0.7) - 6
        if xb > xa + 24: d.rounded_rectangle((xa, y0 + 4, xb, y0 + 176), 14, fill=tuple(int(v * 0.3 + 176) for v in c), outline=c, width=5)
    for i, (day, wk) in enumerate(o["days"]):
        x = x0 + (i + 0.5) * w; d.text((x, y0 + 34), wk, font=font(34, 700), fill=(200, 60, 50) if wk == "일" else (110, 104, 96), anchor="mm"); d.text((x, y0 + 110), day, font=font(66), fill=INK, anchor="mm")
    for k in o.get("marks", []):
        q = t - k["at"]
        if q < 0: continue
        x = x0 + (k["i"] + 0.5) * w; c = C[k.get("c", "gold")]; d.ellipse((x - 54, y0 + 58, x + 54, y0 + 166), outline=c, width=8); f = font(44, 800); tw = d.textlength(k["l"], font=f); y = y0 + 222 + 74 * k.get("row", 0); bx = min(max(x - tw / 2 - 16, x0), x0 + 940 - tw - 32); z = 10 * (1 - min(q / 0.15, 1)); d.rounded_rectangle((bx - z, y - 34 - z, bx + tw + 32 + z, y + 34 + z), 12, fill=c); d.text((bx + tw / 2 + 16, y - 2), k["l"], font=f, fill=WHITE, anchor="mm")


def over_homes(im, o, t):
    """집 세기. items=[{l, d, at, out, ghost, c}]"""
    its = o["items"]; n = len(its); per = min(n, 4); rows = (n + per - 1) // per; w = 940 / per; y0 = o.get("y", 760); d = ImageDraw.Draw(im); C = {"gold": GOLD, "red": SR_RED, "green": (60, 214, 130), "white": WHITE}; step = 210 if not its[0].get("l") else 400
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((51, y0 - 190, 1019, y0 - 190 + step * rows + 30), 30, fill=(8, 12, 24, 190)); im.paste(lay, (0, 0), lay)
    for i, h in enumerate(its):
        q = ease((t - h["at"]) / 0.3) if t > h["at"] else 0
        if q <= 0: continue
        off = smooth((t - h["out"]) / 0.35) if h.get("out") is not None and t > h["out"] else 0; c = tuple(int(a + (b - a) * off) for a, b in zip(C[h.get("c", "gold")], (78, 84, 100))); x = 65 + (i % per + 0.5) * w; y = y0 + step * (i // per); r = (80 if step == 400 else 62) * (0.7 + 0.3 * q)
        roof = [(x - r * 1.3, y - r * 0.15), (x, y - r * 1.25), (x + r * 1.3, y - r * 0.15)]; b = (x - r, y - r * 0.15, x + r, y + r)
        if h.get("ghost"): d.line(roof + [roof[0]], fill=c, width=8, joint="curve"); d.rectangle(b, outline=c, width=8)
        else: d.polygon(roof, fill=c); d.rectangle(b, fill=tuple(int(v * 0.82) for v in c)); d.rectangle((x - r * 0.24, y + r * 0.3, x + r * 0.24, y + r), fill=(20, 24, 40))
        if off > 0.5: d.line((x - r, y - r, x + r, y + r), fill=SR_RED, width=20); d.line((x - r, y + r, x + r, y - r), fill=SR_RED, width=20)
        if h.get("l"): d.text((x, y + r + 42), h["l"], font=font(54), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=(12, 11, 13))
        if h.get("d"): d.text((x, y + r + 100), h["d"], font=font(48), fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(12, 11, 13))


def over_word(im, s, c, t, y):
    p = min(t / 0.16, 1)
    if p <= 0: return
    size = 190
    while font(size).getlength(s) > 760: size -= 4
    w, h = int(font(size).getlength(s)) + 110, int(size * 1.55); k = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(k); d.rounded_rectangle((8, 8, w - 9, h - 9), 30, fill=(10, 12, 20, 165), outline=c + (255,), width=16); d.text((w / 2, h / 2 - size * 0.04), s, font=font(size), fill=c + (255,), anchor="mm")
    z = 1 + 1.1 * (1 - p) ** 2; k = k.rotate(5, expand=True, resample=Image.BICUBIC); k = k.resize((int(k.width * z), int(k.height * z)), Image.BILINEAR); im.paste(k, (int(535 - k.width / 2), int(y - k.height / 2)), k)


def draw(sh, m, t, dur, folder):
    """장면 한 장(자막 빼고). 언제 불러도 같은 그림이 나온다"""
    k = sh["kind"]; q = min(max(t / max(dur, 0.1), 0), 1); im = None
    if k == "will": paper = m["will"] if not sh.get("paper") else {**m["will"], **m["papers"][sh["paper"]]}
    if k in ("img", "will"):
        a = sh["cam"]; e = 0.55 * ease(q * 1.5) + 0.45 * q; cam = [a[i] + (a[i + 3] - a[i]) * e for i in range(3)]
    if k == "img":
        im, _ = crop(photo(os.path.join(folder, sh["src"])), *cam); im.paste((8, 7, 9), (0, 0), shade())
        if sh.get("dim"): im = ImageEnhance.Brightness(im).enhance(1 - sh["dim"])
        if sh.get("cal"): over_cal(im, sh["cal"], t)
        if sh.get("homes"): over_homes(im, sh["homes"], t)
        if sh.get("word"): over_word(im, sh["word"], (60, 214, 130) if sh.get("word_c") == "green" else SR_RED, t - 0.05, sh.get("word_y", 820))
    elif k == "will":
        w = sh.get("write"); wr = 1.0 if not w else round((w[0] + (w[1] - w[0]) * min(q * 1.25, 1)) * 30) / 30
        n = 0 if not sh.get("checks") else 3 if sh.get("choice") else min(int(max(t - 0.05, 0) / 0.28), 3)
        im, to = crop(will(json.dumps(paper, ensure_ascii=False), folder, wr, n, False), *cam); im.paste((8, 7, 9), (0, 0), shade()); d = ImageDraw.Draw(im); c = to(SEAL); z = to((SEAL[0] + 100, 0))[0] - c[0]
        if sh.get("box"):  # 종이 위 한 곳을 빨간 네모로 두른다 [x0, y0, x1, y1]
            (bx0, by0), (bx1, by1) = to(sh["box"][:2]), to(sh["box"][2:]); g = 6 * math.sin(t * 7); d.rounded_rectangle((bx0 - g, by0 - g, bx1 + g, by1 + g), 26, outline=SR_RED, width=10)
        if sh.get("ring"): dashed(d, c, z * (0.88 + 0.07 * math.sin(t * 8)), SR_RED, max(int(z * 0.10), 8), t * 45)
        if sh.get("stamp"): stamp_at(im, (535, 850), t - 0.05)
    elif k == "split":
        sp = {"a": ["family_a.jpg", "유족", "도장 없으니 무효"], "b": ["campus_b.jpg", "대학", "직접 썼으니 유효"], "badge": "123억", "ask": "123억?", **m.get("split", {})}; S0 = {"up": 1230, "down": 560, "mid": 900, "ask": 900}; frm = {"up": 900, "down": 1230, "mid": 560, "ask": 900}[sh["side"]]
        b = frm + (S0[sh["side"]] - frm) * ease(t / 0.38); j = 14 * math.sin(t * 9) if sh["side"] in ("mid", "ask") else 0; b = int(b + j)
        up, dn = sh["side"] in ("up", "mid", "ask"), sh["side"] in ("down", "mid", "ask"); z = 1.06 + 0.10 * q
        A, _ = crop(photo(os.path.join(folder, sp["a"][0])), 0.5, 0.52, z * 1.02); B, _ = crop(photo(os.path.join(folder, sp["b"][0])), 0.5, 0.45, z)
        if not up: A = ImageEnhance.Brightness(A).enhance(0.35)
        if not dn: B = ImageEnhance.Brightness(B).enhance(0.35)
        im = Image.new("RGB", (W, H)); ay = min(0, b - 1500); im.paste(A, (0, int(ay))); mk = Image.new("L", (W, H), 0); ImageDraw.Draw(mk).polygon([(0, b + 46), (W, b - 46), (W, H), (0, H)], fill=255)
        L = Image.new("RGB", (W, H)); L.paste(B, (0, max(b - 330, 0))); im.paste(L, (0, 0), mk); im.paste((8, 7, 9), (0, 0), shade().point(lambda v: v // 2)); d = ImageDraw.Draw(im); d.line((0, b + 46, W, b - 46), fill=RED, width=16)

        def tag(y, name, say, on, right):
            f, g = font(104 if on else 70), font(76); w = d.textlength(name, font=f); x = RIGHT - w - 56 if right else 60
            d.rounded_rectangle((x, y - 74, x + w + 56, y + 74), 18, fill=RED if on else (60, 56, 58)); d.text((x + w / 2 + 28, y - 4), name, font=f, fill=WHITE, anchor="mm")
            if on and say and t > 0.28:
                w2 = d.textlength(say, font=g); x2 = RIGHT - w2 if right else 66; d.text((x2, y + 146), say, font=g, fill=GOLD, anchor="lm", stroke_width=8, stroke_fill=(12, 11, 13))
        ask = sh["side"] == "ask"
        if ask: tag(420, sp["a"][1], "", True, False); tag(1200, sp["b"][1], "", True, True)
        else: tag(330 if up else 300, sp["a"][1], sp["a"][2] if sh["side"] == "up" else "", up, False); dn and tag(b + 190 if sh["side"] == "down" else 1180, sp["b"][1], sp["b"][2] if sh["side"] == "down" else "", dn, True)
        r = 1.0 + (0.06 * math.sin(t * 10) if ask else 0); s = sp["ask"] if ask else sp["badge"]; big = 150 if ask else 104
        while d.textlength(s, font=font(big)) > 780: big -= 2
        f = font(int(big * r)); w = d.textlength(s, font=f); hh = int((112 if ask else 82) * r); cx = 535
        d.rounded_rectangle((cx - w / 2 - 44, b - hh, cx + w / 2 + 44, b + hh), 26, fill=GOLD, outline=INK, width=8); d.text((cx, b - 6), s, font=f, fill=INK, anchor="mm")
    elif k == "doc":
        im = photo(os.path.join(folder, m.get("doc_bg", "court_a.jpg")), 0.4).copy(); im, _ = crop(im, 0.5, 0.5, 1.1 + 0.05 * q); src = Image.open(os.path.join(folder, sh["src"])).convert("RGB"); z0 = 950 / src.width
        big = src.resize((950 * 2, int(src.height * z0 * 2)), Image.LANCZOS); z = z0 * 2; lay = Image.new("RGB", big.size, WHITE); ld = ImageDraw.Draw(lay); tot = sum(b[2] - b[0] for b in sh["marks"]); go = tot * min(max((t - 0.35) / max(dur * 0.55, 0.6), 0), 1)
        for b in sh["marks"]:
            w = min(max(go, 0), b[2] - b[0]); go -= b[2] - b[0]
            if w > 0: ld.rectangle((b[0] * z - 6, b[1] * z - 2, (b[0] + w) * z + 6, b[3] * z + 4), fill=(255, 222, 74))
        big = Image.fromarray(np.minimum(np.asarray(big), np.asarray(lay))); card = Image.new("RGB", (1900 + 40, big.height + 210), src.getpixel((4, 4))); cd = ImageDraw.Draw(card); cd.rectangle((0, 0, 1940, 150), fill=RED); cd.text((60, 72), sh["head"], font=font(88, 800), fill=WHITE, anchor="lm"); card.paste(big, (20, 175))
        s = 0.5 * (0.93 + 0.07 * ease(t / 0.5) + 0.015 * q); cw, ch = int(1940 * s), int(card.height * s); card = card.resize((cw, ch), Image.BICUBIC); x, y = (1070 - cw) // 2, int(620 + 60 * (1 - ease(t / 0.35)))
        g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).rectangle((x + 10, y + 24, x + cw + 10, y + ch + 24), fill=190); im.paste((0, 0, 0), (0, 0), g.filter(ImageFilter.GaussianBlur(24))); im.paste(card, (x, y)); d = ImageDraw.Draw(im)
        d.text((x + cw, y + ch + 40), "국가법령정보센터 실제 화면", font=font(30, 600), fill=(214, 206, 192), anchor="rm")
    d = ImageDraw.Draw(im)
    if sh.get("label"): f = font(40, 800); w = d.textlength(sh["label"], font=f); d.rounded_rectangle((60, 152, 60 + w + 48, 222), 12, fill=RED); d.text((84, 185), sh["label"], font=f, fill=WHITE, anchor="lm")
    tt = t - sh.get("title_at", 0)
    if sh.get("title") and tt > 0 or (sh.get("title") and sh.get("title_at", 0) == 0):
        T = title_layer(tuple(sh["title"]), sh.get("title_size", 118)); a = 1.0 if sh.get("label") else 0.82 + 0.18 * ease(tt / 0.16)
        if a < 1: T = T.resize((int(W * a), int(460 * a)), Image.BILINEAR)
        im.paste(T, (int(66 * (1 - a)), 238 + int(40 * (1 - a))), T)
    if sh.get("choice"):
        for i, (s, c) in enumerate(zip(sh["choice"], (GREEN, RED))):
            a = ease((t - 0.35 - i * 0.18) / 0.22); y = 330 + 0 * i; x0, x1 = (60, 500) if i == 0 else (530, 1010)
            if a > 0: cx = (x0 + x1) / 2; hw = (x1 - x0) / 2 * a; d.rounded_rectangle((cx - hw, y - 80 * a, cx + hw, y + 80 * a), 24, fill=c, outline=WHITE, width=6); (a > 0.85) and d.text((cx, y - 4), s, font=font(72), fill=WHITE, anchor="mm")
    if sh.get("stamp") and 0.18 < t < 0.6: q2 = 26 * math.exp(-(t - 0.18) * 11); im = im.transform((W, H), Image.AFFINE, (1, 0, q2 * math.sin(t * 95), 0, 1, q2 * math.cos(t * 80)), Image.NEAREST, fillcolor=(10, 9, 10))
    return im


def shot_frame(shots, i, t, m, folder):
    sh = shots[i]; im = draw(sh, m, t, sh["dur"], folder); how = sh.get("in", "cut"); T = 0.2
    if i and how == "whip" and t < T:  # 앞 장면을 밀어내며 들어온다
        p = ease((t + 1 / FPS) / T); prev = draw(shots[i - 1], m, shots[i - 1]["dur"], shots[i - 1]["dur"], folder); x = int(W * (1 - p)); out = Image.new("RGB", (W, H)); out.paste(prev, (x - W, 0)); out.paste(im, (x, 0))
        n = int(70 * (1 - p)); return out.resize((max(W // (1 + n // 6), 60), H), Image.BOX).resize((W, H), Image.BILINEAR) if n > 5 else out
    if i and how == "punch" and t < T: p = ease((t + 1 / FPS) / T); im, _ = crop(im, 0.5, 0.5, 1.22 - 0.22 * p)
    return im


def chunks(words, lim=15):
    """자막은 짧게: 문장·쉼표에서 끊고, 길면 비슷한 길이로 나눈다"""
    size = lambda g: sum(len(x[2]) + 1 for x in g); out, cur = [], []
    for w in words:
        cur.append(w)
        if w[2][-1] in ".?!,": out.append(cur); cur = []
    if cur: out.append(cur)

    def cut(g):
        if size(g) <= lim or len(g) < 3: return [g]
        i = min(range(1, len(g)), key=lambda i: abs(size(g[:i]) - size(g[i:])) + (4 if len(g[i - 1][2]) == 1 else 0) + (8 if re.match(r"(날|채|달|뒤|해|때|수|것|번째|지|등|된|하면)(부터|까지|도|라고|에서|에|를|을|가|이|은|는|보다|인지보다|였다|일까요)?[.,?!]?$", g[i][2]) else 0)); return cut(g[:i]) + cut(g[i:])
    return [c for g in out for c in cut(g)]


def caption(im, g, t, em):
    g = next((c for c in reversed(g) if c[0][0] <= t + 0.03), None)
    if not g: return
    d = ImageDraw.Draw(im); size = 84
    while sum(d.textlength(w[2] + " ", font=font(size)) for w in g) > 880 and size > 60: size -= 2
    f = font(size); tw = d.textlength(" ".join(w[2] for w in g), font=f)
    if tw > 900: raise ValueError("자막이 넘침: " + " ".join(w[2] for w in g))
    a = 0.9 + 0.1 * ease((t - g[0][0]) / 0.12); hh = 76 * a; hw = (tw / 2 + 36) * a; d.rounded_rectangle((535 - hw, CAP_Y - hh, 535 + hw, CAP_Y + hh), 20, fill=(14, 13, 15)); x = 535 - tw / 2
    for w in g: d.text((x, CAP_Y - 4), w[2], font=f, fill=GOLD if w[2] in em else WHITE, anchor="lm"); x += d.textlength(w[2] + " ", font=f)


def render(job):
    i, shots, m, folder, work, still = job; sh = shots[i]; n = round((sh["start"] + sh["dur"]) * FPS) - round(sh["start"] * FPS); out = os.path.join(work, f"v{i:02d}.mp4")
    p = None if still else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "2", out], stdin=subprocess.PIPE)
    marks = {min(3, n - 1): "a", int(n * 0.55): "b", n - 1: "c"}
    for k in (sorted(marks) if still else range(n)):
        t = k / FPS; g = sh["start"] + t; im = shot_frame(shots, i, t, m, folder); nx = sh.get("next") and g > sh["said"] + 0.12
        if nx: d = ImageDraw.Draw(im); a = ease((g - sh["said"] - 0.12) / 0.2); d.rectangle((0, int(1310 + 40 * (1 - a)), W, int(1530 + 40 * (1 - a))), fill=INK); T = title_layer((f"{sh['next'][1]}",), 104); d.text((66, 1352), sh["next"][0], font=font(44, 800), fill=GOLD, anchor="lm"); im.paste(T, (0, 1372), T)
        else: caption(im, sh["caps"], g, sh["em"])
        if k in marks: im.save(os.path.join(work, f"chk_{i:02d}_{marks[k]}.jpg"), quality=88)
        if p: p.stdin.write(im.tobytes())
    if p:
        p.stdin.close()
        if p.wait(): raise RuntimeError(out)
    return out


def bed(n, sr, quiet, warm):
    """낮은 배경음(직접 만든 소리라 저작권 문제 없음). quiet = 숨 멎는 구간(초, 초), warm = 이때부터 조금 밝은 화음"""
    t = np.arange(n) / sr; y = np.zeros(n)
    for notes, on in (((55, 82.4, 110, 130.8), t < warm), ((58.3, 87.3, 116.5, 146.8), t >= warm)):
        e = np.convolve(on.astype(float), np.ones(sr // 4) / (sr // 4), "same"); y += e * sum(np.sin(2 * np.pi * f * t + i) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.11 + 0.03 * i) * t + i)) / (1 + 0.5 * i) for i, f in enumerate(notes))
    y = y * 0.020  # 심장 박동 같은 박자는 폰에서 "틱"으로 들려 뺐다
    g = np.ones(n); g[int(quiet[0] * sr):int(quiet[1] * sr)] = 0; g = np.convolve(g, np.ones(sr // 12) / (sr // 12), "same"); return (0.5 * y * g * np.clip(t / 0.3, 0, 1) * np.clip((t[-1] - t) / 0.5, 0, 1)).astype("float32")


def main():
    import make_longform as L
    ap = argparse.ArgumentParser(); ap.add_argument("--meta", required=True); ap.add_argument("--out-dir", required=True); ap.add_argument("--still", action="store_true"); ap.add_argument("--audio-only", action="store_true"); ap.add_argument("--voice", help="목소리만 바꿔 보기(예: M2)"); ap.add_argument("--rate", help="예: +5%%"); a = ap.parse_args()
    T0 = time.time(); m = json.load(open(a.meta, encoding="utf-8")); m["voice_style"] = a.voice or m["voice_style"]; m["rate"] = a.rate or m["rate"]; L.base.VOICE_STEPS = m.get("voice_steps", 16); folder = os.path.dirname(os.path.abspath(a.meta)); out = os.path.abspath(a.out_dir); work = os.path.join(out, "_work"); os.makedirs(work, exist_ok=True); sc = m["scenes"]
    say = lambda s: " ".join(m["say"].get(w, w) for w in s.split(" ")); cut = [0] + [i + 1 for i, x in enumerate(sc) if x.get("pause")] + [len(sc)]; track, words, t0, quiet = [], [], 0.0, (0, 0)
    for ci in range(len(cut) - 1):
        part = sc[cut[ci]:cut[ci + 1]]; wav, ws = L.chapter_voice(ci, {"scenes": [{"voice": say(x["voice"])} for x in part]}, work, m["rate"], False, m["voice_style"]); v, sr = sf.read(wav, dtype="float32"); v = v.mean(axis=1) if v.ndim > 1 else v; j = 0; loud = np.where(np.abs(v) > 0.012)[0]; v = v[:min(int(loud[-1] + 0.10 * sr), len(v))]  # 끝의 빈 소리 자르기
        for x in part:
            shown = x["voice"].split(" "); seg = ws[j:j + len(shown)]; j += len(shown)
            if [w[2] for w in seg] != say(x["voice"]).split(" "): raise RuntimeError(f"단어가 안 맞음: {seg}")
            words.append([(t0 + w[0], t0 + w[1], s) for w, s in zip(seg, shown)])
        gap = part[-1].get("pause", 0) + part[-1].get("tail", 0); track += [v, np.zeros(int(gap * sr), "float32")]; t0 += len(v) / sr + gap
        if part[-1].get("hush"): quiet = (t0 - gap - 0.15, t0 + 0.9)
    voice = np.concatenate(track); voice = voice * float(10 ** (-21.5 / 20) / np.sqrt((voice[np.abs(voice) > 0.01] ** 2).mean()))  # 목소리마다 녹음 크기가 달라 같은 크기로 맞춘다
    total = len(voice) / sr; shots = []
    for x, ws in zip(sc, words):
        for s in x["shots"]:
            st = ws[0][0] if not s.get("at") else next(w[0] for w in ws if w[2] == s["at"]); s = json.loads(json.dumps(s))
            for it in s.get("cal", {}).get("marks", []) + s.get("homes", {}).get("items", []) + [b for b in [s.get("cal", {}).get("band")] if b]:
                for kk in ("at", "out"):
                    if isinstance(it.get(kk), str): it[kk] = max(next(w[0] for w in ws if w[2] == it[kk]) - st, 0)
            shots.append({**s, "start": max(st - 0.05, 0), "em": x["em"], "caps": chunks(ws), "said": ws[-1][1]})
    shots[0]["start"] = 0.0
    for s, e in zip(shots, [s["start"] for s in shots[1:]] + [total]): s["dur"] = e - s["start"]
    fx = voice.copy(); stamp = next(s["start"] for s in shots if s.get("stamp"))

    fx += bed(len(fx), sr, (quiet[0], stamp), stamp + 0.4)
    mixed = os.path.join(work, "mixed.wav"); sf.write(mixed, np.clip(fx, -0.98, 0.98), sr); sf.write(os.path.join(work, "voice_only.wav"), voice, sr); jobs = [(i, shots, m, folder, work, a.still) for i in range(len(shots))]; clips = [os.path.join(work, f"v{i:02d}.mp4") for i in range(len(shots))]
    print(f'소리 준비 {time.time() - T0:.0f}초', flush=True)
    if not a.audio_only:
        with ProcessPoolExecutor(4) as ex: list(ex.map(render, sorted(jobs, key=lambda j: -shots[j[0]]["dur"])))
    for i, s in enumerate(shots): print(f"{i:>2} {s['kind']:<6} {s['start']:5.1f}~{s['start'] + s['dur']:5.1f} ({s['dur']:.1f}초) {s.get('src', s.get('side', ''))}")
    print(f"화면까지 {time.time() - T0:.0f}초")
    if a.still: return print("장면 그림만 저장", work)
    if a.audio_only and not all(map(os.path.exists, clips)): return print(f"소리만 저장(길이 {total:.1f}초)", mixed)
    open(os.path.join(work, "l.txt"), "w", encoding="utf-8").write("".join(f"file '{os.path.basename(c)}'\n" for c in clips)); mp4 = os.path.join(out, "sample_v2.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "l.txt"), "-i", mixed, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", L.level_filter(mixed), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    print("완성(업로드 안 함)", mp4, f"{total:.1f}초, 소리 {L.loudness(mp4):.1f} LUFS")


if __name__ == "__main__":
    main()
