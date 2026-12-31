"""이야기형 쇼츠(2026-12-31 견본): 종이 한 장이 주인공. 실제 판결문 화면이 한 번 나온다. 업로드는 하지 않는다.
  python scripts/make_story_short.py --meta input/story/01_*/meta.json --out-dir <폴더>
장면 종류: hook·photo·write·tug·quiz·verdict·ruling·check·next. 읽는 말과 자막이 다르면 meta "say"에 적는다.
글자가 안전 영역(왼쪽 60, 오른쪽 1010, 아래 1560)을 넘으면 멈춘다."""
import argparse, json, math, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if (sys.stdout.encoding or "").lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
BG, INK, SUB, RED, WHITE, PAPER = (236, 228, 212), (30, 28, 30), (118, 108, 94), (206, 40, 36), (255, 255, 255), (253, 250, 242)
GOLD = (255, 209, 72)
SPOT = (770, 1010)  # 도장 자리(화면 좌표)
CAP_Y = 1395


@lru_cache(None)
def font(size, weight=900):
    f = ImageFont.truetype(os.path.join(BASE, "assets", "fonts", "NotoSansKR-VF.ttf"), size); f.set_variation_by_axes([weight]); return f


@lru_cache(None)
def brush(size):
    return ImageFont.truetype("C:/Windows/Fonts/batang.ttc", size, index=2)


def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3


def txt(d, xy, s, f, fill, anchor="mm", safe=True):
    b = d.textbbox(xy, s, font=f, anchor=anchor)
    if safe and (b[0] < 56 or b[2] > 1014 or b[3] > 1560):
        raise ValueError(f"글자가 안전 영역을 넘침: {s} {b}")
    d.text(xy, s, font=f, fill=fill, anchor=anchor); return b


@lru_cache(None)
def desk():
    im = Image.new("RGB", (W, H), BG); y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    v = 1 - 0.16 * np.clip(x ** 2 + y ** 2, 0, 1.6); n = np.random.default_rng(2).normal(0, 1.6, (H, W, 1))
    return Image.fromarray(np.clip(np.asarray(im) * v[..., None] + n, 0, 255).astype("uint8"))


