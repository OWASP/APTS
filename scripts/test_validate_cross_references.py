import unittest
from pathlib import Path
from unittest.mock import patch

import validate_cross_references as xref


def run_validator(markdown):
    with (
        patch.object(xref, "git_ls_files", return_value=[Path("standard/doc.md")]),
        patch.object(xref, "read_text", return_value=markdown),
    ):
        return xref.main()


class CrossReferences(unittest.TestCase):
    def test_unknown_id_in_table_fails(self):
        markdown = (
            "## APTS-SE-001: Real requirement\n\n"
            "| ID | Note |\n"
            "|---|---|\n"
            "| APTS-ZZ-999 | No such requirement |\n"
        )
        self.assertEqual(run_validator(markdown), 1)

    def test_known_id_in_table_passes(self):
        markdown = (
            "## APTS-SE-001: Real requirement\n\n"
            "| ID | Note |\n"
            "|---|---|\n"
            "| APTS-SE-001 | Defined by the heading above |\n"
        )
        self.assertEqual(run_validator(markdown), 0)

    def test_unknown_id_in_prose_fails(self):
        markdown = "## APTS-SE-001: Real requirement\n\nSee APTS-ZZ-999.\n"
        self.assertEqual(run_validator(markdown), 1)

    def test_heading_in_fenced_example_does_not_define_requirement(self):
        markdown = (
            "## APTS-SE-001: Real requirement\n\n"
            "Example of the heading format:\n\n"
            "```markdown\n"
            "## APTS-ZZ-999: Example only\n"
            "```\n\n"
            "See APTS-ZZ-999 for details.\n"
        )
        self.assertEqual(run_validator(markdown), 1)

    def test_placeholder_id_in_fenced_example_is_not_checked(self):
        markdown = (
            "## APTS-SE-001: Real requirement\n\n"
            "Example claim:\n\n"
            "```json\n"
            '{"requirement": "APTS-XX-000"}\n'
            "```\n"
        )
        self.assertEqual(run_validator(markdown), 0)


if __name__ == "__main__":
    unittest.main()
