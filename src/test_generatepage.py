import os
import tempfile
import unittest

from generatepage import extract_title, generate_page

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestExtractTitle(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(extract_title("# Hello"), "Hello")

    def test_strips_whitespace(self):
        self.assertEqual(extract_title("#   Hello World   "), "Hello World")

    def test_not_first_line(self):
        self.assertEqual(extract_title("intro\n\n# Title\n\ntext"), "Title")

    def test_first_h1_wins(self):
        self.assertEqual(extract_title("# One\n# Two"), "One")

    def test_h2_ignored(self):
        self.assertEqual(extract_title("## Sub\n# Main"), "Main")

    def test_only_h2_raises(self):
        with self.assertRaises(Exception):
            extract_title("## Sub")

    def test_no_space_rejected(self):
        with self.assertRaises(Exception):
            extract_title("#Hello")

    def test_empty_raises(self):
        with self.assertRaises(Exception):
            extract_title("")

    def test_code_fence_ignored(self):
        with self.assertRaises(Exception):
            extract_title("```\n# comment\n```")

    def test_crlf(self):
        self.assertEqual(extract_title("# Hi\r\n\r\ntext"), "Hi")


class TestGeneratePage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = self.tmp.name
        self.tpl = os.path.join(self.d, "t.html")
        with open(self.tpl, "w") as f:
            f.write("<title>{{ Title }}</title><article>{{ Content }}</article>")

    def write_md(self, text):
        p = os.path.join(self.d, "a.md")
        with open(p, "w") as f:
            f.write(text)
        return p

    def test_generates_nested(self):
        md = self.write_md("# Hi\n\nSome **bold** text")
        dest = os.path.join(self.d, "x", "y", "index.html")
        generate_page(md, self.tpl, dest)
        with open(dest) as f:
            out = f.read()
        self.assertEqual(
            out,
            "<title>Hi</title><article><div><h1>Hi</h1><p>Some <b>bold</b> text</p></div></article>",
        )

    def test_overwrites(self):
        md = self.write_md("# New")
        dest = os.path.join(self.d, "out.html")
        with open(dest, "w") as f:
            f.write("old")
        generate_page(md, self.tpl, dest)
        with open(dest) as f:
            self.assertIn("New", f.read())

    def test_no_h1_raises_and_writes_nothing(self):
        md = self.write_md("just text")
        dest = os.path.join(self.d, "out.html")
        with self.assertRaises(Exception):
            generate_page(md, self.tpl, dest)
        self.assertFalse(os.path.exists(dest))

    def test_placeholder_text_in_body_not_replaced(self):
        md = self.write_md("# T\n\nuse {{ Title }} here")
        dest = os.path.join(self.d, "out.html")
        generate_page(md, self.tpl, dest)
        with open(dest) as f:
            self.assertIn("use {{ Title }} here", f.read())

    def test_real_site_files(self):
        dest = os.path.join(self.d, "public", "index.html")
        generate_page(
            os.path.join(ROOT, "content", "index.md"),
            os.path.join(ROOT, "template.html"),
            dest,
        )
        with open(dest) as f:
            out = f.read()
        self.assertIn("<title>Tolkien Fan Club</title>", out)
        self.assertIn('<img src="/images/tolkien.png"', out)
        self.assertNotIn("{{", out)


if __name__ == "__main__":
    unittest.main()
