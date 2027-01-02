"""썸네일 클릭률 장부 읽기 (2027-01-02). docs/thumbnail/ctr_log.csv → 영상별·전략별 표.

  python scripts/thumb_ctr.py                 # 표 보기
  python scripts/thumb_ctr.py --need 3 5      # 3%와 5%를 가려내려면 한쪽에 노출이 몇 번 필요한지

노출·클릭률은 API로 안 나와서 Studio '고급 모드 → 콘텐츠'에서 읽어 한 줄씩 적는다(docs/thumbnail/5_클릭률기록.md).
범위는 95% 윌슨 구간이다. 두 영상의 범위가 겹치면 '이겼다'고 말하지 않는다."""
import argparse, csv, math, os, sys
if (sys.stdout.encoding or "").lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
LOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "thumbnail", "ctr_log.csv")


def wilson(p, n, z=1.96):
    c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return (c - h) * 100, (c + h) * 100


def need(a, b):
    """검정력 80%, 유의수준 5% 두 비율 비교에 필요한 한쪽 노출."""
    a, b = a / 100, b / 100
    return math.ceil((1.96 + .8416) ** 2 * (a * (1 - a) + b * (1 - b)) / (a - b) ** 2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--need", nargs=2, type=float); a = ap.parse_args()
    if a.need:
        print(f"{a.need[0]}%와 {a.need[1]}%를 가리려면 썸네일마다 노출 약 {need(*a.need):,}회"); sys.exit()
    R = list(csv.DictReader(open(LOG, encoding="utf-8-sig"))); last = {}
    for r in R:
        last[r["video_id"]] = r  # 같은 영상은 마지막에 적은 줄만
    print("노출   클릭률  95% 범위        전략         주제 / 모양")
    for r in sorted(last.values(), key=lambda r: -float(r["ctr"])):
        n = int(r["impressions"]); lo, hi = wilson(float(r["ctr"]) / 100, n)
        print(f"{n:>5}  {float(r['ctr']):>4.1f}%  {lo:4.1f}~{hi:4.1f}%  {'(적음)' if n < 500 else '      '} {r['strategy']}  {r['topic']} / {r['look']}")
    print("\n전략별(노출 합쳐서)")
    G = {}
    for r in last.values():
        g = G.setdefault(r["strategy"], [0, 0.0, 0]); n = int(r["impressions"]); g[0] += n; g[1] += n * float(r["ctr"]) / 100; g[2] += 1
    for k, (n, c, v) in sorted(G.items(), key=lambda x: -x[1][1] / x[1][0]):
        lo, hi = wilson(c / n, n); print(f"  {k}: {c / n * 100:.1f}% ({lo:.1f}~{hi:.1f}%) · {v}편 · 노출 {n:,}")
    print("\n주의: 전략마다 주제와 공개 시기가 달라서 전략 때문이라고 단정할 수 없다.")
