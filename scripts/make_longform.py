"""롱폼(가로 1920x1080) 정보 해설 영상 빌더 (2026-10-29 시제품).
v1(글자 카드 위주)은 "보는 재미가 없다"는 피드백을 받았다. 그래서 v2는 성적이 가장 좋은 경제해적단형으로 바꿨다:
영화풍 AI 그림(`art`, FLUX.2 klein 16:9)이 7~10초마다 바뀌고, 그 위에 큰 한글 제목·영어 부제·숫자를 우리가 얹는다(그림 속 글자는 깨지므로).
그림은 천천히 확대·축소된다. 밝은 정보 카드(cards·checklist 등)는 금액·날짜 정리용으로 일부만 쓴다.
입력: meta.json의 "chapters"(장마다 scenes). 스키마는 docs/script_template_longform.md.
출력: out-dir/long.mp4, thumb.png(1280x720), chapters.txt(유튜브 설명용), long_report.json, frames/(장면별 대표 프레임).
음성은 장(chapter)마다 따로 합성해 캐시한다 — 화면만 고쳐 다시 렌더할 때 음성은 다시 만들지 않는다(--fresh-voice로 강제).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

import numpy as np
import soundfile as sf

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont  # noqa: E402
import base64  # noqa: E402
import urllib.request  # noqa: E402
import uuid  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
import imagegen_cloudflare as cf  # noqa: E402
import make_graphic as gfx  # noqa: E402
import make_short as base  # noqa: E402
import make_video_v2 as v2  # noqa: E402

BRAND = "도장찍기전에"  # 10/29 채널 이름 변경(데일리.팩트랩 → 도장찍기전에). 롱폼은 유튜브 전용이라 새 이름을 쓴다
W, H, FPS = 1920, 1080, 30
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]  # 10/29: 어두운 그림이 많아 유튜브 변환 후 화질 확보용으로 20→17
CHAPTER_GAP = 0.6  # 장 사이 쉼(초)

BG = (244, 246, 250)
NAVY = (20, 32, 56)
INK = (28, 34, 48)
MUTED = (110, 118, 134)
CARD = (255, 255, 255)
LINE = (222, 226, 234)
ORANGE = (226, 120, 0)   # 밝은 배경용 강조 {…}
RED = (214, 48, 49)      # 밝은 배경용 경고 […]
GOLD = gfx.ACCENT
GREEN = (34, 150, 90)
COLORS = {"orange": ORANGE, "red": RED, "green": GREEN, "navy": NAVY, "gold": GOLD}
KINDS = ("art", "title", "cards", "number", "checklist", "compare", "timeline", "photo", "quote", "signal", "quiz", "blocks", "form")
ART_W, ART_H = 1280, 720
KLEIN = "@cf/black-forest-labs/flux-2-klein-4b"
ART_STYLE = ("dark cinematic digital illustration, dramatic moody lighting, rich detail, epic composition, "
             "{p}, no text, no letters, no numbers, no signs")
# 썸네일 v6 그림(11/8): FLUX.2 dev는 숫자 전광판·화살표를 그림 안에 자연스럽게 그린다(klein은 화살표 방향이 틀림).
# 한글은 못 그리니 그림 속 글자는 숫자·영어만, 한글은 아래 2줄 글자로.
THUMB_MODEL = "@cf/black-forest-labs/flux-2-dev"
THUMB_STYLE = ("vibrant highly detailed semi-realistic digital illustration for a youtube finance thumbnail, {p}, "
               "rich saturated colors, warm golden rim light, dramatic, all important objects in the upper two thirds, "
               "lower third of the image darker and simpler, no korean text")
# 썸네일 v7(11/16 사장님 "후킹 확실하게"): 우리 롱폼 7편 클릭률 1.8~5.6% vs 잘 되는 경제 채널 상위 15편 비교 →
# 실사 인물 얼굴을 크게, 요소 3개(얼굴·장면·글자 2줄)만. 진행자는 매번 같은 인물(V7_HOST)로 채널 얼굴을 만든다.
V7_HOST = "a korean man in his early sixties with short gray hair, rimless glasses, navy cardigan over a white shirt"
THUMB_STYLE_V7 = ("photorealistic youtube thumbnail photograph, {p}, sharp focus on the face, bright key light on the face, "
                  "high contrast, vivid saturated colors, shallow depth of field, all important elements in the upper two thirds, "
                  "lower third of the image darker and simpler, no korean text, no watermark")
HEAD_H = 96
SUB_TOP = 880
HAND = ("C:/Windows/Fonts/batang.ttc", 2)  # 궁서: 유언장 손글씨(24번 빈칸 종이)
# 12/5 사장님 "a로 가자": 정보 카드 다크 테마(짙은 남색 바탕·흰 글자·노란 숫자). meta "card_theme": "dark"면 main()이 켠다.
DARK = False
YEL = (255, 214, 0)
D_INK, D_MUTED, D_CARD, D_LINE = (238, 242, 250), (168, 178, 198), (26, 34, 58), (66, 78, 108)


def P(light, dark):
    return dark if DARK else light  # 이 아래는 자막 자리 — 카드가 들어오지 않게 한다


def ease(x):
    return v2.ease(x)


# ---------- 글자 ----------
def segs_of(text, base_col, hi=ORANGE, warn=RED):
    """{강조}·[경고] 마크업을 (글자, 색) 조각으로."""
    segs, col, buf = [], base_col, ""
    for ch in text:
        if ch in "{[":
            if buf:
                segs.append((buf, col))
            buf, col = "", (hi if ch == "{" else warn)
        elif ch in "}]":
            if buf:
                segs.append((buf, col))
            buf, col = "", base_col
        else:
            buf += ch
    if buf:
        segs.append((buf, col))
    return segs


def plain(text):
    return v2.strip_marks(text)


def fit(d, lines, max_w, start, min_size=28, bold=True):
    size = start
    while size > min_size:
        f = gfx.font(size, bold)
        if all(d.textlength(plain(ln), font=f) <= max_w for ln in lines):
            return f
        size -= 2
    return gfx.font(min_size, bold)


def wrap(d, text, f, max_w):
    """단어 단위 줄바꿈(\n은 강제 줄바꿈). 마크업은 줄을 넘어가도 유지되게 줄마다 다시 열어 준다."""
    out = []
    for para in text.split("\n"):
        line, open_mark = "", ""
        for word in para.split(" "):
            cand = (line + " " + word).strip()
            if line and d.textlength(plain(cand), font=f) > max_w:
                out.append(line)
                line = open_mark + word
            else:
                line = cand
            for ch in word:
                if ch in "{[":
                    open_mark = ch
                elif ch in "}]":
                    open_mark = ""
        if open_mark:
            close = "}" if open_mark == "{" else "]"
            out.append(line + close)
        else:
            out.append(line)
    return out


def draw_rich(d, xy, text, f, base_col, anchor="l", stroke=0, stroke_fill=None, hi=None, warn=None):
    hi = hi or P(ORANGE, YEL)
    warn = warn or P(RED, (255, 96, 96))
    if DARK and base_col == INK:
        base_col = D_INK
    elif DARK and base_col == MUTED:
        base_col = D_MUTED
    segs = segs_of(text, base_col, hi, warn)
    total = sum(d.textlength(s, font=f) for s, _ in segs)
    x, y = xy
    if anchor == "c":
        x -= total / 2
    elif anchor == "r":
        x -= total
    for s, c in segs:
        d.text((x, y), s, font=f, fill=c, stroke_width=stroke, stroke_fill=stroke_fill)
        x += d.textlength(s, font=f)
    return total


def draw_block(d, text, f, max_w, x, y, col, anchor="l", gap=12, **kw):
    lines = wrap(d, text, f, max_w)
    for ln in lines:
        draw_rich(d, (x, y), ln, f, col, anchor=anchor, **kw)
        y += f.size + gap
    return y


# ---------- 공통 틀 ----------
def frame_base(ctx, dark=False):
    if DARK and not dark:  # 다크 카드: 위는 남색, 아래로 갈수록 거의 검정 + 위쪽 은은한 빛
        im = gfx.vertical_gradient(W, H, (20, 30, 56), (4, 6, 12))
        im = gfx.add_glow(im, (W // 2, H // 2 - 220), 720, (70, 96, 160), opacity=34)
        dark = True
    elif dark:
        im = gfx.vertical_gradient(W, H, gfx.BG_TOP, gfx.BG_BOTTOM)
        im = gfx.add_glow(im, (W // 2, H // 2 - 80), 620, gfx.ACCENT, opacity=40)
    else:
        im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, HEAD_H], fill=P(NAVY, (8, 12, 26)))
    d.rectangle([0, HEAD_H, W, HEAD_H + 6], fill=GOLD)
    tag = ctx.get("tag", "")
    if tag:
        d.text((48, 22), tag, font=gfx.font(42), fill=(255, 255, 255))
    lf = gfx.font(36)
    d.text((W - 48 - d.textlength(BRAND, font=lf), 28), BRAND, font=lf, fill=GOLD)
    src = ctx.get("source", "")
    if src:
        sf_ = gfx.font(26, bold=False)
        d.text((W - 48 - d.textlength(src, font=sf_), HEAD_H + 18), src, font=sf_, fill=(200, 205, 215) if dark else MUTED)
    return im


def heading(d, text, y=150, dark=False):
    f = fit(d, [text], W - 200, 66, 44)
    dark = dark or DARK
    draw_rich(d, (W / 2, y), text, f, (255, 255, 255) if dark else INK, anchor="c", hi=YEL if DARK else GOLD if dark else ORANGE)
    return y + f.size + 40


def shadow_card(im, box, radius=28, fill=CARD, outline=None, width=0):
    if DARK and fill == CARD:
        fill, outline, width = D_CARD, outline or D_LINE, width or 2
    x0, y0, x1, y1 = [int(v) for v in box]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 4, y0 + 10, x1 + 4, y1 + 10], radius=radius, fill=(20, 30, 50, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    im.paste(Image.alpha_composite(im.convert("RGBA"), sh).convert("RGB"))
    ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=width)


def fade_in(im_from, im_to, p):
    return Image.blend(im_from, im_to, ease(p)) if p < 1 else im_to


# ---------- 장면 종류 ----------
def draw_title(sc, ctx, t):
    im = frame_base({**ctx, "source": ""}, dark=True)
    d = ImageDraw.Draw(im)
    p = ease(t / 0.5)
    num = sc.get("number", "")
    cy = 470
    if num:
        r = 92
        d.ellipse([W / 2 - r, cy - 250 - r, W / 2 + r, cy - 250 + r], fill=GOLD)
        nf = gfx.font(120)
        d.text((W / 2 - d.textlength(num, font=nf) / 2, cy - 250 - 78), num, font=nf, fill=NAVY)
    f = fit(d, sc["title"].split("\n"), W - 240, 104, 60)
    y = cy - 40 + int((1 - p) * 30)
    for ln in sc["title"].split("\n"):
        draw_rich(d, (W / 2, y), ln, f, (255, 255, 255), anchor="c", hi=GOLD, warn=(255, 110, 110), stroke=4, stroke_fill=(0, 0, 0))
        y += f.size + 24
    if sc.get("sub"):
        sfnt = gfx.font(46, bold=False)
        draw_block(d, sc["sub"], sfnt, W - 400, W / 2, y + 30, (215, 220, 230), anchor="c", hi=GOLD)
    return im


def draw_cards(sc, ctx, t, reveal):
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc.get("heading", "")) if sc.get("heading") else 160
    cards = sc["cards"]
    n = len(cards)
    gap = 44
    cw = (W - 160 - gap * (n - 1)) / n
    bf = gfx.font(42, bold=False)

    def need(c):
        h = 54 + (82 if c.get("label") else 0)
        tf = fit(d, wrap(d, c["title"], gfx.font(68), cw - 60), cw - 60, 68, 40)
        h += len(wrap(d, c["title"], tf, cw - 60)) * (tf.size + 10)
        if c.get("body"):
            h += 26 + len(wrap(d, c["body"], bf, cw - 70)) * (bf.size + 12)
        return h + 50
    avail = SUB_TOP - 30 - top
    ch = min(max(max(need(c) for c in cards), 360), avail)
    top = top + (avail - ch) / 2
    for i, c in enumerate(cards):
        if i >= reveal:
            break
        x0 = 80 + i * (cw + gap)
        col = COLORS.get(c.get("color", "navy"), NAVY)
        shadow_card(im, (x0, top, x0 + cw, top + ch))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([x0, top, x0 + cw, top + 18], radius=9, fill=col)
        y = top + 54
        if c.get("label"):
            lf = gfx.font(30)
            lw = d.textlength(c["label"], font=lf) + 36
            d.rounded_rectangle([x0 + cw / 2 - lw / 2, y, x0 + cw / 2 + lw / 2, y + 50], radius=25, fill=col)
            d.text((x0 + cw / 2 - lw / 2 + 18, y + 6), c["label"], font=lf, fill=(255, 255, 255))
            y += 82
        tf = fit(d, wrap(d, c["title"], gfx.font(68), cw - 60), cw - 60, 68, 40)
        y = draw_block(d, c["title"], tf, cw - 60, x0 + cw / 2, y, INK, anchor="c", gap=10)
        if c.get("body"):
            draw_block(d, c["body"], bf, cw - 70, x0 + cw / 2, y + 26, MUTED, anchor="c", gap=12)
    return im


def draw_number(sc, ctx, t):
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 200
    amount = sc["amount"]
    val = amount * ease(t / 0.9)
    shown = f"{val:.1f}" if isinstance(amount, float) and not float(amount).is_integer() else f"{int(round(val)):,}"
    unit = sc.get("unit", "")
    nf, uf = (tfont(270), tfont(120)) if DARK else (gfx.font(250), gfx.font(110))
    col = COLORS.get(sc.get("color", "red"), RED)
    if DARK:
        col = {"red": (255, 96, 96), "green": (70, 220, 140)}.get(sc.get("color", "red"), YEL)
    total = d.textlength(shown, font=nf) + 20 + d.textlength(unit, font=uf)
    x = W / 2 - total / 2
    y = top + 80
    d.text((x, y), shown, font=nf, fill=col)
    d.text((x + d.textlength(shown, font=nf) + 20, y + 120), unit, font=uf, fill=col)
    if sc.get("label"):
        draw_block(d, sc["label"], gfx.font(48), W - 300, W / 2, y + 300, INK, anchor="c")
    if sc.get("note"):
        nf2 = gfx.font(32, bold=False)
        d.text((W / 2 - d.textlength(sc["note"], font=nf2) / 2, SUB_TOP - 60), sc["note"], font=nf2, fill=P(MUTED, D_MUTED))
    return im


def check_mark(d, cx, cy, r, on, col, mark="check"):
    if on:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        if mark == "x":
            w, k = int(r * 0.26), r * 0.4
            d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=(255, 255, 255), width=w)
            d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=(255, 255, 255), width=w)
        else:
            d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255), width=int(r * 0.28))
    else:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=P(LINE, D_LINE), width=5)


def draw_checklist(sc, ctx, t, reveal):
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 170
    items = sc["items"]
    n = len(items)
    row = min(150, (SUB_TOP - 30 - top) / n)
    top = top + ((SUB_TOP - 30 - top) - row * n) / 2
    f = fit(d, [it["text"] for it in items], W - 760, 54, 36)
    for i, it in enumerate(items):
        y = top + i * row
        on = i < reveal
        shadow_card(im, (180, y, W - 180, y + row - 26), radius=24, fill=CARD if on else P((250, 251, 253), (16, 22, 40)))
        d = ImageDraw.Draw(im)
        mid = y + (row - 26) / 2
        col = COLORS.get(it.get("color", "green"), GREEN)
        check_mark(d, 250, mid, 32, on, col, it.get("mark", "check"))
        draw_rich(d, (310, mid - f.size / 2 - 6), it["text"], f, INK if on else P((180, 186, 198), (84, 94, 116)))
        if it.get("right"):
            rf = gfx.font(46)
            d.text((W - 220 - d.textlength(it["right"], font=rf), mid - rf.size / 2 - 6), it["right"], font=rf,
                   fill=COLORS.get(it.get("right_color", "red"), RED) if on else P((200, 204, 212), (84, 94, 116)))
    return im


def draw_compare(sc, ctx, t, reveal):
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 170
    cols = [sc["left"], sc["right"]]
    cw = (W - 160 - 60) / 2
    lf = gfx.font(58)
    body_h = max(sum(len(wrap(d, ln, lf, cw - 90)) * (lf.size + 10) + 26 for ln in c["lines"]) for c in cols)
    avail = SUB_TOP - (90 if sc.get("note") else 30) - top
    bh = min(max(110 + 60 + body_h + 40, 380), avail)
    top = top + (avail - bh) / 2
    for i, c in enumerate(cols):
        if i >= reveal:
            break
        x0 = 80 + i * (cw + 60)
        col = COLORS.get(c.get("color", "green" if i == 0 else "red"), NAVY)
        shadow_card(im, (x0, top, x0 + cw, top + bh))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([x0, top, x0 + cw, top + 110], radius=28, fill=col)
        d.rectangle([x0, top + 80, x0 + cw, top + 110], fill=col)
        hf = gfx.font(54)
        d.text((x0 + cw / 2 - d.textlength(c["title"], font=hf) / 2, top + 22), c["title"], font=hf, fill=(255, 255, 255))
        y = top + 110 + (bh - 110 - body_h) / 2
        for ln in c["lines"]:
            y = draw_block(d, ln, lf, cw - 90, x0 + cw / 2, y, INK, anchor="c", gap=10) + 26
    if sc.get("note"):
        nf = gfx.font(36, bold=False)
        ImageDraw.Draw(im).text((W / 2, SUB_TOP - 70), sc["note"], font=nf, fill=P(MUTED, D_MUTED), anchor="ma")
    return im


def draw_timeline(sc, ctx, t, reveal):
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 200
    pts = sc["points"]
    n = len(pts)
    ly = (top + SUB_TOP) / 2 - 40
    x0, x1 = (330, W - 330) if n > 2 else (520, W - 520)
    d.line([(x0, ly), (x1, ly)], fill=P(LINE, D_LINE), width=10)
    step = (x1 - x0) / max(n - 1, 1)
    for i, p in enumerate(pts):
        x = x0 + i * step if n > 1 else W / 2
        on = i < reveal
        col = COLORS.get(p.get("color", "navy"), NAVY) if on else P((200, 204, 212), (70, 80, 104))
        if DARK and on and p.get("color", "navy") == "navy":
            col = (150, 180, 240)
        r = 34 if p.get("active") else 24
        d.ellipse([x - r, ly - r, x + r, ly + r], fill=col)
        if not on:
            continue
        df = gfx.font(60 if p.get("active") else 52)
        d.text((x - d.textlength(p["date"], font=df) / 2, ly - 130), p["date"], font=df, fill=col)
        draw_block(d, p["label"], gfx.font(42, bold=bool(p.get("active"))), min(step, 600) - 20, x, ly + 62, INK, anchor="c", gap=12)
    return im


def cover16(path, bright=0.55):
    im = Image.open(path).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1), Image.LANCZOS)
    left, top = (im.width - W) // 2, (im.height - H) // 2
    return ImageEnhance.Brightness(im.crop((left, top, left + W, top + H))).enhance(bright)


def draw_photo(sc, ctx, t, img_path):
    if img_path:
        im = cover16(img_path)
    else:
        im = gfx.add_glow(gfx.vertical_gradient(W, H, gfx.BG_TOP, gfx.BG_BOTTOM), (W // 2, H // 2), 600, gfx.ACCENT, opacity=40)
    d = ImageDraw.Draw(im)
    lf = gfx.font(34)
    d.text((W - 48 - d.textlength(BRAND, font=lf), 30), BRAND, font=lf, fill=GOLD)
    lines = sc["caption"].split("\n")
    f = fit(d, lines, W - 260, 96, 56)
    p = ease(t / 0.4)
    y = H * 0.42 - (len(lines) * (f.size + 22)) / 2 + (1 - p) * 24
    for ln in lines:
        draw_rich(d, (W / 2, y), ln, f, (255, 255, 255), anchor="c", hi=GOLD, warn=(255, 110, 110), stroke=8, stroke_fill=(0, 0, 0))
        y += f.size + 22
    return im


def draw_quote(sc, ctx, t):
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 200
    qf = gfx.font(54)
    n_lines = len(wrap(d, sc["text"], qf, W - 440 - 160))
    bh = 70 + n_lines * (qf.size + 18) + (100 if sc.get("cite") else 40)
    avail = SUB_TOP - 40 - top
    y0 = top + max((avail - bh) / 2, 0)
    box = (220, y0, W - 220, y0 + min(bh, avail))
    shadow_card(im, box, fill=P((255, 252, 244), (30, 38, 64)), outline=P(None, D_LINE), width=P(0, 2))
    d = ImageDraw.Draw(im)
    d.rectangle([box[0], box[1] + 30, box[0] + 14, box[3] - 30], fill=GOLD)
    y = draw_block(d, sc["text"], qf, box[2] - box[0] - 160, box[0] + 80, box[1] + 60, INK, gap=18)
    if sc.get("cite"):
        cf_ = gfx.font(32, bold=False)
        d.text((box[2] - 60 - d.textlength(sc["cite"], font=cf_), box[3] - 80), sc["cite"], font=cf_, fill=P(MUTED, D_MUTED))
    return im


LAMP = {"red": (255, 72, 72), "green": (52, 214, 124)}


def draw_signal(sc, ctx, t, reveal):
    """12/26 롱폼 23 '우리 집은 어느 쪽?': 신호등 화면. lamps = [{color: red|green, text, note}] 1~2개, 하나씩 켜진다."""
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 170
    n = len(sc["lamps"])
    cw = (W - 160 - 60) / 2
    x_start = (W - (cw * n + 60 * (n - 1))) / 2
    bot = SUB_TOP - 30
    for i, c in enumerate(sc["lamps"]):
        on, col = i < reveal, LAMP[c["color"]]
        x0 = x_start + i * (cw + 60)
        shadow_card(im, (x0, top, x0 + cw, bot), outline=col if on else None, width=6 if on else 0)
        cx, cy, r = int(x0 + cw / 2), int(top + 170), 104
        if on:
            glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([cx - r - 34, cy - r - 34, cx + r + 34, cy + r + 34], fill=col + (120,))
            im.paste(Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(30))).convert("RGB"))
        d = ImageDraw.Draw(im)
        d.ellipse([cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12], fill=(8, 11, 20))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col if on else (44, 52, 74))
        if on:
            d.ellipse([cx - r * 0.55, cy - r * 0.68, cx - r * 0.05, cy - r * 0.3], fill=tuple(min(255, v + 70) for v in col))
            f = fit(d, c["text"].split("\n"), cw - 80, 64, 40)
            y = draw_block(d, c["text"], f, cw - 80, cx, cy + r + 44, INK, anchor="c", gap=12)
            if c.get("note"):
                draw_block(d, c["note"], gfx.font(38, bold=False), cw - 80, cx, y + 14, MUTED, anchor="c", gap=8)
    return im


def draw_quiz(sc, ctx, t, reveal):
    """12/26: 퀴즈 화면. options 2~3개, "pause"(초) 동안 3·2·1을 세고, "answer"(번호)가 있으면 정답만 밝힌다."""
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    ans = sc.get("answer")
    lf = tfont(46)
    lab = sc.get("label", "정답" if ans is not None else "퀴즈")
    lw = d.textlength(lab, font=lf) + 64
    d.rounded_rectangle([W / 2 - lw / 2, 138, W / 2 + lw / 2, 210], radius=36, fill=LAMP["green"] if ans is not None else YEL)
    d.text((W / 2 - d.textlength(lab, font=lf) / 2, 148), lab, font=lf, fill=(10, 14, 26))
    qf = fit(d, sc["question"].split("\n"), W - 220, 78, 50)
    y = draw_block(d, sc["question"], qf, W - 220, W / 2, 246, INK, anchor="c", gap=14) + 34
    n, gap = len(sc["options"]), 44
    ow = min((W - 200 - gap * (n - 1)) / n, 760)
    x_start = (W - (ow * n + gap * (n - 1))) / 2
    bot = SUB_TOP - (150 if sc.get("text") or sc.get("pause") else 40)
    oh = min(bot - y, 300)
    y += (bot - y - oh) / 2
    of = fit(d, [ln for o in sc["options"] for ln in o.split("\n")], ow - 60, 130 if max(len(o) for o in sc["options"]) <= 2 else 74, 36)
    for i, o in enumerate(sc["options"]):
        x0, right = x_start + i * (ow + gap), ans == i
        shadow_card(im, (x0, y, x0 + ow, y + oh), outline=LAMP["green"] if right else None, width=8 if right else 0,
                    fill=(18, 74, 52) if right and DARK else CARD)
        d = ImageDraw.Draw(im)
        lines = [ln for part in o.split("\n") for ln in wrap(d, part, of, ow - 50)]
        ty = y + (oh - len(lines) * (of.size + 12)) / 2 - 6
        for ln in lines:
            if ans is not None and not right:
                d.text((x0 + ow / 2 - d.textlength(plain(ln), font=of) / 2, ty), plain(ln), font=of, fill=(98, 108, 134))
            else:
                draw_rich(d, (x0 + ow / 2, ty), ln, of, INK, anchor="c")
            ty += of.size + 12
    if sc.get("text"):
        tf = fit(d, [sc["text"]], W - 220, 56, 36)
        draw_rich(d, (W / 2, SUB_TOP - 112), sc["text"], tf, INK, anchor="c")
    elif sc.get("pause") and reveal >= 2:
        cx, cy, r = W / 2, SUB_TOP - 78, 56
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YEL)
        nf, num = tfont(76), str(5 - reveal)
        d.text((cx, cy), num, font=nf, fill=(10, 14, 26), anchor="mm")
    return im


FORM_ROWS = ["도장", "주소", "날짜", "이름", "내용 전부"]


def draw_form(sc, ctx, t, reveal):
    """2027-01 롱폼 24: 유언장 빈칸 종이. rows = 칸마다 {v: 손글씨, s: ok|bad|empty}, now = 이번에 채우는 칸(1단계엔 비어 있다가 2단계에 채워짐)."""
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 150
    x0, x1, y0, y1 = 330, W - 330, top + 6, SUB_TOP - 24
    shadow_card(im, (x0, y0, x1, y1), radius=14, fill=(247, 241, 226))
    d = ImageDraw.Draw(im)
    now = sc.get("now")
    now = now if isinstance(now, list) else [now]
    rows, names = sc["rows"], sc.get("names", FORM_ROWS)
    rh = (y1 - y0 - 36) / len(rows)
    red, green, ink, grey = (214, 44, 44), (24, 150, 88), (34, 32, 40), (168, 158, 140)
    for i, r in enumerate(rows):
        y, st = y0 + 18 + i * rh, r.get("s", "ok")
        mid = y + rh / 2
        wait = i in now and reveal < 2
        if i in now:
            d.rounded_rectangle([x0 + 16, y + 4, x1 - 16, y + rh - 4], radius=14, fill=(255, 236, 170) if st != "bad" else (252, 218, 212))
        elif i:
            d.line([(x0 + 40, y), (x1 - 40, y)], fill=(222, 212, 190), width=2)
        off = wait or st == "empty"
        col = grey if off else red if st == "bad" else green
        cx, rr = x0 + 78, 31
        d.ellipse([cx - rr, mid - rr, cx + rr, mid + rr], fill=col)
        d.text((cx, mid), str(i + 1), font=gfx.font(38), fill=(255, 255, 255), anchor="mm")
        d.text((x0 + 134, mid), names[i], font=gfx.font(46), fill=ink if not off or i in now else grey, anchor="lm")
        vx = x0 + 400
        if off:
            for k in range(int((x1 - 150 - vx) // 30)):
                d.line([(vx + k * 30, mid + 24), (vx + k * 30 + 16, mid + 24)], fill=grey, width=3)
        elif r.get("seal"):
            q = min(rh * 0.40, 50)
            d.ellipse([vx + 10, mid - q, vx + 10 + 2 * q, mid + q], outline=red, width=6)
            d.text((vx + 10 + q, mid), "인", font=ImageFont.truetype(HAND[0], int(q * 1.15), index=HAND[1]), fill=red, anchor="mm")
            if r.get("v"):
                d.text((vx + 40 + 2 * q, mid), r["v"], font=ImageFont.truetype(HAND[0], 42, index=HAND[1]), fill=ink, anchor="lm")
        else:
            sz = 50
            while sz > 30 and d.textlength(r["v"], font=ImageFont.truetype(HAND[0], sz, index=HAND[1])) > x1 - 150 - vx:
                sz -= 2
            d.text((vx, mid), r["v"], font=ImageFont.truetype(HAND[0], sz, index=HAND[1]), fill=red if st == "bad" else ink, anchor="lm")
        if not off:
            check_mark(d, x1 - 84, mid, 32, True, col, "x" if st == "bad" else "check")
    return im


def draw_blocks(sc, ctx, t, reveal):
    """12/26: "열 덩어리 중 네 덩어리" — total개 중 on개만 켜서 비율을 보여 준다. 처음엔 전부 회색, 그다음 on개가 켜진다."""
    im = frame_base(ctx)
    d = ImageDraw.Draw(im)
    top = heading(d, sc["heading"]) if sc.get("heading") else 200
    n, on, gap = sc["total"], sc["on"], 22
    bw = min((W - 240 - gap * (n - 1)) / n, 150)
    x0, y0, lit = (W - (bw * n + gap * (n - 1))) / 2, top + 90, reveal >= 2
    for i in range(n):
        x, hot = x0 + i * (bw + gap), lit and i >= n - on
        shadow_card(im, (x, y0, x + bw, y0 + bw * 1.5), radius=20, fill=LAMP["red"] if hot else (52, 62, 90) if DARK else (205, 211, 222))
    d = ImageDraw.Draw(im)
    if lit:
        xs, yb = x0 + (n - on) * (bw + gap), y0 + bw * 1.5 + 34
        d.line([(x0, yb), (xs - gap, yb)], fill=LAMP["green"], width=8)
        d.line([(xs, yb), (x0 + n * (bw + gap) - gap, yb)], fill=LAMP["red"], width=8)
        f = gfx.font(50)
        draw_rich(d, ((x0 + xs - gap) / 2, yb + 24), sc["off_label"], f, INK, anchor="c")
        draw_rich(d, ((xs + x0 + n * (bw + gap) - gap) / 2, yb + 24), sc["on_label"], f, INK, anchor="c")
    if sc.get("note"):
        nf = gfx.font(36, bold=False)
        d.text((W / 2 - d.textlength(sc["note"], font=nf) / 2, SUB_TOP - 80), sc["note"], font=nf, fill=P(MUTED, D_MUTED))
    return im


def n_steps(sc):
    k = sc["kind"]
    if k == "blocks":
        return 2
    if k == "form":
        return 2 if sc.get("now") is not None else 1
    if k == "signal":
        return len(sc["lamps"])
    if k == "quiz":
        return 4 if sc.get("pause") else 1
    if k == "cards":
        return len(sc["cards"])
    if k == "checklist":
        return len(sc["items"])
    if k == "compare":
        return 2
    if k == "timeline":
        return len(sc["points"])
    return 1


def draw(sc, ctx, t, reveal, img_path):
    k = sc["kind"]
    if k == "title":
        return draw_title(sc, ctx, t)
    if k == "cards":
        return draw_cards(sc, ctx, t, reveal)
    if k == "number":
        return draw_number(sc, ctx, t)
    if k == "checklist":
        return draw_checklist(sc, ctx, t, reveal)
    if k == "compare":
        return draw_compare(sc, ctx, t, reveal)
    if k == "timeline":
        return draw_timeline(sc, ctx, t, reveal)
    if k == "photo":
        return draw_photo(sc, ctx, t, img_path)
    if k == "signal":
        return draw_signal(sc, ctx, t, reveal)
    if k == "quiz":
        return draw_quiz(sc, ctx, t, reveal)
    if k == "blocks":
        return draw_blocks(sc, ctx, t, reveal)
    if k == "form":
        return draw_form(sc, ctx, t, reveal)
    return draw_quote(sc, ctx, t)


# ---------- 렌더 ----------
def run(cmd):
    v2.run(cmd)


def reveal_times(sc, dur):
    """단계형 장면(카드·체크리스트 등)은 장면 앞 70% 구간에 고르게 하나씩 드러낸다. "reveal_at"(초 목록)으로 직접 지정 가능."""
    n = n_steps(sc)
    if sc["kind"] == "quiz" and sc.get("pause"):  # 문제를 다 읽은 뒤 쉬는 동안 3·2·1
        pz = float(sc["pause"])
        return [0.0] + [max(dur - pz + pz * i / 3, 0.1) for i in range(3)]
    if sc.get("reveal_at"):
        return [0.0] + [min(float(x), dur - 0.3) for x in sc["reveal_at"]][: n - 1]
    if n <= 1 or sc.get("reveal") == "all":
        return [0.0]
    span = dur * 0.7
    return [span * i / n for i in range(n)]


def render_scene(work, idx, sc, ctx, img_path, dur):
    """변화 시점마다 짧은 전환 프레임(0.35초, 숫자는 0.9초)을 만들고 나머지는 정지 화면으로 채운다."""
    events = reveal_times(sc, dur)
    if sc.get("reveal") == "all":
        events = [0.0]
    events = [round(e * FPS) / FPS for e in events]  # 12/26: 조각마다 1프레임씩 잘려 14분 영상에서 화면이 0.6초 앞섰다
    parts = []
    prev = Image.new("RGB", (W, H), P(BG, (8, 12, 20)) if sc["kind"] not in ("title", "photo") else (8, 12, 20))
    sdir = os.path.join(work, f"s{idx:03d}")
    os.makedirs(sdir, exist_ok=True)
    for e_i, e in enumerate(events):
        nxt = events[e_i + 1] if e_i + 1 < len(events) else dur
        reveal = e_i + 1 if len(events) > 1 else n_steps(sc)
        anim = min(0.9 if sc["kind"] == "number" and e_i == 0 else 0.35, max(nxt - e, 1 / FPS))
        n_anim = max(min(round(anim * FPS), round((nxt - e) * FPS)), 1)
        target = draw(sc, ctx, 5.0, reveal, img_path)
        fdir = os.path.join(sdir, f"e{e_i}")
        os.makedirs(fdir, exist_ok=True)
        for k in range(n_anim):
            tt = k / FPS
            if sc["kind"] in ("number", "title", "photo") and e_i == 0:
                fr = draw(sc, ctx, tt, reveal, img_path)
                if sc["kind"] != "number":
                    fr = fade_in(prev, fr, tt / anim)
            else:
                fr = fade_in(prev, target, tt / anim)
            fr.save(os.path.join(fdir, f"{k:04d}.png"))
        a_mp4 = os.path.join(sdir, f"a{e_i}.mp4")
        run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(fdir, "%04d.png"), *ENC, a_mp4])
        parts.append(a_mp4)
        hold = round((nxt - e) * FPS) - n_anim
        if hold > 0:
            png = os.path.join(sdir, f"h{e_i}.png")
            target.save(png)
            h_mp4 = os.path.join(sdir, f"h{e_i}.mp4")
            run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", png, "-frames:v", str(hold), *ENC, h_mp4])
            parts.append(h_mp4)
        prev = target
        shutil.rmtree(fdir, ignore_errors=True)
    lst = os.path.join(sdir, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p in parts:
            f.write(f"file '{os.path.basename(p)}'\n")
    out = os.path.join(work, f"scene_{idx:03d}.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
    return out, prev


def get_image(key, prompt, img_dir):
    p = os.path.join(img_dir, f"{key}.jpg")
    if os.path.exists(p):
        return p
    if not prompt:
        return None
    if "no text" not in prompt.lower():
        prompt += ", no text"
    for attempt in range(3):
        try:
            cf.generate(prompt, p, steps=4)
            return p
        except Exception as e:  # 이 장면만 그라데이션으로 대체
            print(f"  이미지 생성 실패 {key} (시도 {attempt + 1}/3): {str(e)[:120]}", flush=True)
            time.sleep(2)
    return None


def gen_art(prompt, out, model=None, raw=False):
    """FLUX.2 klein(16:9 바로 생성, 장당 약 6초). 실패하면 None — 그 장면은 그라데이션으로 대체된다."""
    with open(cf.CRED_PATH, encoding="utf-8") as f:
        cred = json.load(f)
    b = uuid.uuid4().hex
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
             for k, v in (("prompt", prompt if raw else ART_STYLE.format(p=prompt)), ("width", ART_W), ("height", ART_H))]
    parts.append(f"--{b}--\r\n".encode())
    url = f"https://api.cloudflare.com/client/v4/accounts/{cred['account_id']}/ai/run/{model or KLEIN}"
    req = urllib.request.Request(url, data=b"".join(parts), headers={
        "Authorization": "Bearer " + cred["api_token"], "Content-Type": f"multipart/form-data; boundary={b}"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            with open(out, "wb") as f:
                f.write(base64.b64decode(data["result"]["image"]))
            return out
        except Exception as e:  # 한도·네트워크 — 이 장면만 대체
            print(f"  그림 생성 실패 (시도 {attempt + 1}/3): {str(e)[:160]}", flush=True)
            time.sleep(3)
    return None


def art_overlay(sc, title, en):
    """그림 위에 얹는 글자층(RGBA): 오른쪽 위 큰 제목 + 영어 부제, 왼쪽 큰 숫자, 왼쪽 위 로고."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if title:  # 제목이 없는 장면은 그림을 어둡게 하지 않는다(12/27)
        ImageDraw.Draw(sh).rectangle([W * 0.42, 0, W, 230], fill=(0, 0, 0, 120))
        lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(lay)
    hi, warn = (255, 200, 60), (255, 84, 84)
    if title:
        f = fit(d, [title], W - 760, 92, 56)
        draw_rich(d, (W - 70, 56), title, f, (255, 255, 255), anchor="r", stroke=7, stroke_fill=(0, 0, 0), hi=hi, warn=warn)
        if en:
            ef = gfx.font(34, bold=False)
            d.text((W - 70 - d.textlength(en, font=ef), 66 + f.size + 14), en, font=ef, fill=(228, 228, 232),
                   stroke_width=2, stroke_fill=(0, 0, 0))
    if sc.get("big"):
        bf = fit(d, sc["big"].split("\n"), 760, 132, 70)
        y = 330
        for ln in sc["big"].split("\n"):
            draw_rich(d, (90, y), ln, bf, (255, 255, 255), stroke=9, stroke_fill=(0, 0, 0), hi=hi, warn=warn)
            y += bf.size + 20
    lf = gfx.font(32)
    d.rounded_rectangle([40, 36, 80 + d.textlength(BRAND, font=lf), 92], radius=28, fill=(10, 14, 22, 170), outline=GOLD + (255,), width=2)
    d.text((60, 42), BRAND, font=lf, fill=GOLD + (255,))
    return lay


