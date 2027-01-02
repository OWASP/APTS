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

    def test_escaped_backtick_does_not_start_code_span(self):
        markdown = "| A | B |\n| --- | --- |\n| a \\` b | c |\n"
        self.assertEqual(run_validator(markdown), 0)

    def test_escaped_backslash_before_code_span_still_hides_pipe(self):
        markdown = "| A | B |\n| --- | --- |\n| a \\\\`x|y` | c |\n"
        self.assertEqual(run_validator(markdown), 0)



class ShortSeparatorRows(unittest.TestCase):
    def test_one_hyphen_separator_body_row_is_checked(self):
        markdown = "| A | B |\n| - | - |\n| only one |\n"
        self.assertEqual(run_validator(markdown), 1)

    def test_two_hyphen_separator_body_row_is_checked(self):
        markdown = "| A | B |\n| -- | --: |\n| one | two | three |\n"
        self.assertEqual(run_validator(markdown), 1)

    def test_short_separator_with_matching_body_row_passes(self):
        markdown = "| A | B |\n| - | :-: |\n| one | two |\n"
        self.assertEqual(run_validator(markdown), 0)


if __name__ == "__main__":
    unittest.main()