@lru_cache(None)
def paper(js, written=1.0, stamp=False):
    """종이 한 장. written 0~1 = 글이 써진 정도"""
    p = json.loads(js); im = desk().copy(); box = (120, 330, 960, 1150)
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rectangle((box[0] + 8, box[1] + 18, box[2] + 8, box[3] + 18), fill=110)
    im.paste((70, 56, 40), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im); d.rectangle(box, fill=PAPER)
    for y in range(600, 960, 110): d.line((190, y, 890, y), fill=(226, 216, 198), width=2)
    d.text((540, 430), p["title"], font=brush(84), fill=INK, anchor="mm")
    n = len(p["lines"])
    for i, ln in enumerate(p["lines"]):
        k = min(max(written * n - i, 0), 1)
        if k <= 0: continue
        w = d.textlength(ln, font=brush(76)); lay = Image.new("L", (W, H), 0); ImageDraw.Draw(lay).text((200, 588 + i * 110), ln, font=brush(76), fill=255, anchor="ls")
        cut = Image.new("L", (W, H), 0); ImageDraw.Draw(cut).rectangle((0, 0, 200 + w * k, H), fill=255); im.paste(INK, (0, 0), Image.composite(lay, Image.new("L", (W, H), 0), cut))
    if written >= 1: d.text((SPOT[0] - 90, SPOT[1]), p["name"], font=brush(56), fill=INK, anchor="rm")
    if stamp:
        s = seal("인", 128); im.paste(s, (SPOT[0] - s.width // 2, SPOT[1] - s.height // 2), s)
    d.text((540, 1118), p["note"], font=font(24, 500), fill=(150, 140, 124), anchor="mm")
    return im


@lru_cache(None)
def padded(js):  # 종이를 작게 보일 때 바탕이 모자라지 않게 가장자리를 늘린다
    return Image.fromarray(np.pad(np.asarray(paper(js)), ((400, 400), (400, 400), (0, 0)), mode="edge"))


@lru_cache(None)
def seal(s, size, square=False):
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = size // 7
    (d.rounded_rectangle if square else d.ellipse)((w, w, size * 2 - w, size * 2 - w), **({"radius": size // 6} if square else {}), outline=RED + (255,), width=w)
    fs = int(size * (1.0 if len(s) == 1 else 0.78)); d.text((size, size), s, font=font(fs), fill=RED + (255,), anchor="mm")
    a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * np.clip(np.random.default_rng(7).normal(0.95, 0.10, a.shape[:2]), 0.55, 1)).astype("uint8")
    return Image.fromarray(a).resize((size, size), Image.LANCZOS)


def dashed(d, c, r, col, width, phase=0):
    for i in range(16):
        a = i * 22.5 + phase; d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), a, a + 13, fill=col, width=width)


def zoom(im, c, z):
    w, h = W / z, H / z; x = min(max(c[0] - w / 2, 0), W - w); y = min(max(c[1] - h * 0.42, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h)), (lambda q: ((q[0] - x) * z, (q[1] - y) * z))


@lru_cache(None)
def photo(path):
    im = Image.open(path).convert("RGB"); a = np.asarray(im); rows = np.where(a.mean(axis=(1, 2)) > 6)[0]; im = im.crop((0, 0, im.width, rows[-1] + 1))
    k = max(W / im.width, H / im.height) * 1.12; im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    g = Image.new("L", (1, H)); g.putdata([int(150 * max(0, (y - 900) / 1020)) for y in range(H)]); return im, g.resize((W, H))


def frame(sc, m, t, dur, folder):
    k, js = sc["kind"], json.dumps(m["paper"], ensure_ascii=False)
    if k == "hook":
        p = ease((t - 0.8) / 1.7); z = 0.84 + 0.62 * p; c = (725 - 125 * p, 1172 - 172 * p)  # 종이 전체 → 빈 도장 자리로
        x, y = SPOT[0] - c[0] / z + 400, SPOT[1] - c[1] / z + 400
        im = padded(js).transform((W, H), Image.AFFINE, (1 / z, 0, x, 0, 1 / z, y), Image.BICUBIC); d = ImageDraw.Draw(im)
        dashed(d, c, 72 * z / 0.84 + 6 * math.sin(t * 7), RED, 10, t * 40); d.rectangle((0, 0, W, 566), fill=INK)  # 제목 띠가 종이 위를 덮는다
        for i, ln in enumerate(sc["title"]): txt(d, (535, 322 + i * 146), ln.strip("{}"), font(124), GOLD if "{" in ln else WHITE)
    elif k == "photo":
        src, g = photo(os.path.join(folder, sc["image"])); z = ease(t / max(dur, 1)) * 0.5 + t / max(dur, 1) * 0.5
        x = int((src.width - W) * (0.5 + 0.3 * (z - 0.5))); y = int((src.height - H) * z); im = src.crop((x, y, x + W, y + H)).copy(); im.paste((10, 8, 8), (0, 0), g)
        d = ImageDraw.Draw(im); a = ease(t / 0.4); f = font(104); w = d.textlength(sc["big"], font=f)
        dy = int(40 * (1 - a)); d.rounded_rectangle((70, 268 + dy, 142 + w, 428 + dy), 16, fill=INK); txt(d, (106, 346 + dy), sc["big"], f, WHITE, "lm")
        d.text((1010, 1590), "이해를 돕기 위한 AI 그림", font=font(24, 500), fill=(230, 224, 214), anchor="rm")
    elif k == "write":
        im, _ = zoom(paper(js, round(min(t / max(dur * 0.8, 0.1), 1), 2)), (540, 620), 1.06 + 0.05 * t / dur)
    elif k == "tug":
        im = desk().copy(); d = ImageDraw.Draw(im); L = sc["side"] == "left"; p = ease((t - 0.5) / 0.9); off = (-86 if L else 86) * p
        if not L: off -= 86 * (1 - ease(t / 0.8))
        off += 6 * math.sin(t * 16) * (1 - p)
        for name, x, on in (("유족", 180, L), ("대학", 890, not L)):
            col = RED if on else (150, 140, 126); d.ellipse((x - 116, 684, x + 116, 916), fill=col); txt(d, (x, 798), name, font(82), WHITE)
        cx = 535 + off; d.line((296, 800, 774, 800), fill=INK, width=12)
        d.rounded_rectangle((cx - 134, 690, cx + 134, 910), 18, fill=PAPER, outline=INK, width=7)
        d.text((cx, 768), "123억", font=font(86), fill=INK, anchor="mm"); d.text((cx, 856), "여 원", font=font(48, 700), fill=INK, anchor="mm")
        s = "도장이 없으니 무효" if L else "고인의 뜻이 먼저"  # 실제 말한 대사가 아니므로 따옴표는 쓰지 않는다
        a = ease((t - 0.4) / 0.4)
        if a > 0:
            f = font(74); w = d.textlength(s, font=f) + 80; x0 = 70 if L else 1005 - w; dy = int(40 * (1 - a)); d.rounded_rectangle((x0, 440 + dy, x0 + w, 578 + dy), 20, fill=RED); txt(d, (x0 + w / 2, 506 + dy), s, f, WHITE)
        d.text((535, 1010), "양쪽 주장", font=font(44, 700), fill=SUB, anchor="mm")
    elif k == "quiz":
        im = desk().copy(); d = ImageDraw.Draw(im); txt(d, (535, 420), "누가 이겼을까요?", font(104), INK)
        for i, (s, x) in enumerate((("유족", 300), ("대학", 770))):
            a = ease((t - 0.3 - i * 0.25) / 0.35); r = 180 * a
            if a > 0:
                d.rounded_rectangle((x - r, 760 - r * 0.8, x + r, 760 + r * 0.8), 30, fill=PAPER, outline=INK, width=8)
                if a > 0.9: txt(d, (x, 700), str(i + 1), font(76), RED); txt(d, (x, 812), s, font(100), INK)
        left = 1 - min(t / dur, 1); d.rounded_rectangle((120, 1010, 950, 1040), 15, fill=(206, 196, 178)); d.rounded_rectangle((120, 1010, 120 + max(830 * left, 30), 1040), 15, fill=RED)
    elif k == "verdict":
        p = min(t / 0.22, 1); im, _ = zoom(paper(js), (540, 700), 1.04); s = seal("무효", int(520 * (2.1 - 1.1 * ease(p))), True).rotate(-11, expand=True, resample=Image.BICUBIC)
        q = 16 * math.exp(-(t - 0.22) * 9) * math.sin(t * 90) if t > 0.22 else 0
        if p < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * p)))
        im.paste(s, (int(540 - s.width / 2 + q), int(730 - s.height / 2)), s)
    elif k == "ruling":
        im = desk().copy(); d = ImageDraw.Draw(im); shot = Image.open(os.path.join(folder, sc["image"])).convert("RGB"); z = 940 / shot.width; sh = int(shot.height * z); y0 = 420
        d.rounded_rectangle((60, y0 - 110, 1010, y0 + sh + 40), 22, fill=shot.getpixel((3, 3)), outline=INK, width=5); d.rounded_rectangle((60, y0 - 110, 1010, y0 - 14), 22, fill=INK); d.rectangle((60, y0 - 50, 1010, y0 - 14), fill=INK)
        txt(d, (96, y0 - 62), sc["head"], font(50, 800), WHITE, "lm"); shot = shot.resize((940, sh), Image.LANCZOS)
        lay = Image.new("RGB", shot.size, WHITE); ld = ImageDraw.Draw(lay); total = sum(b[2] - b[0] for b in sc["marks"]); go = total * min(max((t - 0.5) / max(dur * 0.62, 1), 0), 1)
        for b in sc["marks"]:
            w = min(max(go, 0), b[2] - b[0]); go -= b[2] - b[0]
            if w > 0: ld.rectangle((b[0] * z - 4, b[1] * z - 2, (b[0] + w) * z + 4, b[3] * z + 2), fill=(255, 224, 96))
        im.paste(Image.fromarray(np.minimum(np.asarray(shot), np.asarray(lay))), (65, y0))
        txt(d, (535, y0 + sh + 120), sc["hint"], font(58, 800), RED)
        d.text((535, y0 + sh + 196), "국가법령정보센터 실제 화면", font=font(32, 600), fill=SUB, anchor="mm")
    elif k == "check":
        im = desk().copy(); d = ImageDraw.Draw(im)
        for i, (s, ok) in enumerate(sc["rows"]):
            a = ease((t - 0.15 - i * dur * 0.42) / 0.35); y = 540 + i * 270
            if a <= 0: continue
            x = 70 - int(300 * (1 - a)); d.rounded_rectangle((x, y - 108, x + 930, y + 108), 26, fill=PAPER, outline=INK if ok else RED, width=8)
            d.text((x + 50, y), s, font=font(88), fill=INK if ok else RED, anchor="lm"); cx, cy = x + 820, y
            if ok: d.line((cx - 46, cy, cx - 12, cy + 38, cx + 50, cy - 42), fill=(40, 140, 84), width=20, joint="curve")
            else: d.line((cx - 40, cy - 40, cx + 40, cy + 40), fill=RED, width=20); d.line((cx + 40, cy - 40, cx - 40, cy + 40), fill=RED, width=20)
    else:  # next
        im, to = zoom(paper(js, 1.0, True), (540, 700), 1.04); d = ImageDraw.Draw(im)
        if t > dur * 0.36:
            a = ease((t - dur * 0.36) / 0.3); s = seal("무효", int(360 * (1.8 - 0.8 * a)), True).rotate(-11, expand=True, resample=Image.BICUBIC); im.paste(s, (int(690 - s.width / 2), int(560 - s.height / 2)), s)
            d.rounded_rectangle((60, 196, 1010, 330), 22, fill=RED); txt(d, (535, 262), "왜? 다음 이야기에서", font(78), WHITE)
    if k != "photo" or True:
        d = ImageDraw.Draw(im); f = font(38, 800); w = d.textlength(m["series"], font=f)
        if k != "next": d.rounded_rectangle((60, 150, 60 + w + 48, 216), 33, fill=RED); d.text((84, 182), m["series"], font=f, fill=WHITE, anchor="lm")
    return im