CLIP_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "롱폼촬영")


def find_clip(name):
    """12/26 사장님 '진행하자': 직접 찍은 화면. art 장면에 "clip": "1_손가락"이 있고 바탕 화면 롱폼촬영 폴더에 그 이름의 영상이 있으면
    그림 대신 쓴다. 없으면 그림 그대로. 저장소가 공개라 촬영본은 절대 커밋하지 않는다."""
    if name and os.path.isdir(CLIP_DIR):
        for f in sorted(os.listdir(CLIP_DIR)):
            if os.path.splitext(f)[0] == name and f.lower().endswith((".mp4", ".mov", ".m4v")):
                return os.path.join(CLIP_DIR, f)
    return None


def render_clip(work, idx, sc, clip, dur, title, en):
    """직접 찍은 영상: 소리는 버리고 화면을 꽉 채워 자르고, 짧으면 되풀이한다. "clip_start"(초)부터 쓴다."""
    sdir = os.path.join(work, f"s{idx:03d}")
    os.makedirs(sdir, exist_ok=True)
    ov = os.path.join(sdir, "ov.png")
    art_overlay(sc, title, en).save(ov)
    n = max(round(dur * FPS), 2)
    out = os.path.join(work, f"scene_{idx:03d}.mp4")
    st = float(sc.get("clip_start", 0))
    st = st if st < base.get_duration(clip) - 1 else 0
    flt = (f"[0:v]fps={FPS},trim=start={st},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[bg];"
           f"[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[ov];[bg][ov]overlay=0:0,format=yuv420p[v]")
    run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", clip, "-loop", "1", "-framerate", str(FPS), "-i", ov,
         "-filter_complex", flt, "-map", "[v]", "-an", "-frames:v", str(n), *ENC, out])
    fr = os.path.join(sdir, "last.png")
    run(["ffmpeg", "-y", "-ss", f"{max(n / FPS / 2, 0):.2f}", "-i", out, "-frames:v", "1", fr])
    return out, Image.open(fr).convert("RGB")


