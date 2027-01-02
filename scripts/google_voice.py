"""구글 목소리(Gemini TTS)로 나레이션 만들기 (2026-12-31, 사장님이 구글 2번 = Enceladus를 고름).
  python scripts/google_voice.py --check                열쇠가 들어 있는지만 본다(내용은 출력하지 않는다)
  python scripts/google_voice.py --wav <AI Studio에서 받은 소리> --meta <이야기형 meta.json> --out-dir <폴더>   열쇠 없이 크롬으로 만든 소리를 쓴다
    (한 번에 읽힌 소리를 긴 쉼만 줄이고 토막으로 잘라 넣는다. 이어서 make_story_v2.py --voice google:Enceladus 를 같은 --out-dir로 돌린다)
  롱폼: --wav 1.wav 2.wav … --chapters 0-2 3-5 … --meta <롱폼 meta.json> --out-dir <렌더 폴더> (이어서 make_longform.py를 같은 --out-dir로)
  롱폼 자동(1/1~): --record --chapters 0-1 2-2 … --meta … --out-dir …  열쇠로 바로 녹음·검사·다시 녹음까지 하고 장별로 나눈다(크롬에서 내려받을 필요 없음)
  다른 스크립트: meta의 "voice_style": "google:Enceladus" → make_longform.chapter_voice가 synth()를 부른다.
열쇠는 credentials/gemini_key.txt(깃에 안 올라감). 결제를 연결하지 않은 무료 이용이면 요금이 나가지 않고, 한도를 넘으면 429로 멈춘다.
구글은 낱말 시간을 주지 않아서 faster-whisper로 받아 적은 시간을 대본 글자에 맞춘다.
무료 이용에서는 보낸 글과 소리를 구글이 서비스 개선에 쓸 수 있다 → 공개할 대본만 보낸다(유료 원고·고객 정보 금지)."""
import argparse, base64, difflib, io, os, re, sys, time
import numpy as np
import requests
import soundfile as sf

KEY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "credentials", "gemini_key.txt")
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODEL = "gemini-3.8-flash-tts"
STYLE = "차분하고 낮은 목소리의 한국어 다큐멘터리 내레이션. 또박또박, 늘어지지 않게 조금 빠른 속도로."


def read_key():
    if not os.path.exists(KEY): raise SystemExit("구글 열쇠가 아직 없습니다: credentials/gemini_key.txt")
    k = open(KEY, encoding="utf-8-sig").read().strip()
    if not re.fullmatch(r"[A-Za-z0-9_.\-]{30,}", k): raise SystemExit("열쇠 파일 내용이 열쇠 모양이 아닙니다. 다시 복사해 주세요(내용은 출력하지 않음).")
    return k


def body(text, voice, style):
    return {"model": MODEL, "input": [{"type": "user_input", "content": [{"type": "text", "text": text, "annotations": [{"type": "speech_metadata", "style": style}]}]}],
            "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": voice}]}}


