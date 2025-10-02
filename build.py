import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
BUILD = DIST / "build"
ZIP = DIST / "sqs_to_email_lambda.zip"


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    BUILD.mkdir(parents=True, exist_ok=True)
    # Copy source
    shutil.copytree(ROOT / "sqs_to_email_lambda", BUILD / "sqs_to_email_lambda")
    # Install runtime deps
    subprocess.check_call([
        "python", "-m", "pip", "install", "-r", str(ROOT / "requirements-runtime.txt"), "-t", str(BUILD), "--no-cache-dir"
    ])
    # Remove caches
    for p in BUILD.rglob("__pycache__"):
        shutil.rmtree(p)
    if ZIP.exists():
        ZIP.unlink()
    shutil.make_archive(ZIP.with_suffix(""), "zip", BUILD)
    print(f"Built artifact at {ZIP}")


if __name__ == "__main__":
    build()