def render_art(work, idx, sc, img_path, dur, title, en):
    """배경 그림은 ffmpeg zoompan으로 천천히 확대(짝수)·축소(홀수), 글자층은 0.4초 페이드인으로 위에 얹는다."""
    sdir = os.path.join(work, f"s{idx:03d}")
    os.makedirs(sdir, exist_ok=True)
    bg = os.path.join(sdir, "bg.png")
    if img_path:
        im = Image.open(img_path).convert("RGB").resize((W, H), Image.LANCZOS)
        im = ImageEnhance.Brightness(im).enhance(0.9)
    else:
        im = gfx.add_glow(gfx.vertical_gradient(W, H, gfx.BG_TOP, gfx.BG_BOTTOM), (W // 2, H // 2), 600, gfx.ACCENT, opacity=40)
    im.save(bg)
    ov = os.path.join(sdir, "ov.png")
    lay = art_overlay(sc, title, en)
    lay.save(ov)
    n = max(round(dur * FPS), 2)
    zoom = f"1+0.07*on/{n}" if idx % 2 == 0 else f"1.07-0.07*on/{n}"
    out = os.path.join(work, f"scene_{idx:03d}.mp4")
    flt = (f"[0:v]scale=3840:2160,zoompan=z='{zoom}':d={n}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}[bg];"
           f"[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[ov];[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]")
    run(["ffmpeg", "-y", "-i", bg, "-loop", "1", "-framerate", str(FPS), "-i", ov,
         "-filter_complex", flt, "-map", "[v]", "-frames:v", str(n), *ENC, out])
    final = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
    return out, final


def voice_style_path(name):
    """meta "voice_style"(M1·M3 등) → assets/voice_style_<이름>.json. 롱폼 목소리는 10/29 사용자가 M1로 골랐다(쇼츠는 M3 그대로)."""
    path = os.path.join(base.BASE_DIR, "assets", f"voice_style_{name}.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"목소리 스타일 없음: {path} (vendor/supertonic_clone/supertonic3/voice_styles/에서 복사)")
    return path


def chapter_voice(ci, ch, work, rate, fresh, style="M3", fetch=True):
    cdir = os.path.join(work, f"voice_ch{ci:02d}")
    os.makedirs(cdir, exist_ok=True)
    wav = os.path.join(cdir, "voice.wav")
    words_p = os.path.join(cdir, "words.json")
    text = " ".join(s["voice"].strip() for s in ch["scenes"])
    text_p = os.path.join(cdir, "source.txt")
    key = text + "|" + rate + "|" + style + (f"|{base.VOICE_STEPS}" if base.VOICE_STEPS else "")
    same = os.path.exists(text_p) and open(text_p, encoding="utf-8").read() == key
    if not fresh and same and os.path.exists(wav) and os.path.exists(words_p):
        with open(words_p, encoding="utf-8") as f:
            return wav, [tuple(w) for w in json.load(f)]
    if style.startswith("google:"):  # 구글 목소리(12/31). rate는 쓰지 않는다
        if not fetch:  # 롱폼은 여기서 바로 녹음하지 않는다: 숫자 읽기(say)·소리 크기 맞추기가 빠지고 하루 10번 한도를 모르게 쓴다(1/1 23번)
            raise SystemExit(f"{ci}장 구글 목소리가 없거나 대본이 바뀜 → google_voice.py --record … 를 먼저 돌릴 것")
        import google_voice
        words = google_voice.synth(text, style.split(":", 1)[1], wav)
    else:
        prev = base.CLONED_VOICE_STYLE
        base.CLONED_VOICE_STYLE = voice_style_path(style)  # tts_cloned_voice가 이 상수를 읽는다
        try:
            words = base.tts_cloned_voice(text, cdir, wav, rate)
        finally:
            base.CLONED_VOICE_STYLE = prev
    with open(words_p, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False)
    with open(text_p, "w", encoding="utf-8") as f:
        f.write(key)
    return wav, words


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Malgun Gothic,56,&H0000E6FF,&H0000E6FF,&H20000000,&H20000000,-1,0,0,0,100,100,0,0,3,14,0,2,160,160,44,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


SUB_ALONE = {"한", "두", "세", "네", "이", "그", "저", "안", "못", "더", "또", "내", "우리", "산", "판", "새", "온", "약", "잘", "꼭", "다", "몇", "첫", "이런", "그런", "다른", "빨리", "직접", "가까운", "적어도"}
SUB_DEPEND = ("것", "분은", "분이", "분도", "더 ", "금액이", "사서 ", "게 ", "거예요", "겁니다", "수 ", "쪽", "때", "때문", "정도", "뒤", "이후", "안에", "안 ", "만큼", "중에", "동안", "보고", "있", "없", "되", "하고", "두시", "주")
SUB_JOSA = re.compile(r"(에서|으로|까지|부터|에게|보다|은|는|을|를|이|가|에|로|도|만|와|과)$")
SUB_CLAUSE = re.compile(r"(면|고|는데|은데|인데|지만|아서|어서|려고|해도|아도|어도|니까|다고|라고)$")


def break_cost(a, b):
    """a 단어 뒤에서 자막을 끊을 때의 어색함(0이 가장 자연스럽다). 12/27: "0원, 한 / 사람은"처럼 끊기던 것을 고친다."""
    if a.endswith(","):
        return 0
    if a in SUB_ALONE or (b + " ").startswith(SUB_DEPEND) or re.fullmatch(r"[\d,]+(년|월|일|만|억)?", a):
        return 60
    if SUB_CLAUSE.search(a):
        return 8
    return 16 if SUB_JOSA.search(a) else 32


def split_sentence(sent, max_chars, max_dur):
    """한 문장을 자막 줄로 나눈다. 글자 수·시간 한도 안에서 어색함과 너무 짧은 줄이 가장 적은 나눔을 고른다."""
    n = len(sent)
    best = [(0.0, 0)] + [(float("inf"), 0)] * n
    for e in range(1, n + 1):
        for s in range(e - 1, -1, -1):
            size = len(" ".join(w for _, _, w in sent[s:e]))
            if e - s > 1 and (size > max_chars or sent[e - 1][1] - sent[s][0] > max_dur):
                break
            c = best[s][0] + 12 + (0 if e == n else break_cost(sent[e - 1][2].strip(), sent[e][2].strip()))
            if n > e - s:
                c += max(0, 11 - size) * 5
            if c < best[e][0]:
                best[e] = (c, s)
    out, e = [], n
    while e:
        s = best[e][1]
        out.insert(0, sent[s:e])
        e = s
    return out


def sentence_groups(words, max_chars=34, max_dur=4.8):
    """자막 묶음이 문장 끝(. ? !)을 넘어가지 않게 문장마다 따로 묶는다 — 넘어가면 다음 장면 문장이 앞 화면에 미리 뜬다."""
    groups, sent = [], []
    for w in words:
        sent.append(w)
        if w[2].rstrip().endswith((".", "?", "!")):
            groups += split_sentence(sent, max_chars, max_dur)
            sent = []
    if sent:
        groups += split_sentence(sent, max_chars, max_dur)
    return groups


def write_subs(words, path):
    groups = sentence_groups(words)
    with open(path, "w", encoding="utf-8") as f:
        f.write(ASS_HEADER)
        for n, g in enumerate(groups):
            end = g[-1][1] + 0.05
            if n + 1 < len(groups):
                end = min(end, groups[n + 1][0][0])
            f.write(f"Dialogue: 0,{base.fmt_ts(g[0][0])},{base.fmt_ts(end)},Sub,,0,0,0,,{' '.join(w for _, _, w in g)}\n")
    return len(groups)


def write_srt(words, path):
    """유튜브 자막 파일(10/30): 화면에 박힌 자막과 같은 묶음·타이밍. 대본 그대로라 자동 자막보다 정확(장특공제·종부세 같은 용어)."""
    def ts(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    groups = sentence_groups(words)
    with open(path, "w", encoding="utf-8") as f:
        for n, g in enumerate(groups, 1):
            end = g[-1][1] + 0.05
            if n < len(groups):  # 다음 줄과 겹치면 두 줄이 동시에 떠서 다음 줄 시작에서 끊는다
                end = min(end, groups[n][0][0])
            f.write(f"{n}\n{ts(g[0][0])} --> {ts(end)}\n{' '.join(w for _, _, w in g)}\n\n")
    return len(groups)


def mix(voice, sr, scene_starts, chapter_starts, out, ticks=(), sfx=True):
    """sfx=False(meta "sfx": false): 장면 넘김·장 시작·퀴즈 소리를 하나도 넣지 않는다(12/31 사장님 "특수 음향 틱 이런거 빼자", 1/1 롱폼에도 적용)"""
    if not sfx:
        sf.write(out, voice * min(1.0, 0.95 / max(float(np.max(np.abs(voice))), 1e-6)), sr)
        return
    track = np.zeros(len(voice) + sr)
    track[:len(voice)] += voice

    def put(sig, t):
        i = int(t * sr)
        if 0 <= i < len(track):
            track[i:i + len(sig)] += sig[:len(track) - i]

    put(v2.impact(sr, amp=0.22), 0.0)
    for s in scene_starts[1:]:
        put(v2.whoosh(sr, amp=0.045), max(s - 0.05, 0))
    for s in chapter_starts[1:]:
        put(v2.ding(sr, amp=0.07), s + 0.05)
    for s in ticks:  # 퀴즈 3·2·1
        put(v2.ding(sr, amp=0.05), s)
    peak = np.max(np.abs(track))
    if peak > 0.95:
        track *= 0.95 / peak
    sf.write(out, track[:len(voice)], sr)


TARGET_LUFS = -15.0


def loudness(path, af=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", (af + "," if af else "") + "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def level_filter(path):
    """12/26: 우리 롱폼은 모두 약 -25.7 LUFS로 유튜브 기준(-14)보다 훨씬 작았다. 부드럽게 누르고 키운 뒤 최고점만 막는다.
    1/1: 구글 목소리는 높낮이 차가 커서 어림 계산으로는 -17.7에 그쳤다 → 실제로 재면서 맞춘다(최고점은 4배로 늘려서 막아야 -1dB를 넘지 않는다)."""
    gain = TARGET_LUFS - loudness(path) + 1.5
    for _ in range(4):
        af = f"acompressor=threshold=-22dB:ratio=2:attack=8:release=120,volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=4:release=60:level=false,aresample=48000"
        miss = TARGET_LUFS - 1 - loudness(path, af)  # 실제 결과는 -16 안팎이 기준이었다
        if abs(miss) < 0.3:
            break
        gain += miss
    return af


THUMB_FONT = os.path.join(base.BASE_DIR, "assets", "fonts", "BlackHanSans-Regular.ttf")  # 경제해적단식 굵은 제목 글꼴(OFL, 10/29)


def tfont(size):
    from PIL import ImageFont
    return ImageFont.truetype(THUMB_FONT, size) if os.path.exists(THUMB_FONT) else gfx.font(size)


def tfit(d, text, max_w, start, min_size=40):
    size = start
    while size > min_size and d.textlength(plain(text), font=tfont(size)) > max_w:
        size -= 4
    return tfont(size)


def _rich_layer(size, xy, text, f, cols, stroke, stroke_fill):
    """마크업 글자를 투명 레이어에 그린다(그림자 흐림용)."""
    from PIL import ImageDraw as _D
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = _D.Draw(lay)
    x, y = xy
    for seg, col in segs_of(text, *cols):
        d.text((x, y), seg, font=f, fill=col, stroke_width=stroke, stroke_fill=stroke_fill)
        x += d.textlength(seg, font=f)
    return lay


TH_COLS = {"white": (255, 255, 255), "yellow": (255, 222, 0), "red": (255, 56, 48), "green": (90, 235, 70),
           "violet": (176, 160, 255), "sky": (110, 200, 255)}


def segs6(text, base="white", yellow="yellow", red="red", green="green"):
    """썸네일 v6 마크업: {노랑} [빨강] <초록> — 경제해적단처럼 한 장에 3~4색을 섞는다."""
    opens = {"{": yellow, "[": red, "<": green}
    segs, col, buf = [], base, ""
    for ch in text:
        if ch in opens:
            if buf:
                segs.append((buf, col))
            buf, col = "", opens[ch]
        elif ch in "}]>":
            if buf:
                segs.append((buf, col))
            buf, col = "", base
        else:
            buf += ch
    if buf:
        segs.append((buf, col))
    return [(s, TH_COLS.get(c, c) if isinstance(c, str) else c) for s, c in segs]


def plain6(text):
    return "".join(s for s, _ in segs6(text))


def _rich6(size, xy, text, f, stroke, shadow=False, cols=None):
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x, y = xy
    for seg, col in segs6(text, **(cols or {})):
        fill = (0, 0, 0, 255) if shadow else tuple(col) + (255,)
        d.text((x, y), seg, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        x += d.textlength(seg, font=f)
    return lay


def _thumb_board(b):
    """그림 속 전광판(경제해적단 '원/달러 환율 1,562원' 판): 작은 제목 + 큰 숫자 + 작은 설명, 살짝 기울임."""
    vf = tfont(b.get("size", 92))
    lf = tfont(int(vf.size * 0.36))
    sf_ = tfont(int(vf.size * 0.3))
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(max(tmp.textlength(b.get("value", ""), font=vf), tmp.textlength(b.get("label", ""), font=lf),
                tmp.textlength(b.get("sub", ""), font=sf_)) + 70)
    h = int(vf.size * 1.12 + (lf.size + 14 if b.get("label") else 0) + (sf_.size + 10 if b.get("sub") else 0) + 34)
    pad = 40
    lay = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad + 8, pad + 12, pad + w + 8, pad + h + 12], radius=14, fill=(0, 0, 0, 210))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(lay)
    edge = {"gold": (232, 186, 70), "white": (240, 240, 240), "red": (226, 30, 30)}.get(b.get("edge", "gold"), (232, 186, 70))
    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=14, fill=(16, 18, 26, 240), outline=edge, width=5)
    y = pad + 16
    cx = pad + w / 2
    if b.get("label"):
        d.text((cx, y), b["label"], font=lf, fill=(235, 235, 235), anchor="ma")
        y += lf.size + 14
    col = TH_COLS.get(b.get("color", "green"), (90, 235, 70))
    d.text((cx, y), b.get("value", ""), font=vf, fill=col, anchor="ma", stroke_width=3, stroke_fill=(0, 0, 0))
    y += int(vf.size * 1.12)
    if b.get("sub"):
        d.text((cx, y), b["sub"], font=sf_, fill=(190, 190, 190), anchor="ma")
    if b.get("tilt"):
        lay = lay.rotate(b["tilt"], resample=Image.BICUBIC, expand=True)
    return lay


def _thumb_arrow(size, a):
    """큰 추세 화살표(경제해적단 환율 폭락 빨간 화살표). from/to는 0~1 비율 좌표."""
    import math
    W_, H_ = size
    x0, y0 = a["from"][0] * W_, a["from"][1] * H_
    x1, y1 = a["to"][0] * W_, a["to"][1] * H_
    ang = math.atan2(y1 - y0, x1 - x0)
    wd = a.get("width", 46)
    head = wd * 2.3
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    bx, by = x1 - ux * head, y1 - uy * head
    poly = [(x0 + px * wd / 2, y0 + py * wd / 2), (bx + px * wd / 2, by + py * wd / 2), (bx + px * wd * 1.25, by + py * wd * 1.25),
            (x1, y1), (bx - px * wd * 1.25, by - py * wd * 1.25), (bx - px * wd / 2, by - py * wd / 2), (x0 - px * wd / 2, y0 - py * wd / 2)]
    col = TH_COLS.get(a.get("color", "red"), (255, 56, 48))
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    sh = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x + 8, y + 10) for x, y in poly], fill=(0, 0, 0, 200))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(lay)
    d.polygon(poly, fill=col + (255,), outline=(255, 255, 255, 255), width=6)
    return lay


