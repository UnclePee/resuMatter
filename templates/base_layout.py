"""Base FPDF2 canvas with relative-coordinate helpers.

`BaseLayout` is content-agnostic: it knows nothing about resumes or cover
letters. It exposes margin / font constants and a small set of text-emission
helpers that all use `multi_cell` with dynamic y-axis tracking, so dynamic
text lengths automatically wrap and trigger page breaks rather than
overflowing absolute coordinates.
"""

from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos


PAGE_FORMAT = "Letter"

MARGIN_LEFT = 15
MARGIN_RIGHT = 15
MARGIN_TOP = 15
MARGIN_BOTTOM = 15

BODY_FONT = "DejaVuSans"
BODY_SIZE = 10.5
HEADING_SIZE = 13
LINE_HEIGHT = 5

BULLET_GLYPH = "•"  # U+2022 BULLET — DejaVu Sans renders it natively
BULLET_INDENT = 4
BULLET_GLYPH_WIDTH = 4

FONTS_DIR = Path(__file__).resolve().parent.parent / "fonts"
FONT_REGULAR_PATH = FONTS_DIR / "DejaVuSans.ttf"
FONT_BOLD_PATH = FONTS_DIR / "DejaVuSans-Bold.ttf"


class BaseLayout(FPDF):
    """FPDF2 subclass enforcing margin + auto-page-break + multi_cell discipline."""

    def __init__(
        self,
        orientation: str = "P",
        unit: str = "mm",
        page_format: str = PAGE_FORMAT,
    ) -> None:
        super().__init__(orientation=orientation, unit=unit, format=page_format)
        self.set_margins(MARGIN_LEFT, MARGIN_TOP, MARGIN_RIGHT)
        self.set_auto_page_break(auto=True, margin=MARGIN_BOTTOM)
        self._register_default_font()
        self.set_font(BODY_FONT, size=BODY_SIZE)

    def _register_default_font(self) -> None:
        """Register DejaVu Sans regular + bold from /fonts/.

        Raised early with an actionable message if the fonts haven't been
        downloaded — this avoids cryptic FPDF errors deep in render().
        """
        if not FONT_REGULAR_PATH.is_file() or not FONT_BOLD_PATH.is_file():
            raise FileNotFoundError(
                f"DejaVu Sans TTF files not found in {FONTS_DIR}. "
                f"Run: python scripts/download_font.py"
            )
        self.add_font(BODY_FONT, style="", fname=str(FONT_REGULAR_PATH))
        self.add_font(BODY_FONT, style="B", fname=str(FONT_BOLD_PATH))

    def header(self) -> None:
        """No-op stub; subclasses may override."""

    def footer(self) -> None:
        """No-op stub; subclasses may override."""

    def section_title(self, text: str) -> None:
        """Bold heading followed by a thin horizontal rule across the text area."""
        self._ensure_space(HEADING_SIZE / 2 + LINE_HEIGHT * 2)
        self.set_font(BODY_FONT, style="B", size=HEADING_SIZE)
        self.multi_cell(
            w=0,
            h=LINE_HEIGHT + 1,
            text=text,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        rule_y = self.get_y() + 0.5
        self.line(self.l_margin, rule_y, self.w - self.r_margin, rule_y)
        self.set_y(rule_y + 1.5)
        self.set_font(BODY_FONT, size=BODY_SIZE)

    def body_text(self, text: str) -> None:
        """Paragraph block; wraps to the right margin and advances y dynamically."""
        self.set_font(BODY_FONT, size=BODY_SIZE)
        self.multi_cell(
            w=0,
            h=LINE_HEIGHT,
            text=text,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )

    def bullet(self, text: str, indent: int = BULLET_INDENT) -> None:
        """Indented bullet point with hanging-indent body via multi_cell."""
        self.set_font(BODY_FONT, size=BODY_SIZE)
        self.set_x(self.l_margin + indent)
        self.cell(BULLET_GLYPH_WIDTH, LINE_HEIGHT, BULLET_GLYPH)
        self.multi_cell(
            w=0,
            h=LINE_HEIGHT,
            text=text,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )

    def spacer(self, mm: float = 2) -> None:
        """Advance the cursor by a relative offset."""
        self.set_y(self.get_y() + mm)

    def current_y(self) -> float:
        return self.get_y()

    def reset_to_left_margin(self) -> None:
        self.set_x(self.l_margin)

    def _ensure_space(self, min_mm: float) -> None:
        """Force an early page break if the next block would orphan at the bottom."""
        if self.get_y() + min_mm > self.page_break_trigger:
            self.add_page()
