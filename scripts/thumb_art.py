"""썸네일 전용 그림 만들기 (2027-01-02). 영상 장면 그림을 다시 쓰지 않기 위한 도구.

  python scripts/thumb_art.py --prompts p.json --out <폴더> [--dev]
  p.json = {"이름": "영어 장면 설명(사건이 벌어지는 순간)", …}   --dev는 더 정교한 모델(한도를 더 씀)"""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_longform as L  # noqa: E402
LOOK = (", photorealistic high-end documentary film still, 50mm lens, crisp detail, strong bright key light from the left on the subject, "
        "pure black background, neutral colors with one single bright red element, clean uncluttered composition, "
        "subject large in the upper two thirds of the frame, empty dark lower third, no text, no letters, no watermark")
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--prompts", required=True); ap.add_argument("--out", required=True); ap.add_argument("--dev", action="store_true"); a = ap.parse_args()
    P = json.load(open(a.prompts, encoding="utf-8")); os.makedirs(a.out, exist_ok=True)

    def one(n):
        f = os.path.join(a.out, f"{n}_{'dev' if a.dev else 'k'}.png")
        return f if os.path.exists(f) else L.gen_art(P[n] + LOOK, f, model=L.THUMB_MODEL if a.dev else None, raw=True)
    with ThreadPoolExecutor(6) as ex:
        for n, r in zip(P, ex.map(one, P)):
            print(n, r or "실패")
