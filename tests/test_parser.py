"""Unit tests for src.parser — covers the success path and each failure mode."""

import os
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.parser import ContentParseError, load_content


VALID_RESUME_YAML = textwrap.dedent(
    """\
    contact:
      name: "Test Name"
      email: "t@example.com"
      phone: "555-000-0000"
      location: "City, ST"
      linkedin: "linkedin.com/in/test"
      github: "github.com/test"

    professional_summary: "Summary text."

    technical_skills:
      languages: ["Python"]
      frameworks: ["FastAPI"]
      tools: ["Git"]

    experience:
      - company: "Acme"
        title: "Engineer"
        location: "Remote"
        dates: "2023 - Present"
        bullets:
          - "Did the thing."

    education:
      - institution: "State U"
        degree: "B.S. CS"
        graduation_date: "2020"
        honors: "Cum Laude"
    """
)


VALID_COVERLETTER_YAML = textwrap.dedent(
    """\
    recipient:
      company_name: "Apex"
      hiring_manager: "Team"
      address: "1 Main St"

    sender:
      name: "Test Name"
      email: "t@example.com"
      phone: "555-000-0000"

    letter_details:
      date: "2026-01-01"
      role_applied_for: "Engineer"

    body_paragraphs:
      - "Paragraph one."
      - "Paragraph two."
    """
)


class ParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self._tempdir.cleanup)
        self.tmp = Path(self._tempdir.name)

    def _write(self, name: str, body: str) -> Path:
        path = self.tmp / name
        path.write_text(body, encoding="utf-8")
        return path

    def test_loads_valid_resume_with_expected_top_level_keys(self) -> None:
        path = self._write("resume_content.yml", VALID_RESUME_YAML)
        data = load_content(path)
        self.assertEqual(
            set(data.keys()),
            {
                "contact",
                "professional_summary",
                "technical_skills",
                "experience",
                "education",
            },
        )
        self.assertIsInstance(data["experience"], list)
        self.assertIsInstance(data["experience"][0], dict)
        self.assertEqual(data["experience"][0]["company"], "Acme")
        self.assertEqual(data["education"][0]["honors"], "Cum Laude")

    def test_loads_valid_coverletter(self) -> None:
        path = self._write("coverletter_content.yml", VALID_COVERLETTER_YAML)
        data = load_content(path)
        self.assertEqual(data["recipient"]["company_name"], "Apex")
        self.assertEqual(len(data["body_paragraphs"]), 2)

    def test_loads_real_repository_resume_file(self) -> None:
        repo_resume = PROJECT_ROOT / "data" / "resume_content.yml"
        if not repo_resume.exists():
            self.skipTest("data/resume_content.yml not present")
        data = load_content(repo_resume)
        self.assertIn("contact", data)
        self.assertIn("experience", data)
        self.assertGreaterEqual(len(data["experience"]), 1)

    def test_education_without_optional_honors_passes(self) -> None:
        body = VALID_RESUME_YAML.replace('    honors: "Cum Laude"\n', "")
        path = self._write("resume_content.yml", body)
        data = load_content(path)
        self.assertNotIn("honors", data["education"][0])

    def test_missing_top_level_key_raises(self) -> None:
        body = VALID_RESUME_YAML.replace(
            'professional_summary: "Summary text."', ""
        )
        path = self._write("resume_content.yml", body)
        with self.assertRaises(ContentParseError) as cm:
            load_content(path)
        self.assertIn("professional_summary", str(cm.exception))

    def test_experience_wrong_type_raises(self) -> None:
        body = VALID_RESUME_YAML.replace(
            "experience:\n  - company: \"Acme\"",
            'experience: "should be a list"\n_ignored:\n  - company: "Acme"',
        )
        path = self._write("resume_content.yml", body)
        with self.assertRaises(ContentParseError):
            load_content(path)

    def test_experience_item_missing_required_key_raises(self) -> None:
        body = VALID_RESUME_YAML.replace('    title: "Engineer"\n', "")
        self.assertNotIn('title: "Engineer"', body)
        path = self._write("resume_content.yml", body)
        with self.assertRaises(ContentParseError) as cm:
            load_content(path)
        self.assertIn("title", str(cm.exception))

    def test_empty_file_raises(self) -> None:
        path = self._write("resume_content.yml", "")
        with self.assertRaises(ContentParseError) as cm:
            load_content(path)
        self.assertIn("empty", str(cm.exception).lower())

    def test_nonexistent_path_raises(self) -> None:
        path = self.tmp / "resume_content.yml"
        with self.assertRaises(ContentParseError) as cm:
            load_content(path)
        self.assertIn("not found", str(cm.exception).lower())

    def test_unknown_filename_stem_raises(self) -> None:
        path = self._write("not_a_known_kind.yml", VALID_RESUME_YAML)
        with self.assertRaises(ContentParseError) as cm:
            load_content(path)
        self.assertIn("Unknown content file stem", str(cm.exception))

    def test_invalid_yaml_raises(self) -> None:
        path = self._write("resume_content.yml", "contact: [oops\n  bad: yaml")
        with self.assertRaises(ContentParseError) as cm:
            load_content(path)
        self.assertIn("Invalid YAML", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
