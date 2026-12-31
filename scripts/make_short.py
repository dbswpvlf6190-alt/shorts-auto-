import argparse
import asyncio
import glob
import math
import os
import shutil
import subprocess
import sys

import json

import edge_tts

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

FPS = 25
W, H = 1080, 1920
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUPERTONIC_DIR = os.path.join(BASE_DIR, "vendor", "supertonic_clone")
SUPERTONIC_PYTHON = os.path.join(SUPERTONIC_DIR, "venv", "Scripts", "python.exe")
# 2026-09-19: 복제 목소리(cloned_voice_style.json)는 발음이 흐려서 사용자가 Supertonic 기본 음성 M3로
# 교체 확정. "--voice cloned"라는 이름은 meta.json/클라우드 루틴 호환 때문에 그대로 두고 가리키는 파일만 바꿈.
# 예전 복제 스타일은 assets/cloned_voice_style.json에 남겨둠(되돌리려면 이 경로만 바꾸면 됨).
CLONED_VOICE_STYLE = os.path.join(BASE_DIR, "assets", "voice_style_M3.json")
VOICE_STEPS = None  # 목소리를 다듬는 횟수. None이면 narrate.py 기본값(6), 클수록 또렷하고 느리다


def fmt_ts(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h:01d}:{m:02d}:{s:05.2f}"


async def tts_with_words(text, voice, audio_out, rate="+0%"):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    words = []
    sentences = []
    with open(audio_out, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 10_000_000
                dur = chunk["duration"] / 10_000_000
                words.append((start, start + dur, chunk["text"]))
            elif chunk["type"] == "SentenceBoundary":
                start = chunk["offset"] / 10_000_000
                dur = chunk["duration"] / 10_000_000
                sentences.append((start, start + dur, chunk["text"]))

    if words:
        return words

    # Korean voices only emit SentenceBoundary, not WordBoundary.
    # Approximate per-word timing by splitting each sentence proportionally by character count.
    pseudo = []
    for s_start, s_end, s_text in sentences:
        tokens = [t for t in s_text.split(" ") if t]
        total_chars = sum(len(t) for t in tokens) or 1
        span = s_end - s_start
        cursor = s_start
        for t in tokens:
            w_dur = span * (len(t) / total_chars)
            pseudo.append((cursor, cursor + w_dur, t))
            cursor += w_dur
    return pseudo


def rate_to_speed(rate):
    """edge-tts 스타일 '+30%' 문자열을 narrate.py의 speed 배율(1.3)로 변환.
    2026-09-06까지 이 변환이 빠져있어서 복제 목소리가 항상 기본값(1.05, 원래 채널 속도인
    1.3배속보다 훨씬 느림)으로만 나갔었음 — 사용자가 "속도가 너무 느려"라고 지적해서 발견."""
    try:
        pct = float(rate.strip().replace("%", ""))
        return round(1 + pct / 100, 3)
    except (ValueError, AttributeError):
        return 1.3


def tts_cloned_voice(text, work_dir, audio_out, rate="+30%"):
    """복제된 목소리(vendor/supertonic_clone)로 나레이션 생성. 별도 venv라 서브프로세스로 호출.
    edge-tts처럼 단어별 타이밍 이벤트가 없어서, narrate.py가 문장 단위로 만들고 그 안에서
    글자 수 비례로 근사한 타이밍을 같이 돌려준다(기존 한국어 fallback과 같은 방식)."""
    text_path = os.path.join(work_dir, "narration_text.txt")
    timing_path = os.path.join(work_dir, "narration_timing.json")
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(text)
    subprocess.run(
        [
            SUPERTONIC_PYTHON, os.path.join(SUPERTONIC_DIR, "narrate.py"),
            "--text-file", text_path,
            "--style", CLONED_VOICE_STYLE,
            "--speed", str(rate_to_speed(rate)),
            "--out-audio", audio_out,
            "--out-timing", timing_path,
        ] + (["--total-step", str(VOICE_STEPS)] if VOICE_STEPS else []),
        check=True,
    )
    with open(timing_path, "r", encoding="utf-8") as f:
        return [tuple(w) for w in json.load(f)]


def group_words(words, max_chars=26, max_dur=4.0):
    """Groups raw (start, end, word) tuples into short phrase groups, keeping per-word timing.
    2026-09-12: 사용자 피드백으로 한 화면에 잘리던 문구를 최대 2문장 분량까지 늘림
    (max_chars 14->26, max_dur 2.2->4.0)."""
    groups = []
    cur = []
    cur_start = None
    cur_chars = 0
    for start, end, word in words:
        w = word.strip()
        if not w:
            continue
        if cur_start is None:
            cur_start = start
        if cur and (cur_chars + len(w) + 1 > max_chars or (end - cur_start) > max_dur):
            groups.append(cur)
            cur = []
            cur_start = start
            cur_chars = 0
        cur.append((start, end, w))
        cur_chars += len(w) + 1
    if cur:
        groups.append(cur)
    return groups


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Malgun Gothic,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,2,2,80,80,340,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def build_plain_text(word_group):
    """2026-09-06: 노란색 카라오케 하이라이트 제거(사용자 피드백) — 그냥 흰색 고정 텍스트."""
    return " ".join(w for _, _, w in word_group)


def write_ass(words, ass_path):
    groups = group_words(words)
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(ASS_HEADER.format(w=W, h=H))
        for group in groups:
            if not group:
                continue
            start, end = group[0][0], group[-1][1]
            text = build_plain_text(group)
            f.write(f"Dialogue: 0,{fmt_ts(start)},{fmt_ts(end)},Caption,,0,0,0,,{text}\n")
    return len(groups)


def run(cmd):
    subprocess.run(cmd, check=True)


def build_image_clip(image_path, out_path, duration):
    """고정 이미지, 줌/움직임 없음(2026-09-06, 사용자 피드백으로 줌인 효과 제거 — 부자연스럽다는 지적).
    컷 지점은 build_broll의 크로스페이드가 부드럽게 이어준다."""
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", image_path,
        "-vf", vf, "-t", str(duration),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
        out_path,
    ]
    run(cmd)


