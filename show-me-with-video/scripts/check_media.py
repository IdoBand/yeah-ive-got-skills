"""Check the local voice, codecs, subtitle muxer, and probe using a short render."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from render import ffmpeg, render, run


def main():
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        source = work / "source.mkv"
        ffmpeg("-f", "lavfi", "-i", "color=size=64x64:duration=3", "-c:v", "libx264", source, cwd=work)
        target = work / "check.mp4"
        render(source, [{"at": 0, "text": "Ready."}], target, True, work)
        streams = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_name",
                                 "-of", "json", target))["streams"]
        if [stream["codec_name"] for stream in streams] != ["h264", "aac", "mov_text"]:
            sys.exit("Unexpected video, voice, or subtitle format.")
    print("Passed: Kokoro Heart, H.264 video, AAC narration, MP4 captions, and ffprobe.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.stderr.decode(errors="replace").strip() or str(error))
    except (ValueError, OSError) as error:
        sys.exit(str(error))
