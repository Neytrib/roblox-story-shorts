#!/usr/bin/env python3
"""Finish a captioned short with Python 3.9+, ffmpeg and ffprobe on PATH."""

import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile


def check(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    result = subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace")
    check(result.returncode == 0, result.stderr[-1500:] or f"{args[0]} failed")
    return result.stdout if args[0] == "ffprobe" else result.stderr


def probe(path, kind, stereo=False):
    data = run("ffprobe", "-v", "error", "-count_packets", "-show_streams", "-of", "json", path)
    tracks = json.loads(data)["streams"]
    matches = [t for t in tracks if t["codec_type"] == kind]
    check(len(matches) == 1, f"{path}: expected one {kind} stream")
    track = matches[0]
    duration = float(track.get("duration", 0))
    check(math.isfinite(duration) and duration > 0, f"{path}: need a known duration")
    if kind == "video":
        check(track["codec_name"] == "h264" and (track["width"], track["height"]) == (1080, 1920)
              and all(Fraction(track[k]) == 30 for k in ("avg_frame_rate", "r_frame_rate")),
              f"{path}: need 1080x1920 H.264 at constant 30 fps")
        check(not any(t.get("rotation") for t in track.get("side_data_list", [])),
              f"{path}: bake rotation into the picture first")
    else:
        check(track["sample_rate"] == "48000" and track["channels"] in ([2] if stereo else [1, 2]),
              f"{path}: need 48 kHz {'stereo' if stereo else 'mono or stereo'} audio")
    return duration, track, tracks


def timestamp(ms):
    seconds, ms = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def wrap(text):
    """Balance two subtitle lines at a word boundary, keeping hyphenated words intact."""
    if len(text) <= 32 or " " not in text:
        return [text]
    spaces = (i for i, c in enumerate(text) if c == " ")
    cut = min(spaces, key=lambda i: abs(2 * i + 1 - len(text)))
    return [text[:cut], text[cut + 1:]]


def captions(path, voice, duration):
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    check(isinstance(rows, list) and rows, "Need a nonempty list of [start, end, word]")
    cues = []
    prev_start, prev_end = -1, 0
    for i, row in enumerate(rows, 1):
        error = f"Invalid word {i}: {row!r}"
        check(isinstance(row, list) and len(row) == 3, error)
        start, end, word = row
        check(all(type(t) in (int, float) and math.isfinite(t) for t in (start, end))
              and 0 <= start < end <= min(duration, voice) + 0.000001, error)
        check(isinstance(word, str) and word.strip() and len(word.strip().split()) == 1, error)
        start, end = round(start * 1000), round(end * 1000)
        check(prev_start < start < end and end > prev_end and start >= prev_end - 50, error)
        word = word.strip()
        if cues:
            first, _, text = cues[-1]
            attach = text.endswith(("(", "“", "‘")) or re.match(r"^[.,!?;:%…)”’]|^(?:n?'t|'s|'d|'ll|'re|'ve|'m)$", word)
            joined = text + ("" if attach else " ") + word
            split = (start - prev_end >= 450 or end - first > 3000 or len(joined.split()) > 8
                     or max(map(len, wrap(joined))) > 32
                     or (len(text.split()) >= 5 and word.lower() in {"to", "but", "and", "because", "when"}
                         and i < len(rows) - 1)
                     or re.search(r"""[.!?…]["'’”)]*$""", text))
            if not split or attach:
                cues[-1] = (first, end, joined)
            else:
                cues.append((start, end, word))
        else:
            cues.append((start, end, word))
        prev_start, prev_end = start, end

    output = []
    for i, (start, end, text) in enumerate(cues, 1):
        stop = cues[i][0] if i < len(cues) else round(duration * 1000)
        end = min(stop, max(start + 850, end + 140))
        lines = wrap(text)
        if len(text) * 1000 > 22 * (end - start) or max(map(len, lines)) > 32:
            print(f"Review cue {i} for readability: {text}")
        output.extend([str(i), f"{timestamp(start)} --> {timestamp(end)}", *lines, ""])
    print(f"{len(cues)} cues, {duration - prev_end / 1000:.3f}s after the final word")
    return "\n".join(output) + "\n", prev_end / 1000


FF = ("ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-xerror", "-n")
METER = "silencedetect=n=-50dB:d=0.5,ebur128=peak=true:framelog=verbose"


def measure(path, duration, final=False):
    video = ["-vf", "blackdetect=d=0.15,freezedetect=n=-50dB:d=0.6"] if final else ["-vn"]
    log = run(*FF, "-i", path, *video, "-af",
              f"aformat=channel_layouts=stereo,atrim=end={duration},{METER}", "-f", "null", "-")
    loudness = re.findall(r"I:\s*([-\d.inf]+) LUFS", log)
    peaks = re.findall(r"Peak:\s*([-\d.inf]+) dBFS", log)
    check(loudness and peaks, f"{path}: could not read EBU R128 measurements")
    level, peak = float(loudness[-1]), float(peaks[-1])
    print(f"{path.name}: {level:.1f} LUFS, {peak:.1f} dBTP")
    check(peak > -50, f"{path}: silent or extremely quiet")
    if final:
        for line in log.splitlines():
            if re.search(r"black_start:|freeze_(start|end):|silence_(start|end):", line):
                print("Review:", line.split("] ")[-1])
        ends = re.findall(r"silence_end:\s*([\d.]+)", log)
        check(not ends or float(ends[-1]) < duration - 0.025, "At least 0.5s of silence at end")
        check(peak < 0, "Decoded AAC reaches 0 dBTP. Lower the limiter ceiling.")
        if not -19 <= level <= -13 or peak > -1:
            print("Review final loudness and peak before delivery.")
    return level, peak


def audio_graph(inputs, duration, last_word):
    # Fixed gains preserve pauses. Measure the same stereo conversion and cut used below.
    filters = []
    for index, (role, path) in enumerate(inputs.items(), 1):
        level, peak = measure(path, duration)
        target = {"voice": -16, "music": -29, "effects": -25, "mix": -16}[role]
        gain = min(18, target - level, (-9 if role == "effects" else 3) - peak)
        fade = min(duration / 4, 0.3 if role == "music" else 0.04)
        if role in ("voice", "mix"):
            fade = min(fade, duration - last_word)
        chain = (f"[{index}:a:0]aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,"
                 f"atrim=end={duration},volume={gain:.3f}dB,apad=whole_len={round(duration * 48000)}")
        if fade >= 0.001:
            chain += f",afade=t=out:st={duration - fade}:d={fade}"
        filters.append(chain + f"[{role}]")
    if "mix" in inputs:
        source = "[mix]"
    else:
        filters.extend(["[voice]asplit[dialog][key]",
                        "[music][key]sidechaincompress=threshold=0.085:ratio=3:attack=12:release=230[bed]"])
        fx = "[effects]" if "effects" in inputs else ""
        source = f"[dialog][bed]{fx}amix=inputs={len(inputs)}:normalize=0,"
    filters.append(source + "aresample=192000,alimiter=limit=0.75:level=0:latency=1,aresample=48000[out]")
    return ";".join(filters)


def finish(args):
    picture = args.picture.absolute()
    movie, subs = (Path(args.title + ext).absolute() for ext in (".mp4", ".en.srt"))
    for out in (movie, subs):
        check(not os.path.lexists(out), f"Refusing to overwrite {out}")
    duration, original, tracks = probe(picture, "video")
    check(not any(t["codec_type"] == "audio" for t in tracks), "Remove audio from picture first")
    if args.mix:
        check(not (args.voice or args.music or args.effects), "Use --mix alone or supply stems")
        inputs = {"mix": args.mix}
    else:
        inputs = {"voice": args.voice or Path("voice.wav"), "music": args.music or Path("music.wav")}
        if args.effects:
            inputs["effects"] = args.effects
    inputs = {k: v.absolute() for k, v in inputs.items()}
    for role, path in inputs.items():
        length, _, _ = probe(path, "audio", stereo=role == "mix")
        if role in ("voice", "mix"):
            check(length <= duration + 0.000001, f"Extend picture to {length:.6f}s to keep all {role} audio")
            voice = length
        if role in ("music", "mix"):
            check(length + 0.000001 >= duration - 1 / 30, f"{role} must cover {duration:.3f}s of picture")
    srt, last_word = captions(args.words, voice, duration)
    graph = audio_graph(inputs, duration, last_word)
    with tempfile.TemporaryDirectory(dir=movie.parent) as folder:
        temp = Path(folder) / movie.name
        temp_subs = Path(folder) / subs.name
        temp_subs.write_text(srt, encoding="utf-8")
        sources = [arg for path in inputs.values() for arg in ("-i", path)]
        run(*FF, "-i", picture, *sources, "-filter_complex", graph, "-map", "0:v:0", "-map", "[out]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", temp)
        video, exported, _ = probe(temp, "video")
        audio, encoded, _ = probe(temp, "audio", stereo=True)
        check(abs(video - duration) < 0.001 and original["nb_read_packets"] == exported["nb_read_packets"]
              and encoded["codec_name"] == "aac" and abs(audio - video) <= 1 / 30 + 0.000001,
              "Unexpected export duration, frame count or audio format")
        measure(temp, video, final=True)
        # Same-volume links create each name exclusively, even if a second run races us.
        os.link(temp_subs, subs)
        try:
            os.link(temp, movie)
        except OSError:
            subs.unlink()
            raise
    print(f"{movie} ({video:.3f}s, {exported['nb_read_packets']} frames)\n{subs}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, epilog=(
        "Use audio-free 1080x1920 30 fps H.264 MP4 and 48 kHz mono/stereo stems aligned at zero. "
        "Voice must fit the picture. Music and stereo premix may end at most one frame early. "
        "Long music and effects are trimmed. A premix including speech must fit the picture. "
        "Words must fit speech, allowing up to 50 ms overlap. Leave room for the final syllable. "
        "Exports with at least 0.5s trailing silence fail."))
    cli.add_argument("title", help="output path stem for .mp4 and .en.srt (no overwrite)")
    cli.add_argument("--picture", type=Path, default=Path("picture.mp4"), help="default picture.mp4")
    cli.add_argument("--words", type=Path, default=Path("words.json"), help="words.json [[start_s,end_s,word],...]")
    cli.add_argument("--voice", type=Path, help="default voice.wav")
    cli.add_argument("--music", type=Path, help="default music.wav")
    cli.add_argument("--effects", type=Path, help="optional synchronized effects")
    cli.add_argument("--mix", type=Path, help="full stereo mix including speech, replaces all stems")
    try:
        finish(cli.parse_args())
    except (OSError, ValueError, KeyError, ZeroDivisionError, OverflowError) as exc:
        cli.exit(1, f"finish: {exc}\n")
