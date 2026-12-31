"""이야기형 쇼츠 그림(세로 768x1344, 두 장씩) 만들기. python scripts/gen_story_art.py --prompts input/story/NN/art.json --out-dir <폴더> [--only 이름]
art.json = {"이름": "영어 장면 설명"}. 글자·얼굴 없는 물건과 장소만 쓴다. 만든 것 중 고른 한 장만 input/story/NN/에 넣는다."""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_longform as L
STYLE = "Cinematic vertical photograph, dark moody low-key lighting, warm highlights, shallow depth of field, realistic, 35mm film look. {p}. The main subject sits in the middle of the frame, the upper third is calm and dark. No text, no letters, no writing, no signs, no watermark, no visible faces."
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--prompts", required=True); ap.add_argument("--out-dir", required=True); ap.add_argument("--only"); a = ap.parse_args()
    L.ART_W, L.ART_H = 768, 1344; os.makedirs(a.out_dir, exist_ok=True); ps = json.load(open(a.prompts, encoding="utf-8"))
    jobs = [(p, os.path.join(a.out_dir, f"{n}_{s}.png")) for n, p in ps.items() if not a.only or n in a.only.split(",") for s in "ab"]
    with ThreadPoolExecutor(4) as ex: r = list(ex.map(lambda j: os.path.exists(j[1]) or L.gen_art(STYLE.format(p=j[0]), j[1], raw=True), jobs))
    print(sum(map(bool, r)), "/", len(r), "장"); sys.exit(0 if all(r) else 2)
