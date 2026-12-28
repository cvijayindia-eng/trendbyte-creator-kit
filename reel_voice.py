"""Offline Tamil cartoon voiceover for original, silent MP4 footage.
Requires espeak-ng, ffmpeg, ffprobe. This is synthetic speech, not a neural AI
voice or the proprietary CapCut Trickster effect. Review pronunciation and sync.
Example JSON: [{"start":0.1,"end":3.4,"character":"cat","text":"வணக்கம் நண்பா!"}]
Run: python reel_voice.py --video silent.mp4 --dialogue lines.json --out voiced.mp4 --rights-confirmed
Never upload credentials, private footage or private dialogue to a public repo.
"""
import argparse
import json
import math
import pathlib
import shutil
import subprocess
import tempfile
import wave

CHARACTERS = {"cat": (82, 165), "duck": (96, 185), "alarm": (30, 160)}


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def validate(lines, duration):
    if not isinstance(lines, list) or not 1 <= len(lines) <= 40:
        raise ValueError("Supply between 1 and 40 timed lines")
    last = 0.0
    for line in lines:
        start, end = float(line["start"]), float(line["end"])
        if not (math.isfinite(start) and math.isfinite(end) and last <= start < end <= duration):
            raise ValueError("Lines must be ordered, non-overlapping, and inside the video")
        if line["character"] not in CHARACTERS:
            raise ValueError("Unknown character; use cat, duck or alarm")
        if not isinstance(line["text"], str) or not 1 <= len(line["text"].strip()) <= 300:
            raise ValueError("Every dialogue line needs 1-300 characters")
        last = end
    return lines


def dub(video, lines, output):
    if any(not shutil.which(tool) for tool in ("espeak-ng", "ffmpeg", "ffprobe")):
        raise RuntimeError("Install espeak-ng and FFmpeg first")
    meta = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)))
    if any(s["codec_type"] == "audio" for s in meta["streams"]):
        raise ValueError("Input must be silent; existing audio is never overwritten")
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    duration = float(meta["format"]["duration"])
    if not 0 < duration <= 90 or v["width"] * 16 != v["height"] * 9:
        raise ValueError("Use a 9:16 video of at most 90 seconds")
    validate(lines, duration)
    if output.exists() or video.resolve() == output.resolve():
        raise ValueError("Choose a new output path")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        rate = 44100
        samples = bytearray(round(duration * rate) * 2)
        for i, line in enumerate(lines):
            pitch, speed = CHARACTERS[line["character"]]
            raw, pcm = tmp / f"raw{i}.wav", tmp / f"pcm{i}.wav"
            subprocess.run(["espeak-ng", "-v", "ta", "-p", str(pitch), "-s", str(speed), "-w", str(raw), "--stdin"], input=line["text"], text=True, check=True)
            run("ffmpeg", "-v", "error", "-i", str(raw), "-ac", "1", "-ar", str(rate), "-c:a", "pcm_s16le", str(pcm))
            with wave.open(str(pcm), "rb") as f:
                data = f.readframes(f.getnframes())
            start = round(float(line["start"]) * rate) * 2
            limit = round(float(line["end"]) * rate) * 2
            if start + len(data) > limit:
                raise ValueError(f"Dialogue line {i+1} needs more time; revise the timing or shorten it")
            samples[start:start + len(data)] = data
        sound = tmp / "voice.wav"
        with wave.open(str(sound), "wb") as f:
            f.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            f.writeframes(samples)
        run("ffmpeg", "-v", "error", "-n", "-i", str(video), "-i", str(sound), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-t", str(duration), "-movflags", "+faststart", str(output))
        run("ffmpeg", "-v", "error", "-i", str(output), "-f", "null", "-")
    print("Voiceover draft ready. Listen, verify dialogue timing, then review before upload.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=pathlib.Path, required=True)
    parser.add_argument("--dialogue", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--rights-confirmed", action="store_true", required=True)
    args = parser.parse_args()
    dub(args.video, json.loads(args.dialogue.read_text(encoding="utf-8")), args.out)


if __name__ == "__main__":
    main()
