"""Cover-letter FPDF2 renderer.

`CoverLetterRenderer` extends `BaseLayout` and lays out a conventional
left-aligned business letter from the parsed cover-letter dict produced
by `src.parser.load_content`. No absolute coordinates are introduced;
all spacing comes from `BaseLayout` helpers.
"""

from fpdf.enums import XPos, YPos

from templates.base_layout import (
    BODY_FONT,
    BODY_SIZE,
    LINE_HEIGHT,
    BaseLayout,
)


HIRING_MANAGER_FALLBACK = "Hiring Team"
PARAGRAPH_GAP = 3
BLOCK_GAP = 4
SIGNATURE_GAP = LINE_HEIGHT * 3


class CoverLetterRenderer(BaseLayout):
    def __init__(self, data: dict) -> None:
        super().__init__()
        self.data = data

    def render(self) -> None:
        self.add_page()
        self._render_sender_block(self.data["sender"])
        self.spacer(BLOCK_GAP)
        self._render_date(self.data["letter_details"])
        self.spacer(BLOCK_GAP)
        self._render_recipient_block(self.data["recipient"])
        self.spacer(BLOCK_GAP)
        self._render_subject(self.data["letter_details"])
        self.spacer(BLOCK_GAP)
        self._render_salutation(self.data["recipient"])
        self.spacer(BLOCK_GAP)
        self._render_body(self.data["body_paragraphs"])
        self._render_closing(self.data["sender"])

    def _render_sender_block(self, sender: dict) -> None:
        self._emit_bold_line(sender["name"])
        self.body_text(sender["email"])
        self.body_text(sender["phone"])

    def _render_date(self, letter_details: dict) -> None:
        self.body_text(letter_details["date"])

    def _render_recipient_block(self, recipient: dict) -> None:
        if recipient.get("hiring_manager"):
            self.body_text(recipient["hiring_manager"])
        self.body_text(recipient["company_name"])
        self.body_text(recipient["address"])

    def _render_subject(self, letter_details: dict) -> None:
        self._emit_bold_line(f"Re: {letter_details['role_applied_for']}")

    def _render_salutation(self, recipient: dict) -> None:
        name = recipient.get("hiring_manager") or HIRING_MANAGER_FALLBACK
        self.body_text(f"Dear {name},")

    def _render_body(self, paragraphs: list) -> None:
        last_index = len(paragraphs) - 1
        for index, paragraph in enumerate(paragraphs):
            self.body_text(paragraph)
            if index != last_index:
                self.spacer(PARAGRAPH_GAP)

    def _render_closing(self, sender: dict) -> None:
        self._ensure_space(LINE_HEIGHT * 4 + SIGNATURE_GAP)
        self.spacer(BLOCK_GAP)
        self.body_text("Sincerely,")
        self.spacer(SIGNATURE_GAP)
        self._emit_bold_line(sender["name"])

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