def build_broll(images_dir, total_duration, work_dir, img_dur=4.0, xfade_dur=0.5):
    images = sorted(
        glob.glob(os.path.join(images_dir, "**", "*.png"), recursive=True)
        + glob.glob(os.path.join(images_dir, "**", "*.jpg"), recursive=True)
    )
    if not images:
        raise SystemExit(f"no images found in {images_dir}")

    n_clips = max(math.ceil(total_duration / img_dur), 1)
    clip_paths, clip_durs = [], []
    remaining = total_duration
    for i in range(n_clips):
        dur = min(img_dur, remaining)
        if dur <= 0:
            break
        is_last = (i == n_clips - 1) or (remaining - dur <= 0)
        raw_dur = dur + (0 if is_last else xfade_dur)
        img = images[i % len(images)]
        out_path = os.path.join(work_dir, f"clip_{i:03d}.mp4")
        build_image_clip(img, out_path, raw_dur)
        clip_paths.append(out_path)
        clip_durs.append(raw_dur)
        remaining -= dur

    broll_path = os.path.join(work_dir, "broll.mp4")
    if len(clip_paths) == 1:
        shutil.copy2(clip_paths[0], broll_path)
        return broll_path

    filter_parts = []
    offset = clip_durs[0] - xfade_dur
    prev_label = "0:v"
    for i in range(1, len(clip_paths)):
        out_label = f"v{i}" if i < len(clip_paths) - 1 else "vout"
        filter_parts.append(
            f"[{prev_label}][{i}:v]xfade=transition=fade:duration={xfade_dur}:offset={offset:.3f}[{out_label}]"
        )
        prev_label = out_label
        if i < len(clip_paths) - 1:
            offset += clip_durs[i] - xfade_dur

    cmd = ["ffmpeg", "-y"]
    for p in clip_paths:
        cmd += ["-i", p]
    cmd += [
        "-filter_complex", ";".join(filter_parts),
        "-map", "[vout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
        broll_path,
    ]
    run(cmd)
    return broll_path


def get_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--voice", default="cloned")
    ap.add_argument("--rate", default="+30%")
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--bgm", default=None)
    ap.add_argument("--img-dur", type=float, default=4.0)
    args = ap.parse_args()

    with open(args.script, "r", encoding="utf-8") as f:
        text = f.read().strip()

    work_dir = args.work or os.path.join(os.path.dirname(args.out), "_work")
    os.makedirs(work_dir, exist_ok=True)

    if args.voice == "cloned":
        audio_path = os.path.join(work_dir, "voice.wav")
        print("1/4 generating voice (cloned voice)...")
        words = tts_cloned_voice(text, work_dir, audio_path, args.rate)
    else:
        audio_path = os.path.join(work_dir, "voice.mp3")
        print("1/4 generating voice (edge-tts)...")
        words = asyncio.run(tts_with_words(text, args.voice, audio_path, args.rate))

    ass_path = os.path.join(work_dir, "captions.ass")
    n = write_ass(words, ass_path)
    print(f"   captions: {n} lines")

    total_duration = get_duration(audio_path)
    print(f"2/4 voice duration: {total_duration:.1f}s")

    print("3/4 building broll from images...")
    broll_path = build_broll(args.images, total_duration, work_dir, args.img_dur)

    print("4/4 muxing final video...")
    ass_escaped = ass_path.replace("\\", "/").replace(":", "\\:")

    if args.bgm and os.path.exists(args.bgm):
        cmd = [
            "ffmpeg", "-y",
            "-i", broll_path, "-i", audio_path, "-i", args.bgm,
            "-filter_complex",
            f"[1:a]volume=1.0[voice];[2:a]volume=0.15[bgm];[voice][bgm]amix=inputs=2:duration=first[aout];"
            f"[0:v]ass='{ass_escaped}'[vout]",
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
            args.out,
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-i", broll_path, "-i", audio_path,
            "-vf", f"ass='{ass_escaped}'",
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
            args.out,
        ]
    run(cmd)
    print(f"done: {args.out}")


if __name__ == "__main__":
    main()