def audio_of(js):
    got = [c["data"] for s in js.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
    if not got: raise RuntimeError("소리가 없는 응답입니다")
    v, sr = sf.read(io.BytesIO(base64.b64decode(got[-1])), dtype="float32"); return (v.mean(axis=1) if v.ndim > 1 else v), sr


def fetch(text, voice, style=STYLE):
    key = read_key()
    for n in range(3):
        r = requests.post(URL, headers={"x-goog-api-key": key}, json=body(text, voice, style), timeout=180)
        if r.ok: return audio_of(r.json())
        try: msg = r.json().get("error", {}).get("message", "")
        except ValueError: msg = ""
        msg = msg.replace(key, "(열쇠)")[:300]
        if r.status_code not in (401, 500, 503) or n == 2: raise SystemExit(f"구글 응답 {r.status_code}: {msg}")  # 401은 새 열쇠가 켜지는 데 1분쯤 걸릴 때도 난다
        time.sleep(30 if r.status_code == 401 else 8)


def sino(n):
    """2027 → 이천이십칠"""
    if n >= 10000: return (sino(n // 10000) if n // 10000 > 1 else "") + "만" + (sino(n % 10000) if n % 10000 else "")
    o = ""
    for u, k in ((1000, "천"), (100, "백"), (10, "십"), (1, "")):
        d, n = divmod(n, u)
        if d: o += ("" if d == 1 and k else "일이삼사오육칠팔구"[d - 1]) + k
    return o or "영"


def hangul(w):
    """받아쓰기가 숫자로 적은 말을 읽은 소리대로 바꾼다. 안 바꾸면 숫자가 많은 대본이 '다르게 읽음'으로 잘못 걸린다(1/1 23번)"""
    return re.sub(r"\d+", lambda m: sino(int(m[0])), re.sub(r"(?<=\d),(?=\d)", "", w)).replace("%", "퍼센트")


def heard(v, sr):
    from faster_whisper import WhisperModel
    n = int(len(v) * 16000 / sr); x = np.interp(np.arange(n) * sr / 16000, np.arange(len(v)), v).astype("float32")
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(x, language="ko", word_timestamps=True, beam_size=5)
    return [(w.start, w.end, hangul(w.word)) for s in segs for w in s.words]


def align(text, hw, total):
    """대본 낱말마다 (시작, 끝, 낱말). 받아 적은 글자와 같은 글자에 시간을 붙이고 사이는 이어 메운다"""
    clean = lambda s: re.sub(r"[^0-9A-Za-z가-힣]", "", s); toks = text.split(); a = "".join(map(clean, toks)); b, ts = "", []
    for s, e, w in hw:
        c = clean(w); b += c; ts += [(s + (e - s) * i / len(c), s + (e - s) * (i + 1) / len(c)) for i in range(len(c))]
    kx, ky, hit = [0.0], [0.0], 0
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for i in range(m.size):
            hit += 1
            for x, y in ((m.a + i + 0.02, ts[m.b + i][0]), (m.a + i + 0.98, ts[m.b + i][1])):
                if y >= ky[-1]: kx.append(x); ky.append(y)
    kx.append(len(a) + 0.01); ky.append(max(total, ky[-1])); out, p = [], 0
    for t in toks:
        n = len(clean(t)); s, e = np.interp([p + 0.02, p + n - 0.02], kx, ky); out.append((float(s), float(max(e, s + 0.05)), t)); p += n
    return out, hit / max(len(a), 1)


def synth(text, voice, wav, style=STYLE):
    v, sr = fetch(text, voice, style); hw = heard(v, sr); words, rate = align(text, hw, len(v) / sr); sf.write(wav, v, sr)
    if extras(text, hw): raise RuntimeError(f"대본에 없는 말을 읽음: {extras(text, hw)}")
    print(f"구글 {voice}: {len(v) / sr:.1f}초, 대본과 들린 글자 일치 {rate:.0%}", flush=True)
    if rate < 0.8: raise RuntimeError(f"대본과 다르게 읽었을 수 있음(일치 {rate:.0%}). 소리를 확인할 것: {wav}")
    return words


def extras(text, hw, least=12):
    """대본에 없는데 읽은 말: [(시작, 끝, 들린 글자)]. 1/1 구글 목소리가 4분 녹음 중 1분 30초를 지어내서 읽었는데, align은 빠진 말만 잡아서 놓칠 뻔했다"""
    clean = lambda s: re.sub(r"[^0-9A-Za-z가-힣]", "", s); a, b, at = clean(text), "", []
    for s, e, w in hw: c = clean(w); b += c; at += [(s, e)] * len(c)
    ms = [m for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() if m.size >= 4 or not m.size]  # 우연히 맞은 짧은 글자는 무시
    out, pa, pb = [], 0, 0
    for m in ms:
        if (m.b - pb) - (m.a - pa) >= least: out.append((at[pb][0], at[m.b - 1][1], b[pb:m.b]))
        pa, pb = m.a + m.size, m.b + m.size
    return out


def missing(text, hw, least=12):
    """대본에 있는데 안 읽은 말(extras를 거꾸로)"""
    return [z for _, _, z in extras("".join(w for _, _, w in hw), [(0, 0, w) for w in text.split()], least)]


def tighten(v, sr, longest=0.42, keep=0.32):
    """문장 사이 긴 쉼만 줄인다. 말소리는 건드리지 않는다"""
    h = int(sr * 0.01); n = len(v) // h; loud = np.sqrt((v[:n * h].reshape(n, h) ** 2).mean(axis=1)) > 0.006; out, i = [], 0; k = int(keep * 100 / 2)
    on = np.where(loud)[0]; v = v[max(on[0] - 3, 0) * h:(on[-1] + 12) * h]; n = len(v) // h; loud = np.sqrt((v[:n * h].reshape(n, h) ** 2).mean(axis=1)) > 0.006; cut = 0
    while i < n:
        j = i
        while j < n and not loud[j]: j += 1
        if j - i > longest * 100 and j < n: out += [v[cut:(i + k) * h]]; cut = (j - k) * h
        i = max(j, i) + 1
    out.append(v[cut:]); f = int(sr * 0.004)
    for a, b in zip(out, out[1:]): a[-f:] = a[-f:] * np.linspace(1, 0, f); b[:f] = b[:f] * np.linspace(0, 1, f)
    return np.concatenate(out)


def story_from_wav(wav, meta, out_dir, voice="Enceladus"):
    import json
    m = json.load(open(meta, encoding="utf-8")); say = lambda s: " ".join(m["say"].get(w, w) for w in s.split(" ")); sc = m["scenes"]
    cut = [0] + [i + 1 for i, x in enumerate(sc) if x.get("pause")] + [len(sc)]; parts = [" ".join(say(x["voice"]) for x in sc[a:b]) for a, b in zip(cut, cut[1:]) if a < b]
    v, sr = sf.read(wav, dtype="float32"); v = v.mean(axis=1) if v.ndim > 1 else v; t0 = len(v) / sr; v = tighten(v.copy(), sr); total = len(v) / sr
    hw = heard(v, sr); words, rate = align(" ".join(parts), hw, total); print("들린 말:", "".join(w[2] for w in hw)); print(f"{t0:.1f}초 → {total:.1f}초, 일치 {rate:.0%}")
    if rate < 0.8: raise RuntimeError("대본과 다르게 읽었을 수 있음. 소리를 확인할 것")
    more = extras(" ".join(parts), hw)
    if more: raise RuntimeError("대본에 없는 말을 읽음 → 다시 녹음할 것 " + " / ".join(f"{a:.1f}~{b:.1f}초 {t[:40]}" for a, b, t in more))
    i, st = 0, 0.0
    for c, text in enumerate(parts):
        n = len(text.split()); ws = words[i:i + n]; i += n; en = total if i >= len(words) else quiet_point(v, sr, ws[-1][1] - 0.15, words[i][0] + 0.15)
        on = np.where(np.abs(v[int(st * sr):int(en * sr)]) > 0.012)[0]; st = max(st, st + on[0] / sr - 0.06)  # 토막 앞의 빈 소리는 뺀다(쉼은 meta의 pause가 정한다)
        d = os.path.join(out_dir, "_work", f"voice_ch{c:02d}"); os.makedirs(d, exist_ok=True); sf.write(os.path.join(d, "voice.wav"), v[int(st * sr):int(en * sr)], sr)
        json.dump([(max(a - st, 0), min(b, en) - st, w) for a, b, w in ws], open(os.path.join(d, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
        open(os.path.join(d, "source.txt"), "w", encoding="utf-8").write(f'{text}|{m["rate"]}|google:{voice}|{m.get("voice_steps", 16)}'); print(f"토막 {c}: {st:.2f}~{en:.2f}초"); st = en


def longform_from_wavs(wavs, meta, out_dir, groups, voice="Enceladus"):
    """롱폼(1/1): 여러 장을 한 번에 읽힌 소리(wavs)를 장별로 잘라 목소리 저장소에 넣는다. groups = ["0-2", "3-5", …](소리마다 들어 있는 장).
    대본은 meta의 say 표로 숫자를 한글로 바꿔 읽혔고, 화면 자막 낱말은 원래 글자로 돌려놓는다"""
    import json
    from concurrent.futures import ThreadPoolExecutor
    m = json.load(open(meta, encoding="utf-8")); sm = m.get("say", {}); jobs = []
    for w, g in zip(wavs, groups):
        a, b = (int(x) for x in g.split("-")); jobs.append((w, list(range(a, b + 1))))
    assert [c for _, cs in jobs for c in cs] == list(range(len(m["chapters"]))) or len(jobs) < 2, "장이 빠지거나 겹침"

    def one(job):
        wav, cs = job; txt = {c: " ".join(s["voice"].strip() for s in m["chapters"][c]["scenes"]) for c in cs}
        v, sr = sf.read(wav, dtype="float32"); v = v.mean(axis=1) if v.ndim > 1 else v; t0 = len(v) / sr; v = tighten(v.copy(), sr, 0.5, 0.4); total = len(v) / sr
        rms = float(np.sqrt((v[np.abs(v) > 0.01] ** 2).mean())); v = np.clip(v * (10 ** (-20 / 20) / rms), -0.98, 0.98)  # 소리마다 크기를 똑같이 맞춘다
        spoken = " ".join(sm.get(x, x) for c in cs for x in txt[c].split()); hw = heard(v, sr); words, rate = align(spoken, hw, total); more = extras(spoken, hw)
        if more: raise RuntimeError(f"{wav}: 대본에 없는 말을 읽음 → 다시 녹음하거나 그 부분을 잘라낼 것 " + " / ".join(f"{a:.1f}~{b:.1f}초 {t[:40]}" for a, b, t in more))
        if rate < 0.85: raise RuntimeError(f"{wav}: 대본과 다르게 읽었을 수 있음({rate:.0%})")
        i, st, log = 0, 0.0, [f"{os.path.basename(wav)} {t0:.1f}초 → {total:.1f}초, 일치 {rate:.0%}, 글자 {len(spoken) / total:.1f}/초"]
        for c in cs:
            toks = txt[c].split(); ws = words[i:i + len(toks)]; i += len(toks)
            en = total if i >= len(words) else quiet_point(v, sr, ws[-1][1] - 0.1, words[i][0] + 0.1)
            on = np.where(np.abs(v[int(st * sr):int(en * sr)]) > 0.012)[0]; a, b = max(st, st + on[0] / sr - 0.06), min(en, st + on[-1] / sr + 0.15)
            d = os.path.join(out_dir, "_work", f"voice_ch{c:02d}"); os.makedirs(d, exist_ok=True); sf.write(os.path.join(d, "voice.wav"), v[int(a * sr):int(b * sr)], sr)
            json.dump([(max(x - a, 0), max(min(y, b) - a, 0.05), t) for (x, y, _), t in zip(ws, toks)], open(os.path.join(d, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
            open(os.path.join(d, "source.txt"), "w", encoding="utf-8").write(f"{txt[c]}|{m['rate']}|google:{voice}" + (f"|{m['voice_steps']}" if m.get('voice_steps') else "")); log.append(f"  {c}장 {b - a:.1f}초"); st = en
        return "\n".join(log)
    with ThreadPoolExecutor(2) as ex: print("\n".join(ex.map(one, jobs)))


def record(meta, out_dir, groups, voice="Enceladus", only=None, tries=3):
    """롱폼(1/1 자동화): 열쇠로 구글에서 바로 녹음한다 → google_raw/p1.wav …. 대본에 없는 말·다르게 읽은 말이 있으면 스스로 다시 녹음한다.
    이미 통과한 소리는 다시 부르지 않는다(무료 횟수를 아낀다). 끝나면 longform_from_wavs에 그대로 넘긴다"""
    import json
    m = json.load(open(meta, encoding="utf-8")); sm = m.get("say", {}); raw = os.path.join(out_dir, "google_raw"); os.makedirs(raw, exist_ok=True); wavs = []
    for n, g in enumerate(groups, 1):
        a, b = (int(x) for x in g.split("-")); wav = os.path.join(raw, f"p{n}.wav"); done = os.path.join(raw, f"p{n}.ok.txt"); wavs.append(wav)
        text = " ".join(sm.get(w, w) for c in range(a, b + 1) for s in m["chapters"][c]["scenes"] for w in s["voice"].split())
        if re.search(r"[0-9%]", text): raise SystemExit(f"say 표에 없는 숫자가 있음: {re.findall(r'[^ ]*[0-9%][^ ]*', text)[:5]}")
        if (only and n not in only) or (os.path.exists(wav) and os.path.exists(done) and open(done, encoding="utf-8").read() == text): continue
        for k in range(1, tries + 1):
            t = time.time(); v, sr = fetch(text, voice); sf.write(wav, v, sr); hw = heard(v, sr); _, rate = align(text, hw, len(v) / sr); more = extras(text, hw); lost = missing(text, hw)
            print(f"{n}번 소리 {k}번째: {len(v) / sr:.1f}초, 일치 {rate:.0%}, 글자 {len(text) * sr / len(v):.1f}/초, 걸린 시간 {time.time() - t:.0f}초" + "".join(f"\n  없는 말 {x:.1f}~{y:.1f}초 {z[:40]}" for x, y, z in more) + "".join(f"\n  빠진 말 {z[:40]}" for z in lost), flush=True)
            if rate >= 0.9 and not more and not lost: open(done, "w", encoding="utf-8").write(text); break
            os.replace(wav, os.path.join(raw, f"p{n}_bad{k}.wav"))
        else: raise SystemExit(f"{n}번 소리를 {tries}번 녹음했는데도 대본과 다름. 대본을 더 짧게 나눌 것")
    return wavs


def record_story(meta, out_dir, voice="Enceladus", tries=3):
    """이야기형 쇼츠(1/2): 열쇠로 바로 녹음 → google_raw/p1.wav → story_from_wav. 대본과 다르게 읽으면 다시 녹음하고, 통과한 소리는 다시 부르지 않는다"""
    import json
    m = json.load(open(meta, encoding="utf-8")); text = " ".join(m["say"].get(w, w) for x in m["scenes"] for w in x["voice"].split()); raw = os.path.join(out_dir, "google_raw"); os.makedirs(raw, exist_ok=True); wav, done = os.path.join(raw, "p1.wav"), os.path.join(raw, "p1.ok.txt")
    if re.search(r"[0-9%]", text): raise SystemExit("say 표에 없는 숫자가 있음")
    if not (os.path.exists(wav) and os.path.exists(done) and open(done, encoding="utf-8").read() == text):
        for k in range(1, tries + 1):
            v, sr = fetch(text, voice); sf.write(wav, v, sr); hw = heard(v, sr); _, rate = align(text, hw, len(v) / sr); more, lost = extras(text, hw), missing(text, hw); print(f"{os.path.basename(out_dir)} {k}번째: {len(v) / sr:.1f}초, 일치 {rate:.0%}", [x[2][:30] for x in more], [x[:30] for x in lost], flush=True)
            if rate >= 0.9 and not more and not lost: open(done, "w", encoding="utf-8").write(text); break
            os.replace(wav, os.path.join(raw, f"p1_bad{k}.wav"))
        else: raise SystemExit("세 번 녹음했는데도 대본과 다름")
    story_from_wav(wav, meta, out_dir, voice)


def quiet_point(v, sr, a, b):
    """a~b초 사이에서 가장 조용한 곳(초)"""
    h = int(sr * 0.02); xs = range(int(a * sr), max(int(b * sr), int(a * sr) + 1), h); return min(xs, key=lambda x: float((v[max(x - 2 * h, 0):x + 2 * h] ** 2).mean())) / sr


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); ap.add_argument("--wav", nargs="+"); ap.add_argument("--chapters", nargs="+", help="롱폼: 소리마다 들어 있는 장(예: 0-2 3-5)"); ap.add_argument("--record", action="store_true", help="열쇠로 바로 녹음(--chapters와 같이)"); ap.add_argument("--record-story", action="store_true", help="쇼츠: 열쇠로 바로 녹음"); ap.add_argument("--only", type=int, nargs="+", help="이 번호 소리만 녹음하고 끝냄"); ap.add_argument("--meta"); ap.add_argument("--out-dir"); a = ap.parse_args()
    if a.record_story: record_story(a.meta, a.out_dir)
    elif a.record:
        ws = record(a.meta, a.out_dir, a.chapters, only=a.only)
        if not a.only: longform_from_wavs(ws, a.meta, a.out_dir, a.chapters)
    elif a.wav and a.chapters: longform_from_wavs(a.wav, a.meta, a.out_dir, a.chapters)
    elif a.wav: story_from_wav(a.wav[0], a.meta, a.out_dir)
    else: read_key(); print("열쇠 파일 있음(내용은 출력하지 않음)")
