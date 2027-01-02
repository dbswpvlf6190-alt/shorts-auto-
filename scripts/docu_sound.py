"""다큐형 롱폼(1/2~): 장별 목소리 → mixed.wav, chapters.txt, upload.json. 옛 화면을 렌더하지 않고 make_docu.py에 바로 넘긴다.
  python scripts/docu_sound.py --meta <meta.json> --out-dir <목소리가 들어 있는 폴더>"""
import argparse, json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_longform as L  # noqa: E402
import make_docu as D  # noqa: E402

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ap = argparse.ArgumentParser(); ap.add_argument("--meta", required=True); ap.add_argument("--out-dir", required=True); a = ap.parse_args()
    m = json.load(open(a.meta, encoding="utf-8")); out, starts, t, sr = [], [], 0.0, None
    for ci, ch in enumerate(m["chapters"]):
        v = os.path.join(a.out_dir, "_work", f"voice_ch{ci:02d}"); y, s = sf.read(os.path.join(v, "voice.wav"), dtype="float32"); w = json.load(open(os.path.join(v, "words.json"), encoding="utf-8"))
        text = " ".join(x["voice"].strip() for x in ch["scenes"]).split()
        if [x[2] for x in w] != text: raise SystemExit(f"{ci}장: 녹음한 대본과 지금 대본이 다릅니다 → 다시 녹음할 것")
        if sr not in (None, s): raise SystemExit("장마다 소리 형식이 다릅니다")
        sr = s; cuts, k, add = [], 0, 0
        for x in ch["scenes"]:
            k += len(x["voice"].split())
            if float(x.get("pause", 0)) > 0: cuts.append((min(int(w[k][0] * sr), len(y)) if k < len(w) else len(y), float(x["pause"])))
        for at, pz in reversed(cuts): y = np.concatenate([y[:at], np.zeros(int(pz * sr), "float32"), y[at:]])
        y = np.concatenate([y, np.zeros(int(L.CHAPTER_GAP * sr), "float32")]); starts.append(t); t += len(y) / sr; out.append(y)
    L.mix(np.concatenate(out), sr, [0], starts, os.path.join(a.out_dir, "_work", "mixed.wav"), (), False)
    open(os.path.join(a.out_dir, "chapters.txt"), "w", encoding="utf-8").write("\n".join(f"{L.fmt_chapter(s)} {c['title']}" for s, c in zip(starts, m["chapters"])) + "\n"); L.build_upload(m, a.out_dir)
    print(open(os.path.join(a.out_dir, "chapters.txt"), encoding="utf-8").read(), f"{t:.2f}초, 계산 {D.load_words(m, a.out_dir)[2]:.2f}초")