def caption(im, words, t, em):
    """지금 나오는 말 한 덩어리(두 줄까지)"""
    g = next((g for g in reversed(words) if g[0][0] <= t + 0.04), None)
    if not g: return
    d = ImageDraw.Draw(im); f = font(68, 800); wide = lambda l: d.textlength(" ".join(x[2] for x in l), font=f); lines = [g]
    if wide(g) > 830: lines = min(([g[:i], g[i:]] for i in range(1, len(g))), key=lambda p: max(map(wide, p)))  # 두 줄 길이를 비슷하게
    if max(map(wide, lines)) > 870: raise ValueError("자막이 넘침: " + " ".join(w[2] for w in g))
    h, wmax = 92, max(d.textlength(" ".join(w[2] for w in l), font=f) for l in lines); y0 = CAP_Y - h * len(lines) / 2
    d.rounded_rectangle((535 - wmax / 2 - 38, y0 - 14, 535 + wmax / 2 + 38, y0 + h * len(lines) + 14), 22, fill=(18, 17, 19))
    for i, l in enumerate(lines):
        x = 535 - d.textlength(" ".join(w[2] for w in l), font=f) / 2
        for w in l:
            d.text((x, y0 + h * i + h / 2), w[2], font=f, fill=GOLD if w[2] in em else WHITE, anchor="lm"); x += d.textlength(w[2] + " ", font=f)


