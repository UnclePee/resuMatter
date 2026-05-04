"""Resume-specific FPDF2 renderer.

`ResumeRenderer` extends `BaseLayout` and maps the parsed resume dict
(produced by `src.parser.load_content`) onto the base-class relative-
coordinate helpers. It introduces no absolute coordinates and adds two
small private helpers — `_emit_bold_line` and `_emit_labeled_line` — that
live with their only caller rather than polluting the base class.
"""

from fpdf.enums import XPos, YPos

from templates.base_layout import (
    BODY_FONT,
    BODY_SIZE,
    HEADING_SIZE,
    LINE_HEIGHT,
    BaseLayout,
)


NAME_SIZE = HEADING_SIZE + 3
NAME_LINE_HEIGHT = LINE_HEIGHT + 3
CONTACT_FIELDS_ORDERED = ("email", "phone", "location", "linkedin", "github")
CONTACT_SEPARATOR = " · "  # middle dot — latin-1 safe
META_SEPARATOR = " · "
TITLE_COMPANY_SEPARATOR = " — "  # U+2014 EM DASH — DejaVu Sans renders it natively


class ResumeRenderer(BaseLayout):
    def __init__(self, data: dict) -> None:
        super().__init__()
        self.data = data

    def render(self) -> None:
        self.add_page()
        self._render_contact_header(self.data["contact"])
        self._render_summary(self.data["professional_summary"])
        self._render_skills(self.data["technical_skills"])
        self._render_experience(self.data["experience"])
        self._render_education(self.data["education"])

    def _render_contact_header(self, contact: dict) -> None:
        self.set_font(BODY_FONT, style="B", size=NAME_SIZE)
        self.multi_cell(
            w=0,
            h=NAME_LINE_HEIGHT,
            text=contact["name"],
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        self.set_font(BODY_FONT, size=BODY_SIZE)
        line = CONTACT_SEPARATOR.join(
            contact[k] for k in CONTACT_FIELDS_ORDERED if contact.get(k)
        )
        if line:
            self.body_text(line)
        self.spacer(2)

    def _render_summary(self, summary: str) -> None:
        self.section_title("Professional Summary")
        self.body_text(summary)
        self.spacer(2)

    def _render_skills(self, skills: dict) -> None:
        self.section_title("Technical Skills")
        for category, items in skills.items():
            label = category.replace("_", " ").title()
            value = ", ".join(items)
            self._emit_labeled_line(label, value)
        self.spacer(2)

    def _render_experience(self, jobs: list) -> None:
        self.section_title("Experience")
        for job in jobs:
            self._ensure_space(LINE_HEIGHT * 3)
            self._emit_bold_line(
                f"{job['title']}{TITLE_COMPANY_SEPARATOR}{job['company']}"
            )
            self.body_text(f"{job['location']}{META_SEPARATOR}{job['dates']}")
            for bullet_text in job["bullets"]:
                self.bullet(bullet_text)
            self.spacer(2)

    def _render_education(self, entries: list) -> None:
        self.section_title("Education")
        for entry in entries:
            self._ensure_space(LINE_HEIGHT * 2)
            self._emit_bold_line(
                f"{entry['degree']}{TITLE_COMPANY_SEPARATOR}{entry['institution']}"
            )
            tail = entry["graduation_date"]
            if entry.get("honors"):
                tail = f"{tail}{META_SEPARATOR}{entry['honors']}"
            self.body_text(tail)
            self.spacer(2)

    def _emit_bold_line(self, text: str) -> None:
        self.set_font(BODY_FONT, style="B", size=BODY_SIZE)
        self.multi_cell(
            w=0,
            h=LINE_HEIGHT,
            text=text,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        self.set_font(BODY_FONT, size=BODY_SIZE)

    def _emit_labeled_line(self, label: str, value: str) -> None:
        """Bold "Label: " prefix on the same line as the regular-weight value."""
        prefix = f"{label}: "
        self.set_font(BODY_FONT, style="B", size=BODY_SIZE)
        prefix_w = self.get_string_width(prefix)
        self.cell(prefix_w, LINE_HEIGHT, prefix)
        self.set_font(BODY_FONT, size=BODY_SIZE)
        self.multi_cell(
            w=0,
            h=LINE_HEIGHT,
            text=value,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
