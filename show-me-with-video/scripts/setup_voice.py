"""Download and verify the Kokoro model and voice bank for offline narration."""

import hashlib
import shutil
import tempfile
import urllib.request
from pathlib import Path


VOICE_DIR = Path(__file__).resolve().parents[1] / ".voice"
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {
    "kokoro-v1.0.int8.onnx": "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def verified(path, digest):
    if not path.is_file():
        return False
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest() == digest


def main():
    VOICE_DIR.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=VOICE_DIR) as staging:
        for name, digest in FILES.items():
            target = VOICE_DIR / name
            if verified(target, digest):
                continue
            download = Path(staging) / name
            with urllib.request.urlopen(RELEASE + name, timeout=90) as response, download.open("wb") as output:
                shutil.copyfileobj(response, output)
            if not verified(download, digest):
                raise SystemExit(f"Checksum mismatch for {name}. Run setup_voice.py again.")
            download.replace(target)
    print("Kokoro Heart model and voice bank verified.")


if __name__ == "__main__":
    main()