def groups(words):
    """문장과 쉼표에서 끊고, 그래도 길면 반으로. 한 낱말만 남기지 않는다"""
    out, cur = [], []; size = lambda g: sum(len(x[2]) + 1 for x in g)
    for w in words:
        cur.append(w)
        if re.search(r"[.?!]$", w[2]) or (w[2].endswith(",") and size(cur) > 9): out.append(cur); cur = []
    if cur: out.append(cur)
    def half(g):
        if size(g) <= 25 or len(g) < 4: return [g]
        i = min(range(2, len(g) - 1), key=lambda i: abs(size(g[:i]) - size(g[i:]))); return half(g[:i]) + half(g[i:])
    return [h for g in out for h in half(g)]


def render(job):
    i, sc, m, s, e, words, end, folder, work, still = job; dur = e - s; n = round(e * FPS) - round(s * FPS); out = os.path.join(work, f"s{i:02d}.mp4")
    p = None if still else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    g = groups(words)
    marks = {int(n * q): c for q, c in ((0.05, "a"), (0.45, "b"), (0.92, "c"))}
    for k in (sorted(marks) if still else range(n)):
        t = k / FPS; im = frame(sc, m, t, dur, folder); over = sc.get("end") and s + t > end + 0.15
        if over:
            d = ImageDraw.Draw(im); d.rounded_rectangle((60, 1310, 1010, 1470), 22, fill=INK); txt(d, (535, 1388), sc["end"], font(68, 800), GOLD)
        else: caption(im, g, s + t, sc["em"])
        if k in marks: im.save(os.path.join(work, f"chk_{i:02d}_{marks[k]}.jpg"), quality=88)
        if p: p.stdin.write(im.tobytes())
    if not p: return out
    p.stdin.close()
    if p.wait(): raise RuntimeError(out)
    return out


