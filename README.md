# Resume & Cover Letter PDF Generator

A small Python tool that turns YAML content files into professional PDF resumes and cover letters. Built on FPDF2 with DejaVu Sans Unicode fonts; no online services, no template language, no absolute layout coordinates. 

I know there are massive AI tools out there that automate the entire job application process, but I prefer having a manual step in between to see exactly what I'm submitting. I built this super lean, model-agnostic PDF formatter to do just that. You just use your favorite LLM to optimize your resume for a specific job description, drop the output into a YAML file, and this tool generates a perfectly formatted PDF resume and cover letter.

HAPPY HUNTING AND MAY THE ODDS EVER BE IN YOUR FAVOR!

## How to Generate Your YAML Files with AI

To get the best results, do not write your YAML files entirely from scratch. Instead, you can use any LLM to automatically format and tailor your master resume to a specific job description. 

Copy the prompt below and paste it into your preferred LLM, filling in the bracketed sections at the bottom with your information.

### The LLM Prompt

Copy the text below:

```text
Act as an Expert Technical Recruiter and ATS Optimization Specialist.

I am providing you with my comprehensive Master Resume, a Target Job Description, and two empty YAML templates (one for a Resume, one for a Cover Letter). 

Your task is to analyze the job description and fill out the provided YAML templates using my master resume to generate highly tailored, ATS-optimized content.

### THE RULES & CONSTRAINTS (CRITICAL)
1. NO CITATIONS OR REFERENCE MARKERS (CRITICAL): You must absolutely NOT include any citation markers, brackets, or reference tags in your output (e.g., do not output "", "", or anything similar). Your output must be pure, clean string text inside the YAML values. Citation markers will break my script.
2. Strict YAML Code Blocks: You must output EXACTLY two YAML code blocks matching the templates I provide. Do not add, rename, or remove any keys. Do not add conversational text outside of the code blocks. 
3. Quote All Strings: Enclose all string values in double quotes ("...") to prevent YAML parsing errors (especially if a string contains a colon or special character).
4. Zero Hallucination Policy: You must NEVER invent, fabricate, or assume data, percentages, job titles, or metrics. If a metric or specific project is not explicitly stated in my master resume, do not make one up to fit the job description.
5. ATS Optimization: Naturally integrate the core skills, tools, and phrasing from the Job Description into the `professional_summary`, `technical_skills`, and `experience` bullets. Select only the 3 to 5 most relevant bullet points per role that prove I can solve the problems outlined in the job description.
6. Cover Letter Strategy: The cover letter must be 3 to 4 paragraphs. It must connect my past achievements to the company's specific needs based on the job description. 

### INPUT DATA

[INSERT OR ATTACH TARGET JOB DESCRIPTION HERE]

[INSERT OR ATTACH COMPREHENSIVE MASTER RESUME HERE]

[INSERT OR ATTACH RESUME YAML TEMPLATE HERE]

[INSERT OR ATTACH COVER LETTER YAML TEMPLATE HERE]

---

## Requirements

- Python 3.11 or newer
- Windows, macOS, or Linux
- ~3 MB free for the embedded TTF fonts

---

## Setup

Install the two third-party libraries and download the Unicode font files (DejaVu Sans regular + bold, ~1.4 MB total).

```powershell
# Windows PowerShell — run from the project root
python -m pip install --user fpdf2 PyYAML
python scripts/download_font.py
```

```bash
# macOS / Linux — same two commands work
python3 -m pip install --user fpdf2 PyYAML
python3 scripts/download_font.py
```

The font download is idempotent — re-running is a no-op once the files are in place.

---

## Quick Start

1. **Copy the templates** in `data/` and rename them to drop the `_template` suffix:

   ```powershell
   # Windows PowerShell
   Copy-Item data/resume_content_template.yml      data/resume_content.yml
   Copy-Item data/coverletter_content_template.yml data/coverletter_content.yml
   ```

   ```bash
   # macOS / Linux
   cp data/resume_content_template.yml      data/resume_content.yml
   cp data/coverletter_content_template.yml data/coverletter_content.yml
   ```

2. **Edit** `data/resume_content.yml` and `data/coverletter_content.yml` with your information. Keep the schema; change only the values.

3. **Generate** both PDFs:

   ```powershell
   python -m src.generator
   ```

4. **Find your output** in:
   - [output/resume.pdf](output/resume.pdf)
   - [output/coverletter.pdf](output/coverletter.pdf)

---

## Content File Schemas

The two template files are the canonical reference for required and optional fields. Refer to them when filling in your data:

- [data/resume_content_template.yml](data/resume_content_template.yml)
- [data/coverletter_content_template.yml](data/coverletter_content_template.yml)

### Required vs optional fields

| File | Field | Status |
|---|---|---|
| `resume_content.yml` | `contact.{name,email,phone,location,linkedin,github}` | All required |
| `resume_content.yml` | `professional_summary` | Required |
| `resume_content.yml` | `technical_skills` (any number of categories, each a list of strings) | Required |
| `resume_content.yml` | `experience[i].{company,title,location,dates,bullets}` | All required per entry |
| `resume_content.yml` | `education[i].{institution,degree,graduation_date}` | Required per entry |
| `resume_content.yml` | `education[i].honors` | **Optional** — omit the line if not applicable |
| `coverletter_content.yml` | `recipient.{company_name,address}` | Required |
| `coverletter_content.yml` | `recipient.hiring_manager` | **Optional** — falls back to "Hiring Team" in the salutation |
| `coverletter_content.yml` | `sender.{name,email,phone}` | All required |
| `coverletter_content.yml` | `letter_details.{date,role_applied_for}` | All required |
| `coverletter_content.yml` | `body_paragraphs` (list of strings) | Required, at least one paragraph |

The parser validates everything before any rendering happens. If a required field is missing or has the wrong type, you'll get a `ContentParseError` with the exact key and file path.

---

## Project Structure

```
resumebuilder/
├── data/
│   ├── resume_content.yml                  # your resume data (you create this)
│   ├── coverletter_content.yml             # your cover letter data (you create this)
│   ├── resume_content_template.yml         # template for the above
│   └── coverletter_content_template.yml
├── fonts/                                  # DejaVu Sans TTF files (downloaded)
├── output/                                 # generated PDFs land here
├── scripts/
│   └── download_font.py                    # stdlib-only TTF downloader
├── src/
│   ├── parser.py                           # YAML -> validated dict
│   ├── resume_renderer.py                  # ResumeRenderer(BaseLayout)
│   ├── coverletter_renderer.py             # CoverLetterRenderer(BaseLayout)
│   └── generator.py                        # driver: wires parser + renderers
├── templates/
│   └── base_layout.py                      # FPDF2 base with relative-coord helpers
├── tests/
│   └── test_parser.py                      # 11 parser tests
└── README.md
```

---

## How It Works

1. **Parser** ([src/parser.py](src/parser.py)) — reads YAML via `yaml.safe_load`, validates against a fixed schema (filename-stem dispatch picks the resume or cover-letter ruleset), and returns a Python dict with the native nested shape preserved.
2. **Base layout** ([templates/base_layout.py](templates/base_layout.py)) — an `FPDF` subclass that registers DejaVu Sans, configures auto page break, and exposes relative-coordinate text helpers: `section_title`, `body_text`, `bullet`, `spacer`. Every text emission uses `multi_cell` with `XPos.LMARGIN`/`YPos.NEXT`, so wrapping and page breaks happen automatically — there are no absolute coordinates anywhere in the rendering pipeline.
3. **Renderers** ([src/resume_renderer.py](src/resume_renderer.py), [src/coverletter_renderer.py](src/coverletter_renderer.py)) — each is a `BaseLayout` subclass that translates one parsed dict into helper calls, in document order.
4. **Driver** ([src/generator.py](src/generator.py)) — sequential, fail-fast: loads each YAML in turn, instantiates the matching renderer, calls `output()`. A parse error in either file aborts with exit code 2; FPDF errors bubble up uncaught.

---

## Testing

```powershell
python -m unittest discover
```

Runs 11 parser tests covering the success path and each failure mode (missing keys, wrong types, empty file, nonexistent path, invalid YAML, unknown filename stem). Renderers are intentionally not unit-tested — PDF binary output is brittle to assert against; visual inspection of the produced PDFs is the acceptance bar.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `FileNotFoundError: DejaVu Sans TTF files not found in .../fonts` | Run `python scripts/download_font.py` |
| `ModuleNotFoundError: No module named 'yaml'` or `'fpdf'` | Run `python -m pip install --user fpdf2 PyYAML` |
| `ContentParseError: ... missing required top-level keys: [...]` | Compare your YAML against the template — a top-level key is missing |
| `ContentParseError: ... must be list, got str` (or similar) | A field is the wrong type; check the template for the expected shape |
| `ContentParseError: Unknown content file stem '...'` | The generator only accepts files named exactly `resume_content.yml` and `coverletter_content.yml` |
| Output looks right but a glyph appears as `?` or a box | The font is missing a glyph for that codepoint; pick a different character or extend the font registration in `templates/base_layout.py` |

---

## Constraints by Design

- **No absolute coordinates.** All vertical positioning derives from `multi_cell` line height + `spacer()`. Long content auto-flows; orphaned section headers are prevented by `_ensure_space`.
- **No PDF parsing.** Documents are generated entirely from scratch from YAML.
- **No third-party PDF libraries other than FPDF2.** No ReportLab, no WeasyPrint, no PDFKit.
- **Stdlib-only setup script.** The font downloader uses `urllib.request` from the standard library — no `requests` or other extras needed for a fresh clone.
