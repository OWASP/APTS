import unittest
from pathlib import Path

from check_internal_markdown_links import extract_link_targets, resolve_local_target


class LinkTargets(unittest.TestCase):
    def test_link_in_inline_code_is_ignored(self):
        text = "write `[x](missing.md)` like this, see [y](real.md)"
        self.assertEqual(extract_link_targets(text), ["real.md"])

    def test_link_in_double_backtick_code_is_ignored(self):
        text = "``[x](missing.md)`` and [y](real.md)"
        self.assertEqual(extract_link_targets(text), ["real.md"])

    def test_escaped_backtick_does_not_hide_link(self):
        text = r"write \` like this, see [y](real.md) and `code` end"
        self.assertEqual(extract_link_targets(text), ["real.md"])

    def test_stray_backtick_in_list_does_not_hide_link(self):
        text = "- first item with ` stray\n- second [y](real.md) and `code` end"
        self.assertEqual(extract_link_targets(text), ["real.md"])

    def test_backslash_in_code_span_does_not_hide_link(self):
        text = r"path `C:\` see [a](missing.md) and `x`"
        self.assertEqual(extract_link_targets(text), ["missing.md"])

    def test_protocol_relative_link_is_not_a_local_file(self):
        resolved = resolve_local_target(Path("README.md"), "//example.com/page")
        self.assertIsNone(resolved)

    def test_query_string_is_not_part_of_path(self):
        resolved = resolve_local_target(Path("README.md"), "README.md?plain=1#L10")
        self.assertTrue(resolved.name == "README.md")
        self.assertTrue(resolved.exists())


if __name__ == "__main__":
    unittest.main()