def make_thumb_v3(meta, img_dir, out):
    """경제해적단 썸네일 분석(10/29, 상위 16 vs 하위 16) 반영.
    상위: 어둡고 진한 영화풍 그림이 '이야기'를 보여 주고(그림 속 숫자 팻말·라벨), 아래 1/3에 큰 글자 2줄
    (1줄 흰색 설정 → 2줄 더 크게 노랑/빨강 결론), 구체 숫자·vs·'이것', 채널 로고 없음, 날짜 등은 글자 위 작은 빨간 라벨.
    하위: 밝은 낮 배경 + 해적 마스코트(10월 이후) + 막연한 문구. 마스코트는 쓰지 않는다(사용자).
    품질(10/29 2차): Black Han Sans, 흐린 그림자+두꺼운 테두리, 색 보정·비네트·선명도, 팻말 그림자."""
    th = meta.get("thumbnail", {})
    tw, thh = 1280, 720
    p = th.get("image_path")
    if not p and th.get("art_prompt"):
        p = os.path.join(img_dir, "thumb_art_" + hashlib.md5(th["art_prompt"].encode("utf-8")).hexdigest()[:12] + ".png")
        if not os.path.exists(p):
            if th.get("style") == "v7":  # 11/16: 실사 진행자 얼굴(화면 1/3) + 장면 하나 + 글자 2줄(라벨·칩 없음)
                p = gen_art(THUMB_STYLE_V7.format(p=th["art_prompt"]), p, model=THUMB_MODEL, raw=True)
            elif th.get("style") == "v6":  # 11/8: 숫자 전광판·화살표를 그림 안에 그려 넣는다(덧붙인 상자는 조잡하다는 사용자 의견)
                p = gen_art(THUMB_STYLE.format(p=th["art_prompt"]), p, model=THUMB_MODEL, raw=True)
            else:
                p = gen_art(th["art_prompt"], p)
    if not p:
        p = get_image("thumb", th.get("image_prompt"), img_dir)
    if p:
        im = Image.open(p).convert("RGB")
        s = max(tw / im.width, thh / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        im = im.crop(((im.width - tw) // 2, (im.height - thh) // 2, (im.width - tw) // 2 + tw, (im.height - thh) // 2 + thh))
        if th.get("shift_up"):  # v6: 그림을 위로 올려 숫자판·얼굴이 아래 2줄 글자에 가리지 않게(빈 아래는 어둡게)
            sh_px = int(thh * th["shift_up"])
            canvas = Image.new("RGB", (tw, thh), (8, 10, 16))
            canvas.paste(im.crop((0, sh_px, tw, thh)), (0, 0))
            im = canvas
        if th.get("soft"):  # 12/5 사장님 "영상 속 그림이 썸네일보다 퀄리티 좋아 보인다": 영상 장면 그림을 그대로(과한 채도·대비·선명도 없이)
            im = ImageEnhance.Brightness(im).enhance(th.get("brightness", 1.0))
        else:
            im = ImageEnhance.Brightness(im).enhance(th.get("brightness", 1.12))
            im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.3)).enhance(1.12)
            im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    else:
        im = gfx.vertical_gradient(tw, thh, gfx.BG_TOP, gfx.BG_BOTTOM)
    # 비네트(가장자리) + 글자 자리(아래쪽)만 짙게 — 전체를 어둡게 하지 않는다
    ys = np.arange(thh, dtype=np.float32)[:, None] / thh
    xs = np.arange(tw, dtype=np.float32)[None, :] / tw
    vig = np.clip(((xs - 0.5) ** 2 * 1.6 + (ys - 0.45) ** 2 * 1.2) * 1.1, 0, 0.45)
    bottom = np.clip((ys - 0.40) / 0.60, 0, 1) ** 1.3 * 0.92
    if th.get("style") in ("v6", "v7"):  # 그림을 살린다: 아래쪽만 살짝
        bottom = np.clip((ys - 0.55) / 0.45, 0, 1) ** 1.5 * 0.75
        vig = vig * 0.6
    shade = np.clip(np.maximum(vig, bottom), 0, 0.95)
    im = Image.composite(Image.new("RGB", (tw, thh), (0, 0, 0)), im, Image.fromarray((shade * 255).astype(np.uint8)))
    im = im.convert("RGBA")
    cols = {"green": (34, 170, 84), "red": (225, 35, 35), "yellow": (245, 190, 0), "navy": (18, 36, 84), "dark": (16, 20, 30)}
    for a in th.get("arrows", []):  # v6: 큰 추세 화살표
        im = Image.alpha_composite(im, _thumb_arrow(im.size, a))
    for b in th.get("boards", []):  # v6: 그림 속 전광판(작은 제목 + 큰 숫자)
        bl = _thumb_board(b)
        bx, by = int(b["x"] * tw - bl.width / 2), int(b["y"] * thh - bl.height / 2)
        im.alpha_composite(bl, (max(-40, min(tw - bl.width + 40, bx)), max(-40, by)))
    for t in th.get("tags", []):  # 그림 속 팻말(벤치마크의 환율 전광판·숫자 라벨 역할)
        tf = tfont(t.get("size", 52))
        tmp = ImageDraw.Draw(im)
        x, y = int(t["x"] * tw), int(t["y"] * thh)
        w = tmp.textlength(t["text"], font=tf) + 48
        h = tf.size + 30
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([x - w / 2 + 6, y + 8, x + w / 2 + 6, y + h + 8], radius=16, fill=(0, 0, 0, 200))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([x - w / 2, y, x + w / 2, y + h], radius=16, fill=cols.get(t.get("color", "red"), cols["red"]), outline=(255, 255, 255), width=5)
        d.text((x, y + h / 2 + 2), t["text"], font=tf, fill=(255, 255, 255), anchor="mm")
    d = ImageDraw.Draw(im)
    lines = th.get("lines", [meta.get("youtube_title", "")[:14]])
    v6 = th.get("style") in ("v6", "v7")
    scale = th.get("line_scale", ([0.9, 1.0] if v6 else [0.72, 1.0]) if len(lines) == 2 else [1.0] * len(lines))
    fonts = [tfit(d, plain6(ln) if v6 else ln, tw - (56 if v6 else 96), int((196 if v6 else 176) * sc)) for ln, sc in zip(lines, scale)]
    gap = 4
    y = thh - 40 - sum(f.size + gap for f in fonts)
    if th.get("badge"):
        bf = tfont(46)
        bw = d.textlength(th["badge"], font=bf) + 44
        d.rounded_rectangle([46, y - 74, 46 + bw, y - 12], radius=8, fill=(226, 30, 30), outline=(255, 255, 255), width=3)
        d.text((46 + bw / 2, y - 43), th["badge"], font=bf, fill=(255, 255, 255), anchor="mm")
    hi, warn = th.get("hi", (255, 222, 0)), th.get("warn", (255, 56, 48))
    if th.get("style") in ("v6", "v7"):  # 11/8 경제해적단 카피: 가로를 꽉 채우는 2줄, {노랑}[빨강]<초록> 3~4색, 가운데 정렬
        for ln, f in zip(lines, fonts):
            x = (tw - d.textlength(plain6(ln), font=f)) / 2
            im = Image.alpha_composite(im, _rich6(im.size, (x + 6, y + 10), ln, f, 24, shadow=True).filter(ImageFilter.GaussianBlur(10)))
            im = Image.alpha_composite(im, _rich6(im.size, (x, y), ln, f, 14, cols=th.get("cols")))
            y += f.size + gap
        lines = []
    for ln, f in zip(lines, fonts):
        # 1) 넓게 흐린 검은 그림자(글자를 배경에서 띄움) 2) 두꺼운 검은 테두리 3) 본 글자
        sh = _rich_layer(im.size, (48 + 6, y + 9), ln, f, ((0, 0, 0, 255), (0, 0, 0, 255), (0, 0, 0, 255)), 22, (0, 0, 0, 255))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(9)))
        im = Image.alpha_composite(im, _rich_layer(im.size, (48, y), ln, f, ((255, 255, 255, 255), hi + (255,), warn + (255,)), 13, (0, 0, 0, 255)))
        y += f.size + gap
    d = ImageDraw.Draw(im)
    if th.get("logo"):
        lf = gfx.font(30)
        lw = d.textlength(BRAND, font=lf) + 36
        d.rounded_rectangle([tw - lw - 26, 26, tw - 26, 26 + 52], radius=26, fill=(10, 14, 22), outline=GOLD, width=3)
        d.text((tw - lw - 8, 33), BRAND, font=lf, fill=GOLD)
    im.convert("RGB").save(out)


