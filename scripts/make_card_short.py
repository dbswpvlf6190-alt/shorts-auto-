"""카드형 쇼츠(2026-12-25 사장님 확정 구조): 한 화면이 8초 내내 그대로, 목소리 없이 음악만.
사용: python scripts/make_card_short.py --meta input/queue/NN_*/meta.json --out-dir <폴더>
meta["card"] = {"title": ["1줄","2줄 {빨강}"], "rows": [["첫째가 낸 세금","485만 원",false], ["둘째가 낸 세금","0원",true]],
                "bar": "둘이 달랐던 건 딱 하나", "cta": "답은 아래 영상을 누르세요", "share": "선택(사주랩 릴스용): 친구에게 보내 주세요", "notes": ["가정: ...","법 기준"], "photo": "선택(정사각형 사진 경로)"}
cta에 "아래 영상"이 있으면 유튜브 롱폼 버튼 쪽을 가리키는 빨간 화살표가 마지막 3초에 나온다(12/27 사장님 승인). 사주랩 릴스는 이 말이 없어 화살표도 없다.
증거형(2026-12-30 사장님 "번갈아 올리자"): card["evidence"] = {"image": "evidence.png", "mask": [[x0,y0,x1,y1],..], "mask_label": ["얼마?"], "underline": [[..],..], "hint": "한 줄 설명"}
  빨간 줄(bar) 자리에 국가법령정보센터 실제 화면이 들어가고, 답만 빨갛게 가린다. 그림과 좌표는 scripts/capture_law.mjs가 만든다.
글자가 안전 영역을 넘으면 저장하지 않고 멈춘다. 규칙은 docs/script_template_card.md."""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
BG, INK, SUB, RED, LINE, WHITE = (250, 247, 240), (27, 27, 32), (110, 106, 100), (214, 48, 42), (222, 216, 204), (255, 255, 255)
X, R, BOTTOM = 76, 912, 1560  # 오른쪽은 좋아요 버튼, 아래는 제목·채널 이름이 덮는 자리


def font(size, weight=900):
    f = ImageFont.truetype(os.path.join(BASE, "assets", "fonts", "NotoSansKR-VF.ttf"), size)
    f.set_variation_by_axes([weight])
    return f


def has_arrow(c):
    return "아래 영상" in c.get("cta", "")


def arrow_top(c):  # 화살표가 시작하는 높이. 끝은 언제나 BOTTOM
    return 1474 if c.get("photo") else 1490 if len(c["rows"]) > 2 else 1390


