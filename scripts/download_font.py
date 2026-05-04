"""Download DejaVu Sans TTF files into /fonts/.

Idempotent and stdlib-only. Run from the project root:

    python scripts/download_font.py

Re-running after a successful download is a no-op.
"""

import sys
import urllib.error
import urllib.request
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = PROJECT_ROOT / "fonts"
MIN_BYTES = 100_000

FONT_URLS: dict[str, str] = {
    "DejaVuSans.ttf": (
        "https://cdn.jsdelivr.net/npm/dejavu-fonts-ttf@2.37.3/ttf/DejaVuSans.ttf"
    ),
    "DejaVuSans-Bold.ttf": (
        "https://cdn.jsdelivr.net/npm/dejavu-fonts-ttf@2.37.3/ttf/DejaVuSans-Bold.ttf"
    ),
}


def main() -> int:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)

    downloaded = 0
    skipped = 0

    for filename, url in FONT_URLS.items():
        target = FONTS_DIR / filename

        if target.is_file() and target.stat().st_size >= MIN_BYTES:
            print(f"  ok      {filename}  ({target.stat().st_size} bytes, already present)")
            skipped += 1
            continue

        print(f"  fetch   {filename}  <-  {url}")
        try:
            urllib.request.urlretrieve(url, target)
        except urllib.error.URLError as exc:
            print(f"ERROR: download failed for {filename}: {exc}", file=sys.stderr)
            return 1

        size = target.stat().st_size
        if size < MIN_BYTES:
            print(
                f"ERROR: {filename} downloaded but is only {size} bytes "
                f"(expected >= {MIN_BYTES})",
                file=sys.stderr,
            )
            return 1

        print(f"  done    {filename}  ({size} bytes)")
        downloaded += 1

    print(f"Summary: downloaded {downloaded}, skipped {skipped} (already present)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