def main():
    import make_longform as L
    import make_video_v2 as V
    ap = argparse.ArgumentParser(); ap.add_argument("--meta", required=True); ap.add_argument("--out-dir", required=True); ap.add_argument("--still", action="store_true", help="영상 없이 장면 그림만(빠른 확인)"); a = ap.parse_args()
    m = json.load(open(a.meta, encoding="utf-8")); folder = os.path.dirname(os.path.abspath(a.meta)); out = os.path.abspath(a.out_dir); work = os.path.join(out, "_work"); os.makedirs(work, exist_ok=True)
    say = lambda s: " ".join(m["say"].get(w, w) for w in s.split(" ")); sc = m["scenes"]
    cut = [0] + [i + 1 for i, x in enumerate(sc) if x.get("pause")] + [len(sc)]; track, words, starts, sr, t0 = [], [], [], None, 0.0
    for ci in range(len(cut) - 1):
        part = sc[cut[ci]:cut[ci + 1]]; wav, ws = L.chapter_voice(ci, {"scenes": [{"voice": say(x["voice"])} for x in part]}, work, m["rate"], False, m["voice_style"])
        v, sr = sf.read(wav, dtype="float32"); v = v.mean(axis=1) if v.ndim > 1 else v; j = 0
        for x in part:
            shown = x["voice"].split(" "); seg = ws[j:j + len(shown)]
            if [w[2] for w in seg] != say(x["voice"]).split(" "): raise RuntimeError(f"단어가 안 맞음: {seg}")
            starts.append(t0 + seg[0][0]); words.append([(t0 + w[0], t0 + w[1], s) for w, s in zip(seg, shown)]); j += len(shown)
        gap = part[-1].get("pause", 0) + part[-1].get("tail", 0); track += [v, np.zeros(int(gap * sr), "float32")]; t0 += len(v) / sr + gap
    voice = np.concatenate(track); starts[0] = 0.0; ends = starts[1:] + [t0]; fx = voice.copy()

    def put(sig, t):
        i = int(t * sr); sig = sig[:len(fx) - i]; fx[i:i + len(sig)] += sig.astype("float32")
    for x, s in zip(sc, starts):
        if x["kind"] in ("photo", "write", "tug", "ruling"): put(V.whoosh(sr, amp=0.05), max(s - 0.08, 0))
        if x["kind"] == "verdict": put(V.impact(sr, amp=0.55), s + 0.18)
        if x["kind"] == "next": put(V.impact(sr, amp=0.35), s + (ends[-1] - s) * 0.36 + 0.2)
        if x["kind"] == "hook": put(V.impact(sr, amp=0.25), 0)
        if x.get("pause"):
            e = ends[starts.index(s)]
            for q in (1.3, 0.9, 0.5): put(V.ding(sr, dur=0.12, amp=0.07), e - q)
    mixed = os.path.join(work, "mixed.wav"); sf.write(mixed, np.clip(fx, -0.98, 0.98), sr)
    jobs = [(i, x, m, s, e, w, words[-1][-1][1], folder, work, a.still) for i, (x, s, e, w) in enumerate(zip(sc, starts, ends, words))]
    with ProcessPoolExecutor(4) as ex: clips = list(ex.map(render, sorted(jobs, key=lambda j: j[3] - j[4])))
    if a.still: return print("장면 그림만 저장", work)
    open(os.path.join(work, "l.txt"), "w", encoding="utf-8").write("".join(f"file '{os.path.basename(c)}'\n" for c in sorted(clips)))
    mp4 = os.path.join(out, "sample.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "l.txt"), "-i", mixed, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", L.level_filter(mixed), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    for i, (x, s, e) in enumerate(zip(sc, starts, ends)): print(f"{i:>2} {x['kind']:<8} {s:5.1f}~{e:5.1f}")
    print("완성(업로드 안 함)", mp4, f"소리 {L.loudness(mp4):.1f} LUFS")


if __name__ == "__main__":
    main()
