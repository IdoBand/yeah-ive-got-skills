# yeah-ive-got-skills

Agent Skills 

## [yeah-ive-got-skills](yeah-ive-got-skills/SKILL.md)

A skill that helps coding agents discover and use the other skills in this repository.

## [generate-pdf](generate-pdf/SKILL.md)

Create a PDF from scratch or use an existing template. Check the text and
links, then review every page for layout issues.

**Prerequisites** — Python 3 and `PyMuPDF`.

## [plan-mode](plan-mode/SKILL.md)

Investigate and plan through back-and-forth discussion, recording decisions,
rationale, and implementation steps in a Markdown file before starting work.

## [watch-video](watch-video/SKILL.md)

Frames, transcript, and OCR from a video URL or local file, so Claude answers
from both what's said and what's shown.

**Prerequisites** — Python, `ffmpeg`, `tesseract`, `faster-whisper`, `pytesseract`,
and `Pillow`. Online videos also require `yt-dlp` and Deno.

**Credits** — design borrowed from [bradautomates/claude-video](https://github.com/bradautomates/claude-video) (MIT, © 2026 Bradley Bonanno); independent reimplementation, no upstream code reused.

## [show-me-with-video](show-me-with-video/SKILL.md)

Record the screen and automatically add a voice-over that explains each
step as it happens. Show off a new feature or turn a complex process into
a video tutorial with optional synchronized captions.

**Prerequisites** — Python 3.11+, `ffmpeg`, `ffprobe`, and `kokoro-onnx` with
the Heart voice. Viewport recording also requires Playwright and a browser.

**Compatibility** — Windows, macOS, and Linux (X11 or Wayland). On macOS,
full-window recording requires macOS 15 or later.

## [create-mermaid-diagrams](create-mermaid-diagrams/SKILL.md)

Draws a workflow, architecture, sequence, or state machine as Mermaid in a `.md`
previewed in the editor.


## [migrate-to-codex](migrate-to-codex/SKILL.md)

Convert Claude Code projects to Codex, preserving shared instruction symlinks
and auditing references across skills and supporting files.

**Credits** — enhanced copy of OpenAI's [migrate-to-codex](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/migrate-to-codex), retaining its original name and [Apache 2.0 license](migrate-to-codex/LICENSE.txt). Local enhancements and pinned upstream version are documented in the skill.


## [temp-dir](temp-dir/SKILL.md)

Keep disposable working files in the Git project's root `temp/` directory,
with a tracked `.gitignore` that excludes temporary contents.
