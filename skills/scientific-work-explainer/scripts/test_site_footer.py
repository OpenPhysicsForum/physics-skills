#!/usr/bin/env python3
"""Check the public footer's static rendering, safe text, and legacy inputs."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reader import ValidationError, main, validate
from initial_view import render_site_footer


def document():
    return {
        "title": "A scientific work", "audience": "Researchers", "root_id": "result",
        "nodes": [{"id": "result", "title": "The result", "children": [],
                   "content_html": "<p>The complete result.</p>",
                   "sources": [{"label": "The original work"}]}],
    }


def footer():
    return {"credit": "This is created by A. Reader with a model (not recorded).",
            "rights": "See the verified source terms and credits."}


class Contents(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.elements = []
        self.paragraphs = []
        self.payload = ""
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.elements.append((tag, attributes, list(self.stack)))
        if tag == "p" and any(a.get("id") == "site-footer" for _, a in self.stack):
            self.paragraphs.append("")
        if tag not in {"meta", "link", "hr", "br", "img", "input"}:
            self.stack.append((tag, attributes))

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_data(self, text):
        if any(a.get("id") == "site-footer" for _, a in self.stack):
            if any(tag == "p" for tag, _ in self.stack):
                self.paragraphs[-1] += text
        if any(a.get("id") == "reader-data" for _, a in self.stack):
            self.payload += text


class SiteFooterTests(unittest.TestCase):
    def build(self, raw):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "work.json"
            output = Path(directory) / "index.html"
            original_json = json.dumps(raw)
            input_path.write_text(original_json, encoding="utf-8")
            stdout, stderr = io.StringIO(), io.StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = main([str(input_path), "--output", str(output)])
            self.assertEqual(code, 0, stderr.getvalue())
            self.assertEqual(input_path.read_text(encoding="utf-8"), original_json)
            return output.read_text(encoding="utf-8")

    def test_old_data_still_validates_and_builds_without_footer(self):
        raw = document()
        self.assertNotIn("site_footer", validate(raw))
        self.assertEqual(render_site_footer(validate(raw)), "")
        contents = Contents(self.build(raw))
        self.assertFalse(any(tag == "footer" for tag, _, _ in contents.elements))
        self.assertNotIn("site_footer", json.loads(contents.payload))

    def test_static_footer_is_readable_outside_dynamic_article_and_main(self):
        raw = document()
        raw["site_footer"] = footer()
        original = deepcopy(raw)
        contents = Contents(self.build(raw))
        matches = [(attrs, ancestors) for tag, attrs, ancestors in contents.elements if tag == "footer"]
        self.assertEqual(len(matches), 1)
        attrs, ancestors = matches[0]
        self.assertEqual(attrs["id"], "site-footer")
        self.assertEqual([tag for tag, _ in ancestors], ["html", "body"])
        self.assertFalse({"hidden", "contenteditable", "style"} & attrs.keys())
        self.assertEqual(contents.paragraphs, [raw["site_footer"]["credit"], raw["site_footer"]["rights"]])
        inside = [(tag, attrs) for tag, attrs, ancestors in contents.elements
                  if any(a.get("id") == "site-footer" for _, a in ancestors)]
        self.assertEqual([tag for tag, _ in inside], ["p", "p"])
        self.assertEqual(json.loads(contents.payload)["site_footer"], raw["site_footer"])
        self.assertEqual(raw, original)

    def test_markup_entities_and_template_tokens_remain_literal_text(self):
        raw = document()
        raw["site_footer"] = {
            "credit": 'A. Reader & O\'Brien <script>alert("x")</script> __TITLE__',
            "rights": '</script><img src="x" onerror="alert(1)"> <!--SITE_FOOTER--> __READER_DATA__',
            "rights_url": 'https://example.org/rights?owner="O\'Brien"&part=<one>',
        }
        source = self.build(raw)
        contents = Contents(source)
        self.assertEqual(contents.paragraphs, [raw["site_footer"]["credit"], raw["site_footer"]["rights"]])
        inside = [(tag, attrs) for tag, attrs, ancestors in contents.elements
                  if any(a.get("id") == "site-footer" for _, a in ancestors)]
        self.assertEqual([tag for tag, _ in inside], ["p", "p", "a"])
        link = inside[-1][1]
        self.assertEqual(link, {"href": raw["site_footer"]["rights_url"]})
        self.assertEqual(json.loads(contents.payload)["site_footer"], raw["site_footer"])
        self.assertEqual(sum(tag == "script" for tag, _, _ in contents.elements), 2)

    def test_http_and_relative_rights_links_survive_unchanged(self):
        for url in ("rights.html", "credits/rights%20notice.html#terms",
                    "https://example.org/license?work=one&version=2", "http://example.org/rights"):
            with self.subTest(url=url):
                raw = document()
                raw["site_footer"] = {**footer(), "rights_url": url}
                cleaned = validate(raw)
                self.assertEqual(cleaned["site_footer"]["rights_url"], url)
                contents = Contents(render_site_footer(cleaned))
                links = [attrs for tag, attrs, _ in contents.elements if tag == "a"]
                self.assertEqual(links, [{"href": url}])

    def test_unsafe_or_empty_rights_urls_are_rejected(self):
        for url in (None, "", " ", "javascript:alert(1)", "data:text/html,example",
                    "file:///tmp/rights.html", "//example.org/rights", "/rights.html",
                    "https://user:password@example.org/rights", "rights\\notice.html",
                    "rights\n.html", "rights%0a.html", "rights%00.html", "rights%5cnotice.html",
                    "%2f%2fexample.org/rights", "javascript%3aalert(1)"):
            with self.subTest(url=url):
                raw = document()
                raw["site_footer"] = {**footer(), "rights_url": url}
                with self.assertRaisesRegex(ValidationError, "site_footer.rights_url"):
                    validate(raw)

    def test_present_footer_requires_both_plain_text_fields(self):
        for value in (None, [], "credit", {}, {"credit": "Creator"}, {"rights": "Terms"}):
            with self.subTest(value=value):
                raw = document()
                raw["site_footer"] = value
                with self.assertRaisesRegex(ValidationError, "site_footer"):
                    validate(raw)
        for field in ("credit", "rights"):
            for value in (None, 42, {}, [], "", "  ", "text\x00", "text\n", "text\x7f"):
                with self.subTest(field=field, value=value):
                    raw = document()
                    raw["site_footer"] = {**footer(), field: value}
                    with self.assertRaisesRegex(ValidationError, f"site_footer.{field}"):
                        validate(raw)

    def test_private_approval_metadata_cannot_enter_footer_payload(self):
        raw = document()
        raw["site_footer"] = {**footer(), "approval": {"conversation_id": "private"}}
        with self.assertRaisesRegex(ValidationError, "keep approval records private"):
            validate(raw)


if __name__ == "__main__":
    unittest.main()
