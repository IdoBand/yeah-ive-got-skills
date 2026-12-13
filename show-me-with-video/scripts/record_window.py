"""Record one application window on Windows, Linux, or macOS."""

import argparse
import ctypes
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def windows_handle(title):
    user = ctypes.windll.user32
    matches = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def collect(handle, _):
        window = ctypes.c_void_p(handle)
        if user.IsWindowVisible(window) and not user.IsIconic(window):
            name = ctypes.create_unicode_buffer(user.GetWindowTextLengthW(window) + 1)
            user.GetWindowTextW(window, name, len(name))
            if title.casefold() in name.value.casefold():
                matches.append(handle)
        return True

    user.EnumWindows(collect, 0)
    if len(matches) != 1:
        raise ValueError(f"Found {len(matches)} visible windows. Specify a unique part of the window title.")
    return matches[0]


def x11_input(title):
    display = os.environ.get("DISPLAY")
    if not display:
        raise ValueError("Window capture requires an active graphical session.")
    result = subprocess.run(
        ["xdotool", "search", "--onlyvisible", "--name", "--", re.escape(title)],
        text=True, stdout=subprocess.PIPE,
    )
    handles = result.stdout.split()
    if result.returncode or len(handles) != 1 or int(handles[0]) <= 0:
        raise ValueError(f"Found {len(handles)} X11 windows. Specify a unique visible window title.")
    return ["-f", "x11grab", "-framerate", "30", "-window_id", handles[0], "-i", display]


def encode(inputs, seconds, clip, stdin=None, *, hardware_filter=None):
    filters = "pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p"
    video = ["-vf", filters]
    if hardware_filter:
        video = ["-filter_complex", f"{hardware_filter},hwdownload,format=bgra,{filters}"]
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", *inputs, *video,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-r", "30",
        "-t", str(seconds), clip,
    ]
    subprocess.run(command, stdin=stdin, check=True, timeout=seconds + 10)


def capture(title, seconds, clip):
    if sys.platform == "win32":
        handle = windows_handle(title)
        encode([], seconds, clip, hardware_filter=f"gfxcapture=hwnd={handle}:capture_border=1:max_framerate=30")
    elif sys.platform == "darwin":
        helper = Path(__file__).with_name("record_macos.swift")
        source = clip.with_name("window.mp4")
        subprocess.run(["swift", helper, title, str(seconds), source], check=True, timeout=seconds + 90)
        encode(["-i", source], seconds, clip)
    elif sys.platform == "linux":
        session = os.environ.get("XDG_SESSION_TYPE", "").lower()
        if session == "wayland" or (session != "x11" and os.environ.get("WAYLAND_DISPLAY")):
            from wayland import window_frames
            with window_frames(title) as frames:
                encode(["-f", "yuv4mpegpipe", "-i", "pipe:0"], seconds, clip, frames)
        else:
            encode(x11_input(title), seconds, clip)
    else:
        raise ValueError(f"Unsupported window capture platform: {sys.platform}")


def record(title, seconds, output):
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        clip = Path(directory) / "capture.mp4"
        try:
            capture(title, seconds, clip)
        except subprocess.TimeoutExpired as error:
            raise ValueError("Capture stalled. Keep the window open and restored throughout the demo.") from error
        probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                         "-show_entries", "stream=duration", "-of", "csv=p=0", clip])
        duration = float(probe.strip() or 0)
        if not math.isfinite(duration) or duration < max(seconds - 0.25, seconds * 0.9):
            raise ValueError("The recording ended early. Keep the target window visible throughout capture.")
        # Create the file in its destination so it inherits the folder's permissions.
        with clip.open("rb") as source, output.open("xb") as target:
            shutil.copyfileobj(source, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True, help="unique title substring, or picker prompt on Wayland")
    parser.add_argument("--seconds", type=float, required=True, help="recording duration")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not args.title.strip() or not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("supply a window title and a positive duration in seconds")
    if args.output.exists() or args.output.suffix.lower() != ".mp4":
        parser.error("choose a new .mp4 output path")
    try:
        record(args.title, args.seconds, args.output)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    except subprocess.CalledProcessError as error:
        parser.error(f"{error.cmd[0]} failed. Check the capture prerequisites and selected window.")


if __name__ == "__main__":
    main()
