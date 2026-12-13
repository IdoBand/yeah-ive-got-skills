"""Record a single-tab walkthrough from a local Python script defining demonstrate(page)."""

import argparse
import runpy
import shutil
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("walkthrough", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--channel", choices=["chrome", "msedge"], help="use an installed browser")
    args = parser.parse_args()
    if args.output.exists() or args.output.suffix.lower() != ".webm":
        parser.error("choose a new .webm output path")
    demonstrate = runpy.run_path(str(args.walkthrough)).get("demonstrate")
    if not callable(demonstrate):
        parser.error("the walkthrough must define demonstrate(page)")
    size = {"width": 1280, "height": 720}
    with tempfile.TemporaryDirectory(dir=args.output.parent) as staging, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=args.channel)
        try:
            context = browser.new_context(viewport=size, record_video_size=size, record_video_dir=staging)
            page = context.new_page()
            video = page.video
            try:
                demonstrate(page)
            finally:
                context.close()
            with Path(video.path()).open("rb") as recording, args.output.open("xb") as output:
                shutil.copyfileobj(recording, output)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
