"""YAML content ingestion for the resume / cover-letter generator.

The parser reads one of the two known content files and returns the
validated structure as a Python dict, with nested lists/dicts preserved
as-is so the FPDF2 renderers can iterate them directly.
"""

from pathlib import Path
from typing import Union

import yaml


class ContentParseError(Exception):
    """Raised when a content file is missing, empty, or fails schema validation."""


_RESUME_KIND = "resume_content"
_COVERLETTER_KIND = "coverletter_content"

REQUIRED_TOP_LEVEL_KEYS: dict[str, set[str]] = {
    _RESUME_KIND: {
        "contact",
        "professional_summary",
        "technical_skills",
        "experience",
        "education",
    },
    _COVERLETTER_KIND: {
        "recipient",
        "sender",
        "letter_details",
        "body_paragraphs",
    },
}

_REQUIRED_EXPERIENCE_KEYS = {"company", "title", "location", "dates", "bullets"}
_REQUIRED_EDUCATION_KEYS = {"institution", "degree", "graduation_date"}


def load_content(path: Union[str, Path]) -> dict:
    """Read and validate a content YAML file.

    Returns a dict matching the schema in `.claude/skills/yaml-schema.md`.
    Raises `ContentParseError` on any structural problem.
    """
    resolved = Path(path).expanduser().resolve()

    if not resolved.is_file():
        raise ContentParseError(f"Content file not found: {resolved}")

    with resolved.open("r", encoding="utf-8") as handle:
        try:
            data = yaml.safe_load(handle)
        except yaml.YAMLError as exc:
            raise ContentParseError(f"Invalid YAML in {resolved}: {exc}") from exc

    if data is None:
        raise ContentParseError(f"Content file is empty: {resolved}")

    if not isinstance(data, dict):
        raise ContentParseError(
            f"Top-level YAML in {resolved} must be a mapping, got {type(data).__name__}"
        )

    kind = _detect_kind(resolved)
    _validate_schema(data, kind, resolved)
    return data


def _detect_kind(resolved: Path) -> str:
    stem = resolved.stem
    if stem in REQUIRED_TOP_LEVEL_KEYS:
        return stem
    raise ContentParseError(
        f"Unknown content file stem '{stem}'. "
        f"Expected one of: {sorted(REQUIRED_TOP_LEVEL_KEYS)}"
    )


def _validate_schema(data: dict, kind: str, resolved: Path) -> None:
    required = REQUIRED_TOP_LEVEL_KEYS[kind]
    missing = required - data.keys()
    if missing:
        raise ContentParseError(
            f"{resolved.name} missing required top-level keys: {sorted(missing)}"
        )

    if kind == _RESUME_KIND:
        _validate_resume(data, resolved)
    else:
        _validate_coverletter(data, resolved)


def _validate_resume(data: dict, resolved: Path) -> None:
    _require_type(data, "contact", dict, resolved)
    _require_type(data, "professional_summary", str, resolved)
    _require_type(data, "technical_skills", dict, resolved)
    _require_type(data, "experience", list, resolved)
    _require_type(data, "education", list, resolved)

    for category, items in data["technical_skills"].items():
        if not isinstance(items, list) or not all(isinstance(s, str) for s in items):
            raise ContentParseError(
                f"{resolved.name}: technical_skills.{category} must be a list of strings"
            )

    for index, entry in enumerate(data["experience"]):
        if not isinstance(entry, dict):
            raise ContentParseError(
                f"{resolved.name}: experience[{index}] must be a mapping"
            )
        missing = _REQUIRED_EXPERIENCE_KEYS - entry.keys()
        if missing:
            raise ContentParseError(
                f"{resolved.name}: experience[{index}] missing keys: {sorted(missing)}"
            )
        if not isinstance(entry["bullets"], list):
            raise ContentParseError(
                f"{resolved.name}: experience[{index}].bullets must be a list"
            )

    for index, entry in enumerate(data["education"]):
        if not isinstance(entry, dict):
            raise ContentParseError(
                f"{resolved.name}: education[{index}] must be a mapping"
            )
        missing = _REQUIRED_EDUCATION_KEYS - entry.keys()
        if missing:
            raise ContentParseError(
                f"{resolved.name}: education[{index}] missing keys: {sorted(missing)}"
            )


def _validate_coverletter(data: dict, resolved: Path) -> None:
    _require_type(data, "recipient", dict, resolved)
    _require_type(data, "sender", dict, resolved)
    _require_type(data, "letter_details", dict, resolved)
    _require_type(data, "body_paragraphs", list, resolved)

    if not all(isinstance(p, str) for p in data["body_paragraphs"]):
        raise ContentParseError(
            f"{resolved.name}: body_paragraphs must be a list of strings"
        )


def _require_type(data: dict, key: str, expected: type, resolved: Path) -> None:
    if not isinstance(data[key], expected):
        raise ContentParseError(
            f"{resolved.name}: '{key}' must be {expected.__name__}, "
            f"got {type(data[key]).__name__}"
        )
