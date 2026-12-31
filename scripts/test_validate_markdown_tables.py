import unittest
from pathlib import Path
from unittest.mock import patch

import validate_markdown_tables as tables


def run_validator(markdown):
    with (
        patch.object(tables, "git_ls_files", return_value=[Path("doc.md")]),
        patch.object(tables, "read_text", return_value=markdown),
    ):
        return tables.validate_markdown_tables()


class TableBodyRows(unittest.TestCase):
    def test_body_row_with_too_few_cells_fails(self):
        markdown = "| A | B |\n| --- | --- |\n| only one |\n"
        self.assertEqual(run_validator(markdown), 1)

    def test_body_row_with_too_many_cells_fails(self):
        markdown = "| A | B |\n| --- | --- |\n| one | two | three |\n"
        self.assertEqual(run_validator(markdown), 1)

    def test_body_row_with_matching_cells_passes(self):
        markdown = "| A | B |\n| --- | --- |\n| one | two |\n"
        self.assertEqual(run_validator(markdown), 0)

    def test_escaped_and_code_span_pipes_are_not_cells(self):
        markdown = "| A | B |\n| --- | --- |\n| a \\| b | `x|y` |\n"
        self.assertEqual(run_validator(markdown), 0)


if __name__ == "__main__":
    unittest.main()
