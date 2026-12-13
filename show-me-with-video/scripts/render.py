"""Turn a screen recording and timed English narration cues into an MP4."""

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from setup_voice import VOICE_DIR


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True).stdout


def ffmpeg(*args, cwd):
    run("ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", *args, cwd=cwd)


def duration(path):
    data = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v:0",
                          "-show_entries", "stream=duration:format=duration", "-of", "json", path))
    if not data["streams"]:
        raise ValueError("The recording has no video stream.")
    return float(data["streams"][0].get("duration", data["format"].get("duration", "nan")))


def timestamp(seconds):
    hours, remainder = divmod(round(seconds * 1000), 3600000)
    minutes, remainder = divmod(remainder, 60000)
    seconds, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def write_narration(work, cues, length):
    if not isinstance(cues, list) or not cues:
        raise ValueError("Supply a JSON array containing at least one narration cue.")
    sys.path.insert(0, str(VOICE_DIR / "packages"))
    try:
        from kokoro_onnx import Kokoro
        import numpy as np
    except ImportError as error:
        raise ValueError(f"Install the Heart dependencies as described in SKILL.md. {error}") from error
    model = VOICE_DIR / "kokoro-v1.0.int8.onnx"
    voices = VOICE_DIR / "voices-v1.0.bin"
    if not model.is_file() or not voices.is_file():
        raise ValueError("Missing Kokoro files. Run python scripts/setup_voice.py from the skill directory.")
    engine = Kokoro(str(model), str(voices))
    rate = 24000
    cursor = 0
    captions = []
    with wave.open(str(work / "narration.wav"), "wb") as track:
        track.setparams((1, 2, rate, 0, "NONE", ""))
        for number, cue in enumerate(cues, 1):
            start = cue.get("at") if isinstance(cue, dict) else None
            if type(start) not in (int, float) or not math.isfinite(start) or not 0 <= start < length:
                raise ValueError(f"Cue {number} needs a start time within the recording.")
            if not isinstance(cue.get("text"), str) or not cue["text"].strip():
                raise ValueError(f"Cue {number} needs narration text.")
            text = " ".join(cue["text"].split())
            frame = round(start * rate)
            if frame < cursor:
                raise ValueError(f"Cue {number} starts too soon. Start it at or after {cursor / rate:.3f}s.")
            samples, sample_rate = engine.create(text, voice="af_heart", speed=0.99, lang="en-us")
            if sample_rate != rate or not len(samples) or not np.isfinite(samples).all():
                raise ValueError(f"Invalid speech for cue {number}. Check its narration text.")
            peak = np.max(np.abs(samples))
            if not peak:
                raise ValueError(f"Cue {number} produced silence. Check its narration text.")
            while cursor < frame:
                count = min(rate, frame - cursor)
                track.writeframesraw(bytes(count * 2))
                cursor += count
            cursor += len(samples)
            if cursor / rate > length:
                raise ValueError(f"Cue {number} needs footage through {cursor / rate:.3f}s.")
            track.writeframesraw((samples * (29000 / peak)).astype("<i2").tobytes())
            captions.append(f"{number}\n{timestamp(start)} --> {timestamp(cursor / rate)}\n{text}\n")
    (work / "captions.srt").write_text("\n".join(captions), encoding="utf-8")


def render(source, cues, target, captions, work):
    if target.suffix.lower() != ".mp4" or target.exists():
        raise ValueError("Choose a new .mp4 output path.")
    length = duration(source)
    if not math.isfinite(length) or length <= 0:
        raise ValueError("The recording must have a known positive duration.")
    write_narration(work, cues, length)
    subtitle_input = ["-i", "captions.srt"] if captions else []
    subtitle_track = ["-map", "2:s:0", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"] if captions else []
    ffmpeg("-i", source.resolve(), "-i", "narration.wav", *subtitle_input,
           "-map", "0:v:0", "-map", "1:a:0", *subtitle_track,
           "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-movflags", "+faststart", "finished.mp4", cwd=work)
    with (work / "finished.mp4").open("rb") as video, target.open("xb") as output:
        shutil.copyfileobj(video, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("cues", type=Path, help="UTF-8 JSON array of {at: seconds, text: narration}")
    parser.add_argument("output", type=Path)
    parser.add_argument("--captions", action="store_true", help="include a selectable English subtitle track")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
        cues = json.loads(args.cues.read_text(encoding="utf-8-sig"))
        render(args.recording, cues, args.output, args.captions, Path(directory).resolve())


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.stderr.decode(errors="replace").strip() or str(error))
    except (ValueError, OSError) as error:
        sys.exit(str(error))
