"""썸네일 바탕: 9월 30일 / 10월 1일 달력 두 장과 가운데 금 → thumb_src.png. 글자는 make_longform.make_thumb_v8이 얹는다."""
import json, os, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..", "..", "..", "scripts")); import make_longform as L  # noqa: E402
OUT = sys.argv[1]; A = "C:/Users/dbswp/ShortsAutoRender/longform/23_다큐_재료/art/"
bg = ImageEnhance.Brightness(Image.open(A + "coins_house.png").convert("RGB").resize((1280, 720)) if os.path.exists(A + "coins_house.png") else Image.open(A + "desk_dark.png").convert("RGB").resize((1280, 720))).enhance(.5).filter(ImageFilter.GaussianBlur(6))
def leaf(mon, day, c, rot):
    im = Image.new("RGBA", (480, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, 470, 410), 26, fill=(250, 247, 238)); d.rounded_rectangle((10, 10, 470, 104), 26, fill=c); d.rectangle((10, 70, 470, 104), fill=c)
    d.text((240, 56), mon, font=L.tfont(70), fill=(255, 255, 255), anchor="mm"); d.text((240, 206), day, font=L.tfont(210), fill=(24, 24, 30), anchor="mm"); return im.rotate(rot, expand=True, resample=Image.BICUBIC)
im = bg.convert("RGBA")
for lf, cx in ((leaf("9월", "30", (30, 150, 84), 5), 320), (leaf("10월", "1", (222, 40, 40), -5), 960)):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 210), (cx - lf.width // 2 + 12, 14), lf); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(lf, (cx - lf.width // 2, 0))
d = ImageDraw.Draw(im); z = [(652, 0), (624, 60), (664, 118), (620, 176), (660, 236), (630, 300)]
d.line(z, fill=(0, 0, 0), width=30, joint="curve"); d.line(z, fill=(255, 226, 0), width=16, joint="curve")
im.convert("RGB").save(os.path.join(OUT, "thumb_src.png")); m = json.load(open(os.path.join(D, "meta.json"), encoding="utf-8")); m["thumbnail"]["image_path"] = os.path.join(OUT, "thumb_src.png"); L.make_thumb(m, OUT, os.path.join(OUT, "thumb.png"))
