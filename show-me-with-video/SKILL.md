---
name: show-me-with-video
description: Record a narrated demonstration of a feature, layout, component lifecycle, or workflow, with optional synchronized captions. For viewport-only capture in web apps, use Playwright. For an entire browser or desktop app window, use FFmpeg with automatic platform detection on Windows, Linux, and macOS.
---

# Show Me with Video

Deliver a playable MP4 that answers the user's question through a demonstration. If the request includes implementation, finish the change and build, reload, or restart the app before recording. Choose actions that make the requested behavior visible. For a layout question, show where the control sits. For a request lifecycle, show the triggering action, loading state, and result. Verify any claims about internal behavior against the implementation or a trace.

## Check prerequisites

Run the commands below from the skill directory. Keep walkthrough scripts, cues, and recordings in the calling project's scratch directory. Substitute their paths in the commands below and choose fresh output filenames.

Check the installed tools first. Install missing prerequisites for the chosen capture method using the host's package manager. Use Python 3.11+ with pip and an FFmpeg build that provides `ffmpeg` and `ffprobe` on PATH with libx264, AAC, and mov_text support. Install FFmpeg with `winget install --id Gyan.FFmpeg -e` on Windows, `brew install ffmpeg` on macOS, or the distribution's `ffmpeg` package on Linux. Verify both commands are available.

Use Kokoro Heart (`af_heart`) for all narration. On first use, install the runtime and download the model and voice bank into the ignored `.voice` directory. The setup script verifies both downloads against SHA-256 checksums. Speech runs offline after setup.

```sh
python -m pip install --target .voice/packages kokoro-onnx==0.6.1
python scripts/setup_voice.py
python scripts/check_media.py
```

The check synthesizes a line with Heart and verifies the exported video, audio, and subtitle tracks. If setup is incomplete, repair it before rendering.

**Scripted browser capture** uses Python Playwright, its recording helper, and Chromium. Install with `python -m pip install playwright` and `python -m playwright install chromium`. For an installed Chrome or Edge browser, pass `--channel chrome` or `--channel msedge`. If Playwright reports a missing FFmpeg helper, run `python -m playwright install ffmpeg`. [Playwright video documentation](https://playwright.dev/python/docs/videos)

## Record the walkthrough

If you already have a recording, go directly to narration and export. For web apps, use Playwright MCP when available to identify controls by their visible labels.

### Web app viewport only — Playwright

For a single-tab web flow, write a local walkthrough defining `demonstrate(page)`, navigate to the actual app, perform the actions, and wait for the expected result. Navigation across pages in the same tab is supported. Leave enough time for the viewer to see each change and hear its narration.

```sh
python scripts/record_browser.py walkthrough.py capture.webm
```

### Entire browser or desktop app window — FFmpeg

The recorder detects the operating system and Linux display session automatically. Check the matching prerequisites.

| Platform | Requirements and window selection |
| --- | --- |
| Windows | FFmpeg with `gfxcapture` and the `hwnd` option. Match a unique visible window by title. |
| Linux with X11 | A running X display, `xdotool`, and FFmpeg with `x11grab` and `window_id`. Match a unique visible window by title. Window manager decorations may be excluded. |
| Linux with Wayland | A window-capable XDG ScreenCast portal, PipeWire, Python `dbus` and `gi`, and GStreamer with `gst-launch-1.0`, `pipewiresrc`, `videoconvert`, `videorate`, and `y4menc`. The title is a prompt. The user selects the window in the system picker. Start actions after selection. |
| macOS 15+ | Swift command-line tools with the macOS 15 SDK or newer. Grant Screen Recording permission to the host app. ScreenCaptureKit matches the window by title and records it for FFmpeg encoding. Allow time for Swift startup. |

Open the app in a visible, restored window. For a browser, use headed mode so tabs and the address bar appear. Choose a unique portion of the window title and enough time for the actions and final result.

```sh
python scripts/record_window.py --title "<unique window title>" --seconds 15 window.mp4
```

Run the recorder concurrently with the walkthrough. Perform the actions while recording, keep the window open at a fixed size, and wait for the recorder to finish. It follows the selected window across title changes. Separate popup windows are outside the capture. Use `window.mp4` as the renderer input and choose a different output filename.

## Narrate and export

Review the recording and write a UTF-8 JSON array of cues in playback order. Each object needs an `at` field with the numeric start time in seconds from the beginning of the footage and a `text` field with the spoken line. Time each line to the visible action or its consequence.

Render the recording and cues together:

```sh
python scripts/render.py capture.webm cues.json walkthrough.mp4 --captions
```

The renderer accepts WebM, MP4, and MKV recordings. The output audio is the English voice-over. The optional subtitle track uses the spoken text and measured duration of each line. Omit `--captions` for a video with narration alone. If a cue overlaps the next one or extends beyond the footage, shorten the line, adjust the timing, or record a longer hold.

Check the opening, the key interaction, and the final state in the exported MP4. Check that each line describes what is on screen, and that captions can be selected when requested. Share the finished video. Zoom and highlight effects are reserved for a later version.
