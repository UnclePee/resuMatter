"""Driver: parse YAML content files, render via FPDF2, write the PDFs.

Run from the project root:

    python -m src.generator

Produces both `output/resume.pdf` and `output/coverletter.pdf` in one run.
Sequential, fail-fast: a parse error in either file aborts with exit code 2.
Defaults are derived from the project layout — no CLI flags in this phase.
"""

import sys
from pathlib import Path

from src.coverletter_renderer import CoverLetterRenderer
from src.parser import ContentParseError, load_content
from src.resume_renderer import ResumeRenderer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RESUME_YAML = PROJECT_ROOT / "data" / "resume_content.yml"
DEFAULT_RESUME_PDF = PROJECT_ROOT / "output" / "resume.pdf"
DEFAULT_COVERLETTER_YAML = PROJECT_ROOT / "data" / "coverletter_content.yml"
DEFAULT_COVERLETTER_PDF = PROJECT_ROOT / "output" / "coverletter.pdf"


def _generate(yaml_path: Path, pdf_path: Path, renderer_cls) -> None:
    data = load_content(yaml_path)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    renderer = renderer_cls(data)
    renderer.render()
    renderer.output(str(pdf_path))
    print(f"Wrote PDF: {pdf_path}")


def main() -> int:
    try:
        _generate(DEFAULT_RESUME_YAML, DEFAULT_RESUME_PDF, ResumeRenderer)
        _generate(DEFAULT_COVERLETTER_YAML, DEFAULT_COVERLETTER_PDF, CoverLetterRenderer)
    except ContentParseError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