def draw_arrow(at):
    h = BOTTOM - 12 - at  # 위아래로 10px 움직일 자리를 남긴다
    im = Image.new("RGBA", (110, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    head = min(64, h * 6 // 10)
    d.rectangle((38, 0, 72, h - head), fill=RED)
    d.polygon([(0, h - head), (110, h - head), (55, h - 1)], fill=RED)
    return im


def draw_card(c, base_dir="."):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    def text(x, y, s, size, color, weight=900, anchor="ls", right=R):
        f = font(size, weight)
        d.text((x, y), s, font=f, fill=color, anchor=anchor)
        b = d.textbbox((x, y), s, font=f, anchor=anchor)
        if b[0] < 60 or b[2] > right + 8 or b[3] > BOTTOM:
            raise ValueError(f"글자가 안전 영역을 넘침: '{s}' {b}")
        return b

    def title(y, line, size):
        x = X
        for part in re.split(r"(\{.*?\})", line):
            if part:
                s = part.strip("{}")
                text(x, y, s, size, RED if part[0] == "{" else INK, right=1010)
                x += d.textlength(s, font=font(size))

    rows = c["rows"]
    if not 1 <= len(rows) <= 3:
        raise ValueError("줄은 1~3개까지만(숫자가 많으면 이해가 안 된다)")
    if c.get("photo"):
        ph = Image.open(os.path.join(base_dir, c["photo"])).convert("RGB").resize((W, W), Image.LANCZOS).crop((0, 170, W, 790))
        m = np.full((620, W), 255, np.uint8)
        m[520:] = np.linspace(255, 0, 100)[:, None].astype("uint8")
        im.paste(ph, (0, 0), Image.fromarray(m))
        ys, ts, y, step, ls, vs, up = (748, 876), 104, 1010, 140, 46, 64, 88
    else:
        d.rectangle((X, 166, X + 90, 178), fill=RED)
        ys, ts, y, step, ls, vs, up = (330, 482), 122, 720, 250 if len(rows) < 3 else 180, 50, 118 if len(rows) < 3 else 90, 140 if len(rows) < 3 else 116
    for yy, ln in zip(ys, c["title"]):
        title(yy, ln, ts)
    while vs > 64 and any(d.textlength(r[0], font=font(ls, 600)) + d.textlength(r[1], font=font(vs)) + 40 > R - X for r in rows):
        vs -= 2  # 긴 금액은 모든 줄을 같은 크기로 줄인다
    for label, value, *red in rows:
        d.line((X, y - up, R, y - up), fill=LINE, width=3)
        lb = text(X, y - (0 if c.get("photo") else 20), label, ls, INK, 600)
        vb = text(R, y, value, vs, RED if red and red[0] else INK, anchor="rs")
        if lb[2] + 24 > vb[0]:
            raise ValueError(f"글자가 겹침: {label} / {value}")
        y += step
    top = y - step + (64 if c.get("photo") else 120)
    d.rounded_rectangle((X - 22, top, R + 22, top + 160), 22, fill=RED)
    if isinstance(c["bar"], str):
        text((X + R) // 2, top + 80, c["bar"], 66, WHITE, anchor="mm")
    else:
        text(X + 8, top + 102, c["bar"][0], 56, WHITE, 800)
        text(R - 8, top + 108, c["bar"][1], 88, WHITE, anchor="rs")
    y = top + 160 + (80 if c.get("photo") else 106)
    tap = has_arrow(c)
    text(X, y, c["cta"], 43 if c.get("photo") else 54, RED if tap else INK, 900 if tap else 800)
    y += 0 if c.get("photo") else 24
    if c.get("share"):  # 보내기 부탁 한 줄(12/27~ 시험). 자리를 만들려고 맨 아래 채널 이름은 뺀다(유튜브 화면에 이미 나온다)
        y += 46 if c.get("photo") else 50
        text(X, y, c["share"], 38, RED, 800)
    for n in [*c.get("notes", []), *([] if c.get("share") or tap else ["도장찍기전에"])]:
        y += 40 if c.get("photo") else 48
        text(X + (140 if tap else 0), y, n, 25, SUB, 500)
    return im


def draw_evidence(c, base_dir="."):
    """증거형 화면. 돌려주는 값: (그림, 화살표 시작 높이, 밑줄 목록[(x, y, 길이)])"""
    ev = c["evidence"]
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    def text(x, y, s, size, color, weight=900, anchor="ls", right=R):
        f = font(size, weight)
        d.text((x, y), s, font=f, fill=color, anchor=anchor)
        b = d.textbbox((x, y), s, font=f, anchor=anchor)
        if b[0] < 60 or b[2] > right + 8 or b[3] > BOTTOM:
            raise ValueError(f"글자가 안전 영역을 넘침: '{s}' {b}")
        return b

    if len(c["rows"]) != 2:
        raise ValueError("증거형은 비교 두 줄만(조문 자리가 필요하다)")
    d.rectangle((X, 166, X + 90, 178), fill=RED)
    for y, ln in zip((330, 482), c["title"]):
        text(X, y, ln, 122, INK, right=1010)
    for y, (label, value, *red) in zip((650, 790), c["rows"]):
        d.line((X, y - 96, R, y - 96), fill=LINE, width=3)
        lb = text(X, y - 10, label, 46, INK, 600)
        vb = text(R, y, value, 82, RED if red and red[0] else INK, anchor="rs")
        if lb[2] + 24 > vb[0]:
            raise ValueError(f"글자가 겹침: {label} / {value}")
    shot = Image.open(os.path.join(base_dir, ev["image"])).convert("RGB")
    k = (R - X + 20) / shot.width
    crop = shot.resize((int(shot.width * k), int(shot.height * k)), Image.LANCZOS)
    top, px = 856, X - 10
    py, end = top + 82, top + 96 + crop.height
    d.rounded_rectangle((X - 22, top, R + 22, end), 18, fill=shot.getpixel((2, 2)), outline=INK, width=4)
    d.rounded_rectangle((X - 22, top, R + 22, top + 70), 18, fill=INK)
    d.rectangle((X - 22, top + 40, R + 22, top + 70), fill=INK)
    text(X + 6, top + 50, ev.get("head", "법에 진짜 이렇게 쓰여 있어요"), 40, WHITE, 800)
    im.paste(crop, (px, py))
    for b, label in zip(ev["mask"], [*ev["mask_label"], *[""] * len(ev["mask"])]):
        x0, y0, x1, y1 = px + b[0] * k - 5, py + b[1] * k - 4, px + b[2] * k + 5, py + b[3] * k + 2
        d.rounded_rectangle((x0, y0, x1, y1), 10, fill=RED)
        size = 44
        while label and size > 20 and d.textlength(label, font=font(size)) > x1 - x0 - 12:
            size -= 2
        d.text(((x0 + x1) / 2, (y0 + y1) / 2), label, font=font(size), fill=WHITE, anchor="mm")
    y = end + 84
    text(X, y, c["cta"], 54, RED)
    text(X + 140, y + 72, ev["hint"], 36, INK, 700)
    for i, n in enumerate(c.get("notes", [])):
        text(X + 140, y + 120 + i * 48, n, 25, SUB, 500)
    return im, y + 26, [(int(px + b[0] * k), int(py + b[3] * k) - 4, int((b[2] - b[0]) * k)) for b in ev["underline"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    with open(a.meta, encoding="utf-8") as f:
        card = json.load(f)["card"]
    os.makedirs(a.out_dir, exist_ok=True)
    png, mp4 = os.path.join(a.out_dir, "screen.png"), os.path.join(a.out_dir, "youtube.mp4")
    folder = os.path.dirname(os.path.abspath(a.meta))
    lines = []
    if card.get("evidence"):
        im, at, lines = draw_evidence(card, folder)
    else:
        im, at = draw_card(card, folder), arrow_top(card)
    arrow, base = has_arrow(card), png
    extra, vf = [], []
    if arrow:
        base, apng = os.path.join(a.out_dir, "base.png"), os.path.join(a.out_dir, "arrow.png")
        im.save(base)
        ar = draw_arrow(at)
        ar.save(apng)
        for x, y, w in lines:
            ImageDraw.Draw(im).rectangle((x, y, x + w, y + 8), fill=RED)
        im.paste(ar, (X, at), ar)
        under = ",".join(f"drawbox=x={x}:y={y}:w={w}:h=9:color=0xD6302A:t=fill:enable='gte(t,1.6)'" for x, y, w in lines) or "null"
        extra = ["-loop", "1", "-framerate", "30", "-i", apng]
        vf = ["-filter_complex", f"[0:v]{under}[u];[u][2:v]overlay=x={X}:y='{at}+10*sin(2*PI*1.4*t)':enable='gte(t,5)',format=yuv420p[v]", "-map", "[v]", "-map", "1:a"]
    im.save(png)  # 눈으로 확인하는 화면(화살표까지 나온 마지막 모습)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "30", "-i", base, "-i", os.path.join(BASE, "assets", "card_music.wav"), *extra, *vf,
                    "-t", "8", "-af", "loudnorm=I=-14:TP=-1.5,afade=t=in:d=0.03,afade=t=out:st=7.9:d=0.1", "-ar", "48000", "-c:v", "libx264",
                    "-preset", "slow", "-tune", "stillimage", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    print(f"완료(미리보기, 업로드 안 함): {mp4}")


if __name__ == "__main__":
    main()