def make_thumb_v8(meta, img_dir, out):
    """12/5 사장님: 영상 속 장면 그림이 더 좋아 보인다 + 100만 유튜버(김작가TV·월급쟁이부자들TV·슈카월드) 글자 카피.
    그림 = 장면 프롬프트(scene_prompt)로 이미 만든 art 파일(새 그림 비용 없음), 과한 보정 없음.
    글자 = 아래 2줄 가로 꽉, 굵은 검은 테두리(흐린 그림자 없음), 1줄 흰색·2줄 노랑({…}만 노랑으로도 가능), 작은 빨간 라벨."""
    th = meta.get("thumbnail", {})
    tw, thh = 1280, 720
    p = th.get("image_path") or os.path.join(img_dir, "art_" + hashlib.md5(th["scene_prompt"].encode("utf-8")).hexdigest()[:12] + ".png")
    im = Image.open(p).convert("RGB")
    s = max(tw / im.width, thh / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    im = im.crop(((im.width - tw) // 2, (im.height - thh) // 2, (im.width - tw) // 2 + tw, (im.height - thh) // 2 + thh))
    ys = np.arange(thh, dtype=np.float32)[:, None] / thh
    shade = np.broadcast_to(np.clip((ys - 0.42) / 0.58, 0, 1) ** 1.2 * 0.85, (thh, tw))
    im = Image.composite(Image.new("RGB", (tw, thh), (0, 0, 0)), im, Image.fromarray((shade * 255).astype(np.uint8))).convert("RGBA")
    YELLOW, WHITE_, BLK = (255, 228, 0), (255, 255, 255), (0, 0, 0)
    d = ImageDraw.Draw(im)
    l1, l2 = th["lines"]

    def segs(line, default):
        out_, col, buf = [], default, ""
        for ch in line:
            if ch in "{[":
                if buf:
                    out_.append((buf, col))
                buf, col = "", (YELLOW if ch == "{" else (235, 40, 40))
            elif ch in "}]":
                if buf:
                    out_.append((buf, col))
                buf, col = "", default
            else:
                buf += ch
        if buf:
            out_.append((buf, col))
        return out_

    def fitf(text, maxw, start):
        sz = start
        while sz > 40 and d.textlength(text, font=tfont(sz)) > maxw:
            sz -= 2
        return tfont(sz)

    if th.get("layout") == "split":  # 12/26 롱폼 23: 왼쪽 글자 | 가운데 그림(신호등) | 오른쪽 글자, 아래 한 줄
        col, f = 500, None
        f = fitf(max((plain(l1), plain(l2)), key=lambda s: d.textlength(s, font=tfont(100))), col, 190)
        y = th.get("text_y", 300)
        for line, cx, default in ((l1, 20 + col / 2, WHITE_), (l2, tw - 20 - col / 2, YELLOW)):
            x0 = cx - d.textlength(plain(line), font=f) / 2
            for fill, sw in ((BLK, 14), (None, 10)):
                x = x0
                for t, c in segs(line, default):
                    d.text((x, y), t, font=f, fill=fill or c, stroke_width=sw, stroke_fill=BLK)
                    x += d.textlength(t, font=f)
        if th.get("tag"):
            lf = fitf(th["tag"], tw - 260, 92)
            w = d.textlength(th["tag"], font=lf)
            d.rounded_rectangle([(tw - w) / 2 - 40, thh - 150, (tw + w) / 2 + 40, thh - 28], radius=16, fill=(235, 40, 40))
            d.text((tw / 2, thh - 89), th["tag"], font=lf, fill=WHITE_, anchor="mm")
        im.convert("RGB").save(out)
        return

    f2 = fitf(plain(l2), tw - 70, 190)
    f1 = fitf(plain(l1), tw - 160, int(f2.size * 0.8))
    y2 = thh - 34 - f2.size
    y1 = y2 - f1.size - 6
    if th.get("tag"):
        lf = tfont(40)
        w = d.textlength(th["tag"], font=lf) + 36
        x = (tw - w) / 2
        d.rounded_rectangle([x, y1 - 74, x + w, y1 - 16], radius=8, fill=(235, 40, 40))
        d.text((x + 18, y1 - 66), th["tag"], font=lf, fill=WHITE_)
    for line, f, default, stroke in ((l1, f1, WHITE_, 9), (l2, f2, th.get("line2_color") == "white" and WHITE_ or YELLOW, 10)):
        x0 = (tw - d.textlength(plain(line), font=f)) / 2
        for pass_ in (0, 1):
            x = x0
            for t, c in segs(line, default):
                if pass_ == 0:
                    d.text((x, y1 if line is l1 else y2), t, font=f, fill=BLK, stroke_width=stroke + 4, stroke_fill=BLK)
                else:
                    d.text((x, y1 if line is l1 else y2), t, font=f, fill=c, stroke_width=stroke, stroke_fill=BLK)
                x += d.textlength(t, font=f)
    im.convert("RGB").save(out)


def make_thumb(meta, img_dir, out):
    if meta.get("thumbnail", {}).get("style") == "v8":
        return make_thumb_v8(meta, img_dir, out)
    # 11/21: script_version이 "v3"로 시작하지 않아도 v6·v7 썸네일이면 새 방식(11 초안이 "v1 ..."이라 그림 없는 옛 썸네일이 나왔음)
    if str(meta.get("script_version", "")).startswith("v3") or meta.get("thumbnail", {}).get("style") in ("v6", "v7"):
        return make_thumb_v3(meta, img_dir, out)
    th = meta.get("thumbnail", {})
    tw, thh = 1280, 720
    p = get_image("thumb", th.get("image_prompt"), img_dir)
    if p:
        im = Image.open(p).convert("RGB")
        s = max(tw / im.width, thh / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        im = ImageEnhance.Brightness(im.crop(((im.width - tw) // 2, (im.height - thh) // 2, (im.width - tw) // 2 + tw, (im.height - thh) // 2 + thh))).enhance(0.5)
    else:
        im = gfx.vertical_gradient(tw, thh, gfx.BG_TOP, gfx.BG_BOTTOM)
    d = ImageDraw.Draw(im)
    lines = th.get("lines", [meta.get("youtube_title", "")[:14]])
    f = fit(d, lines, tw - 90, 132, 70)
    y = thh - 70 - len(lines) * (f.size + 18)
    for ln in lines:
        draw_rich(d, (48, y), ln, f, (255, 255, 255), hi=(255, 214, 0), warn=(255, 70, 70), stroke=10, stroke_fill=(0, 0, 0))
        y += f.size + 18
    if th.get("badge"):
        bf = gfx.font(52)
        bw = d.textlength(th["badge"], font=bf) + 56
        d.rounded_rectangle([40, 36, 40 + bw, 36 + 86], radius=18, fill=(226, 36, 36))
        d.text((68, 46), th["badge"], font=bf, fill=(255, 255, 255))
    lf = gfx.font(34)
    lw = d.textlength(BRAND, font=lf) + 40
    d.rounded_rectangle([tw - lw - 30, 36, tw - 30, 36 + 58], radius=29, fill=(10, 14, 22), outline=GOLD, width=3)
    d.text((tw - lw - 10, 44), BRAND, font=lf, fill=GOLD)
    im.save(out)


def validate(meta):
    chs = meta.get("chapters") or []
    if len(chs) < 3:
        raise ValueError("chapters는 3개 이상(유튜브 챕터 조건)")
    for ci, ch in enumerate(chs):
        if not ch.get("title") or not ch.get("scenes"):
            raise ValueError(f"chapter {ci}: title/scenes 누락")
        for si, sc in enumerate(ch["scenes"]):
            where = f"chapter {ci} scene {si}"
            if sc.get("kind") not in KINDS:
                raise ValueError(f"{where}: kind는 {KINDS} 중 하나 ({sc.get('kind')})")
            if not str(sc.get("voice", "")).strip():
                raise ValueError(f"{where}: voice 누락")
            need = {"art": ["image_prompt"], "title": ["title"], "cards": ["cards"], "number": ["amount"], "checklist": ["items"],
                    "compare": ["left", "right"], "timeline": ["points"], "photo": ["caption"], "quote": ["text"], "signal": ["lamps"],
                    "quiz": ["question", "options"], "blocks": ["total", "on", "on_label", "off_label"], "form": ["rows"]}[sc["kind"]]
            for k in need:
                if k not in sc:
                    raise ValueError(f"{where}: {k} 누락")


DISCLAIMER = ("⚠️ 유의사항\n이 영상은 정보 제공을 목적으로 하며 세무·법률 자문이 아닙니다. 세법과 제도는 바뀔 수 있고 개인 상황에 따라 "
              "적용이 달라지니, 실제 거래·신고 전에는 세무서·세무사·관할 시군구청에 꼭 확인하세요. 영상 속 금액은 이해를 돕기 위한 예시입니다.")
SIGNATURE = "도장은 천천히, 팩트는 먼저 🔴 도장찍기전에 — 부동산 세금, 아는 만큼 아낍니다"
BASE_HASHTAGS = ["#도장찍기전에", "#부동산", "#부동산세금", "#재테크"]
# 11/8 사용자 "부동산만 하지 말고 경제해적단형처럼 주식 돈 부자 관련 영상" — meta "field": "money"면 아래를 쓴다
MONEY_DISCLAIMER = ("⚠️ 유의사항\n이 영상은 정보 제공·교육 목적이며 특정 종목·상품의 매수·매도 권유가 아닙니다. 투자 판단과 손실 책임은 "
                    "본인에게 있고, 과거 수익률이 미래 수익을 보장하지 않습니다. 영상 속 수치는 기준일 시점 자료이며 이후 달라질 수 있습니다.")
MONEY_SIGNATURE = "도장은 천천히, 팩트는 먼저 🔴 도장찍기전에 — 내 돈 지키는 경제 공부"
MONEY_HASHTAGS = ["#도장찍기전에", "#재테크", "#주식", "#경제공부"]


def build_upload(meta, out_dir):
    """벤치마크(경제해적단·머니클래스·집구석·부자의 경제학, 10/29 분석) 공통 형식으로 업로드 정보를 만든다.
    설명 순서: 훅 2~3줄 → 📌 다루는 내용 → ⏱ 타임라인(챕터) → [기준일] → 출처 → ⚠️ 유의사항 → 댓글 질문·구독 → 서명 → 해시태그 15~25개.
    태그 30~40개, 카테고리 27(교육), 한국어 지정, 공개는 평일 저녁 19~20시(벤치마크 업로드 시각 최빈값)."""
    up = meta.get("upload", {})
    chapters_p = os.path.join(out_dir, "chapters.txt")
    chapters = open(chapters_p, encoding="utf-8").read().strip() if os.path.exists(chapters_p) else ""
    v3 = str(meta.get("script_version", "")).startswith("v3")
    parts = [up.get("hook", "").strip()]
    if up.get("covers"):
        head = "" if v3 else "📌 이번 영상에서 다루는 내용\n"  # v3: 경제해적단처럼 머리말 없이 ▶ 목록 자체를 떡밥으로
        parts.append(head + "\n".join(f"▶ {c}" for c in up["covers"]))
    if chapters:
        parts.append("⏱ 타임라인\n" + chapters)
    if up.get("as_of"):
        parts.append(f"[{up['as_of']} 기준으로 제작된 영상입니다]")
    if up.get("sources"):
        parts.append("📚 출처\n" + "\n".join(f"· {x}" for x in up["sources"]))
    money = meta.get("field") == "money"
    parts.append(up.get("disclaimer") or (MONEY_DISCLAIMER if money else DISCLAIMER))
    if up.get("comment_question"):
        parts.append(f"💬 {up['comment_question']}\n댓글로 남겨 주시면 하나하나 읽어 보겠습니다." if v3 else
                     f"💬 {up['comment_question']}\n댓글로 남겨 주시면 다음 영상 주제에 반영할게요.")
    parts.append("👍 도움이 되셨다면 좋아요, 🔔 구독과 알림 설정 부탁드려요.\n" + (MONEY_SIGNATURE if money else SIGNATURE))
    tags_h = list(dict.fromkeys(up.get("hashtags", []) + (MONEY_HASHTAGS if money else BASE_HASHTAGS)))[:25]
    parts.append(" ".join(tags_h))
    if v3:  # 경제해적단 설명란: 덩어리 사이를 ━━━ 줄로 나눈다
        sep = "\n\n━━━\n\n"
        cq = [p for p in parts if p.startswith("💬")]
        if up.get("next"):  # 경제해적단 "다음 항해는 ~입니다" — 다음 영상 예고
            cq.append(f"🔔 다음 영상은 '{up['next']}'입니다. 놓치지 않으시려면 구독과 알림 설정 부탁드립니다.")
        groups = [parts[0], parts[1] if up.get("covers") else "", "⏱ 타임라인\n" + chapters if chapters else "",
                  "\n\n".join(p for p in parts if p.startswith(("[", "📚", "⚠️"))),
                  "\n\n".join(cq + [parts[-2]]), parts[-1]]
        desc = sep.join(g for g in groups if g)
    else:
        desc = "\n\n".join(x for x in parts if x)
    if len(desc) > 4900:  # 유튜브 설명 한도 5,000자
        desc = desc[:4900]
    tags = list(dict.fromkeys(up.get("tags", meta.get("tags", []))))
    while len(",".join(tags)) > 480 and tags:  # 유튜브 태그 합계 500자 한도
        tags.pop()
    info = {"title": up.get("title", meta.get("youtube_title", ""))[:100], "description": desc, "tags": tags,
            "category": "27", "language": "ko", "privacy": meta.get("privacy", "private"),
            "publish_slot": up.get("publish_slot", "평일 19:00~20:00 KST"), "thumbnail": os.path.join(out_dir, "thumb.png"),
            "synthetic": True}
    with open(os.path.join(out_dir, "upload.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "description.txt"), "w", encoding="utf-8") as f:
        f.write(info["title"] + "\n\n" + desc + "\n\n[태그] " + ", ".join(tags) + "\n")
    return info


def fmt_chapter(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def set_theme(meta):
    global DARK
    DARK = meta.get("card_theme") == "dark"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--fresh-voice", action="store_true")
    ap.add_argument("--jobs", type=int, default=3, help="동시에 만들 장면 수")
    ap.add_argument("--reuse-scenes", action="store_true", help="저장된 장면 영상을 쓰고 자막·소리만 다시 입힌다. 화면을 바꾼 장면은 _work/scene_NNN.mp4를 지우면 그것만 새로 만든다")
    ap.add_argument("--only-thumb", action="store_true")
    ap.add_argument("--only-srt", action="store_true", help="렌더 없이 저장된 음성 타이밍으로 captions.srt만 만든다")
    ap.add_argument("--only-upload-meta", action="store_true", help="렌더 없이 upload.json·description.txt만 다시 만든다(chapters.txt 필요)")
    args = ap.parse_args()
    with open(args.meta, encoding="utf-8") as f:
        meta = json.load(f)
    validate(meta)
    set_theme(meta)
    rate = meta.get("rate", "+10%")
    out_dir = args.out_dir
    work = os.path.join(out_dir, "_work")
    img_dir = os.path.join(work, "images")
    frames_dir = os.path.join(out_dir, "frames")
    for p in (work, img_dir, frames_dir):
        os.makedirs(p, exist_ok=True)
    if args.only_upload_meta:
        print(build_upload(meta, out_dir)["description"])
        return
    if not args.only_srt:
        make_thumb(meta, img_dir, os.path.join(out_dir, "thumb.png"))
        if meta.get("thumbnail_b"):  # 10/31: 비교용 B안(밝은 전·후 이야기형) — 사용자가 골라서 thumb.png로 바꿔 올린다
            make_thumb(dict(meta, thumbnail=meta["thumbnail_b"]), img_dir, os.path.join(out_dir, "thumb_b.png"))
    if args.only_thumb:
        print("thumb only")
        return

    # 1) 장별 음성 → 이어 붙이기
    t0 = time.time()
    voices, all_words, chapter_starts, scene_spans, ticks = [], [], [], [], []
    cursor, sr = 0.0, None
    for ci, ch in enumerate(meta["chapters"]):
        wav, words = chapter_voice(ci, ch, work, rate, args.fresh_voice, meta.get("voice_style", "M3"), fetch=False)
        y, sr_ = sf.read(wav, dtype="float32")
        if y.ndim > 1:
            y = y.mean(axis=1)
        sr = sr or sr_
        counts = [len(s["voice"].strip().split(" ")) for s in ch["scenes"]]
        if sum(counts) != len(words):
            raise RuntimeError(f"chapter {ci} 음성 단어 수 불일치: 대본 {sum(counts)} vs 타이밍 {len(words)}")
        # 장면별 "pause"(초): 그 장면을 다 읽은 뒤 무음을 넣는다(퀴즈 생각할 시간). 뒤 단어 시각도 같이 민다.
        w_i, words = 0, [list(w) for w in words]
        for c, sc_ in zip(counts, ch["scenes"]):
            w_i += c
            pz = float(sc_.get("pause", 0))
            if pz <= 0:
                continue
            at = words[w_i][0] if w_i < len(words) else len(y) / sr
            i_at = min(int(at * sr), len(y))
            y = np.concatenate([y[:i_at], np.zeros(int(pz * sr), dtype=y.dtype), y[i_at:]])
            for w in words[w_i:]:
                w[0] += pz
                w[1] += pz
            ticks += [cursor + at + pz * n_ / 3 for n_ in range(3)]
        words = [tuple(w) for w in words]
        dur = len(y) / sr + CHAPTER_GAP
        chapter_starts.append(cursor)
        idx = 0
        starts = []
        for c in counts:
            starts.append(cursor + (words[idx][0] if idx else 0.0))
            idx += c
        ends = starts[1:] + [cursor + dur]
        scene_spans += list(zip(starts, ends))
        all_words += [(s + cursor, e + cursor, w) for s, e, w in words]
        voices.append(np.concatenate([y, np.zeros(int(CHAPTER_GAP * sr), dtype=np.float32)]))
        cursor += dur
    voice = np.concatenate(voices)
    total = len(voice) / sr
    scene_spans = [(round(s * FPS) / FPS, round(e * FPS) / FPS) for s, e in scene_spans]
    print(f"voice {total:.1f}s ({time.time() - t0:.0f}s)", flush=True)
    n_srt = write_srt(all_words, os.path.join(out_dir, "captions.srt"))
    if args.only_srt:
        print(f"captions.srt {n_srt}개")
        return

    # 2) 장면 렌더
    # 12/26: 장면끼리는 서로 의존하지 않아 --jobs개씩 동시에 만든다(그림 고르기는 순서대로 먼저 끝낸다). 붙이는 순서는 그대로.
    jobs, report, k, used_imgs = [], [], 0, []

    def do_art(k, ci, sc, img, s, e, title, en):
        mine = find_clip(sc.get("clip"))
        if mine:
            print(f"  직접 찍은 화면 사용: {os.path.basename(mine)}", flush=True)
            clip, final = render_clip(work, k, sc, mine, max(e - s, 0.4), title, en)
        else:
            clip, final = render_art(work, k, sc, img, max(e - s, 0.4), title, en)
        final.save(os.path.join(frames_dir, f"{k:03d}_art.png"))
        print(f"scene {k:>3} ch{ci} art       {s:6.1f}-{e:6.1f}s", flush=True)
        return clip

    def do_scene(k, ci, sc, sctx, img, s, e):
        clip, final = render_scene(work, k, sc, sctx, img, max(e - s, 0.4))
        final.save(os.path.join(frames_dir, f"{k:03d}_{sc['kind']}.png"))
        print(f"scene {k:>3} ch{ci} {sc['kind']:<9} {s:6.1f}-{e:6.1f}s", flush=True)
        return clip

    for ci, ch in enumerate(meta["chapters"]):
        ctx = {"tag": ch.get("tag", ch["title"]), "source": ch.get("source", "")}
        cur_title, cur_en = ch.get("art_title", ""), ch.get("art_en", "")
        for si, sc in enumerate(ch["scenes"]):
            s, e = scene_spans[k]
            if sc["kind"] == "art":
                if "title" in sc:  # 제목은 바뀔 때만 적고, 없으면 앞 장면 제목을 이어받는다
                    cur_title, cur_en = sc["title"], sc.get("en", "")
                p = os.path.join(img_dir, "art_" + hashlib.md5(sc["image_prompt"].encode("utf-8")).hexdigest()[:12] + ".png")  # 문구 기준 캐시(장면 순서가 바뀌어도 그림 유지)
                img = p if os.path.exists(p) else gen_art(sc["image_prompt"], p)
                if img:
                    used_imgs.append(img)
                elif used_imgs:  # 그날 한도(429) 등으로 실패하면 앞에서 쓴 그림을 돌려 쓴다(빈 배경보다 낫다)
                    img = used_imgs[-(1 + k % min(len(used_imgs), 7))]
                    print(f"  앞 그림 재사용: {os.path.basename(img)}", flush=True)
                jobs.append((do_art, (k, ci, sc, img, s, e, cur_title, cur_en)))
                report.append({"i": k, "chapter": ci, "kind": "art", "start": round(s, 2), "end": round(e, 2), "image": bool(img)})
                k += 1
                continue
            img = get_image(f"c{ci:02d}s{si:02d}", sc.get("image_prompt"), img_dir) if sc["kind"] == "photo" else None
            sctx = {**ctx, "source": sc.get("source", ctx["source"])}
            jobs.append((do_scene, (k, ci, sc, sctx, img, s, e)))
            report.append({"i": k, "chapter": ci, "kind": sc["kind"], "start": round(s, 2), "end": round(e, 2),
                           "image": bool(img) if sc["kind"] == "photo" else None})
            k += 1
    clips = [os.path.join(work, f"scene_{i:03d}.mp4") for i in range(len(jobs))]
    todo = list(range(len(jobs)))
    if args.reuse_scenes:  # 자막·소리만 바꾸거나 몇 장면만 다시 만들 때(12/27): 지운 장면만 새로 만들고, 길이가 대본과 다르면 멈춘다
        todo = [i for i in todo if not os.path.exists(clips[i])]
        for c, r in zip(clips, report):
            if os.path.exists(c) and abs(base.get_duration(c) - (r["end"] - r["start"])) > 0.06:
                raise RuntimeError(f"저장된 장면이 대본과 다릅니다: {os.path.basename(c)} — --reuse-scenes 없이 다시 렌더하세요")
    with ThreadPoolExecutor(max(args.jobs, 1)) as ex:
        for i, c in zip(todo, ex.map(lambda i: jobs[i][0](*jobs[i][1]), todo)):
            clips[i] = c

    lst = os.path.join(work, "concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for c in clips:
            f.write(f"file '{os.path.basename(c)}'\n")
    video = os.path.join(work, "video_only.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

    # 3) 소리·자막 합치기
    mixed = os.path.join(work, "mixed.wav")
    mix(voice, sr, [s for s, _ in scene_spans], chapter_starts, mixed, ticks, meta.get("sfx", True))
    ass = os.path.join(work, "subs.ass")
    n_subs = write_subs(all_words, ass)
    ass_esc = ass.replace("\\", "/").replace(":", "\\:")
    out = os.path.join(out_dir, "long.mp4")
    run(["ffmpeg", "-y", "-i", video, "-i", mixed, "-vf", f"ass='{ass_esc}'", "-map", "0:v", "-map", "1:a", "-af", level_filter(mixed), "-ar", "48000",
         *ENC, "-c:a", "aac", "-b:a", "192k", "-shortest", out])

    chapters = "\n".join(f"{fmt_chapter(s)} {ch['title']}" for s, ch in zip(chapter_starts, meta["chapters"]))
    with open(os.path.join(out_dir, "chapters.txt"), "w", encoding="utf-8") as f:
        f.write(chapters + "\n")
    with open(os.path.join(out_dir, "long_report.json"), "w", encoding="utf-8") as f:
        json.dump({"duration": round(total, 2), "chars": sum(len(s["voice"]) for ch in meta["chapters"] for s in ch["scenes"]),
                   "subtitles": n_subs, "chapters": chapters.split("\n"), "scenes": report}, f, ensure_ascii=False, indent=1)
    build_upload(meta, out_dir)
    print(f"done: {out} ({base.get_duration(out):.1f}s, {time.time() - t0:.0f}s)\n{chapters}", flush=True)


if __name__ == "__main__":
    main()
