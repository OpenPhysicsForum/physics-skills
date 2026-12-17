#!/usr/bin/env python3
"""Regression checks for safe, local figures in standalone readers."""

import base64
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import html
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reader import ValidationError, main, prepare_figure_assets, validate


# Actual 2-by-1 raster files; the tests need only the Python standard library.
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAIAAAABCAIAAAB7QOjdAAAAD0lEQVR4nGPUSAlgYGAAAAQyAN6Kyj7DAAAAAElFTkSuQmCC")
JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcp"
    "LDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIy"
    "MjIyMjIyMjIyMjIyMjIyMjL/wAARCAABAAIDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QA"
    "tRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3"
    "ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLD"
    "xMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QA"
    "tREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2"
    "Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6"
    "wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDj6KKKDxj/2Q==")
WEBP = base64.b64decode("UklGRi4AAABXRUJQVlA4ICIAAAAwAQCdASoCAAEAAUAmJZgAA3AA/vHcD//sX8rX8rUtgAAA")


def figure(src="figures/figure.png", *, extra="") -> str:
    return (f'<figure><img src="{html.escape(src, quote=True)}" '
            f'alt="Two colored pixels in a test image"{extra}>'
            '<figcaption><strong>Figure 1.</strong> A synthetic two-pixel raster.</figcaption></figure>')


def document(content=None) -> dict:
    return {
        "title": "A result with an original figure", "audience": "Researchers", "root_id": "result",
        "nodes": [{"id": "result", "title": "The result", "children": [],
                   "content_html": content if content is not None else figure(),
                   "sources": [{"label": "Original figure as a vector PDF", "url": "paper.pdf#page=4"}]}],
    }


class ReaderContents(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.images = []
        self.payload = ""
        self.in_payload = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "img":
            self.images.append(attrs)
        if tag == "script" and attrs.get("id") == "reader-data":
            self.in_payload = True

    def handle_data(self, text):
        if self.in_payload:
            self.payload += text

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_payload = False


class FigureMarkupTests(unittest.TestCase):
    def test_semantic_markup_dimensions_and_source_links_survive_validation(self):
        raw = document(figure(extra=' width="640" height="320"'))
        cleaned = validate(raw)
        self.assertEqual(cleaned["nodes"][0]["content_html"], raw["nodes"][0]["content_html"])
        self.assertEqual(cleaned["nodes"][0]["sources"], raw["nodes"][0]["sources"])
        # Schema validation remains filesystem independent. Figure-aware review
        # packets separately load the permitted images to fingerprint them.

    def test_standalone_image_alt_is_readable_content(self):
        validate(document('<img src="figure.png" alt="A small synthetic test image" />'))

    def test_src_and_nonempty_alt_are_required(self):
        for markup in ('<img alt="A loop">', '<img src="figure.png">',
                       '<img src="figure.png" alt="">', '<img src="figure.png" alt="  ">'):
            with self.subTest(markup=markup), self.assertRaisesRegex(ValidationError, "every <img>"):
                validate(document(markup))

    def test_dimensions_are_positive_ascii_integers(self):
        for attribute in ("width", "height"):
            for value in ("0", "00", "-2", "1.5", "1px", "100%", "1e2", "", " 2", "٢"):
                with self.subTest(attribute=attribute, value=value):
                    with self.assertRaisesRegex(ValidationError, "positive integer"):
                        validate(document(figure(extra=f' {attribute}="{value}"')))

    def test_active_duplicate_and_unapproved_attributes_are_rejected(self):
        for extra in (' onerror="alert(1)"', ' onclick="alert(1)"', ' style="display:none"',
                      ' srcset="https://example.org/figure.png 2x"', ' src="second.png"',
                      ' alt="Another description"', ' width'):
            with self.subTest(extra=extra), self.assertRaises(ValidationError):
                validate(document(figure(extra=extra)))
        for markup in ('<svg><image href="figure.png"></image></svg>',
                       '<figure onload="alert(1)"><p>Caption</p></figure>',
                       '<figcaption style="display:none">Caption</figcaption>',
                       '<img src="figure.png" alt="Figure"></img>'):
            with self.subTest(markup=markup), self.assertRaises(ValidationError):
                validate(document(markup))

    def test_nonlocal_ambiguous_and_nonraster_paths_are_rejected(self):
        for src in (
            "https://example.org/a.png", "http://example.org/a.png", "//example.org/a.png",
            "file:///tmp/a.png", "data:image/png;base64,AAAA", "javascript:alert(1)",
            "/tmp/a.png", "../a.png", "figures/../a.png", "figures/../../a.png",
            "figures/%2e%2e/a.png", "figures/%252e%252e/a.png", "%2ftmp/a.png",
            "C:/figures/a.png", "C:\\figures\\a.png", "figures\\a.png",
            "a.svg", "a.gif", "a.pdf", "a.png?download=1", "a.png#crop", "a.png?", "a.png#",
            "a.png%3fcrop=1", "a.png%23crop", "a%00.png", " a.png", "a.png ", "a\n.png",
        ):
            with self.subTest(src=src), self.assertRaisesRegex(ValidationError, "relative local"):
                validate(document(figure(src)))

    def test_external_links_still_belong_in_sources(self):
        with self.assertRaisesRegex(ValidationError, "put external URLs in sources"):
            validate(document('<p><a href="https://example.org/">Paper</a></p>' + figure()))
        raw = document()
        raw["nodes"][0]["sources"][0]["url"] = "https://example.org/paper.pdf"
        validate(raw)


class FigureAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name) / "work"
        self.directory.mkdir()
        self.input_path = self.directory / "work.json"

    def asset(self, name="figures/figure.png", content=PNG):
        path = self.directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def run_main(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main([str(self.input_path), *map(str, args)])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_all_supported_rasters_embed_exact_bytes_without_mutation(self):
        fixtures = (("figure.png", PNG, "image/png"), ("figure.jpg", JPEG, "image/jpeg"),
                    ("figure.jpeg", JPEG, "image/jpeg"), ("figure.webp", WEBP, "image/webp"))
        raw = document("".join(figure("figures/" + name) for name, _, _ in fixtures))
        for name, content, _ in fixtures:
            self.asset("figures/" + name, content)
        cleaned = validate(raw)
        original = deepcopy(cleaned)
        self.assertEqual(prepare_figure_assets(cleaned, self.input_path, embed=False), cleaned)
        embedded = prepare_figure_assets(cleaned, self.input_path)
        images = ReaderContents(embedded["nodes"][0]["content_html"]).images
        self.assertEqual(len(images), len(fixtures))
        for image, (_, content, mime) in zip(images, fixtures):
            prefix, encoded = image["src"].split(",", 1)
            self.assertEqual(prefix, f"data:{mime};base64")
            self.assertEqual(base64.b64decode(encoded), content)
        self.assertEqual(cleaned, original)
        self.assertIn('src="figures/figure.png"', raw["nodes"][0]["content_html"])

    def test_encoded_spaces_and_uppercase_extension_resolve_locally(self):
        self.asset("figures/original figure.PNG")
        cleaned = validate(document(figure("./figures/original%20figure.PNG")))
        embedded = prepare_figure_assets(cleaned, self.input_path)
        self.assertIn('src="data:image/png;base64,', embedded["nodes"][0]["content_html"])

    def test_missing_assets_fail_only_in_file_aware_pass(self):
        cleaned = validate(document())
        with self.assertRaisesRegex(ValidationError, "missing or not a regular file"):
            prepare_figure_assets(cleaned, self.input_path)

    def test_invalid_mismatched_and_incomplete_signatures_are_rejected(self):
        for name, content in (("figure.png", b""), ("figure.png", b"not an image"),
                              ("figure.png", b'<svg onload="alert(1)"></svg>'),
                              ("figure.png", JPEG), ("figure.png", PNG[:24]),
                              ("figure.jpg", PNG), ("figure.jpg", JPEG[:-2]),
                              ("figure.webp", WEBP[:-1])):
            with self.subTest(name=name, content=content[:12]):
                self.asset(name, content)
                with self.assertRaisesRegex(ValidationError, "file signature"):
                    prepare_figure_assets(validate(document(figure(name))), self.input_path)

    def test_directory_is_not_an_image(self):
        (self.directory / "directory.png").mkdir()
        with self.assertRaisesRegex(ValidationError, "not a regular file"):
            prepare_figure_assets(validate(document(figure("directory.png"))), self.input_path)

    def test_symlink_cannot_escape_input_directory(self):
        outside = Path(self.temp.name) / "outside.png"
        outside.write_bytes(PNG)
        (self.directory / "linked.png").symlink_to(outside)
        with self.assertRaisesRegex(ValidationError, "outside the input JSON directory"):
            prepare_figure_assets(validate(document(figure("linked.png"))), self.input_path)

    def test_internal_symlink_remains_usable(self):
        path = self.asset()
        (self.directory / "linked.png").symlink_to(path)
        embedded = prepare_figure_assets(validate(document(figure("linked.png"))), self.input_path)
        self.assertIn('src="data:image/png;base64,', embedded["nodes"][0]["content_html"])

    def test_build_embeds_static_and_dynamic_views_relative_to_input(self):
        self.asset()
        raw = document()
        raw["nodes"][0]["children"] = ["detail"]
        raw["nodes"][0]["logic"] = []
        raw["nodes"][0]["summary_html"] = raw["nodes"][0].pop("content_html") + '<p>Read <a href="#node=detail">detail</a>.</p>'
        raw["nodes"].append({**document()["nodes"][0], "id": "detail"})
        original_json = json.dumps(raw)
        self.input_path.write_text(original_json, encoding="utf-8")
        output = Path(self.temp.name) / "published" / "reader.html"
        code, _, error = self.run_main(output)
        self.assertEqual(code, 0, error)
        contents = ReaderContents(output.read_text(encoding="utf-8"))
        self.assertEqual(len(contents.images), 1)
        self.assertTrue(contents.images[0]["src"].startswith("data:image/png;base64,"))
        embedded = json.loads(contents.payload)
        for node in embedded["nodes"]:
            field = "summary_html" if node["children"] else "content_html"
            self.assertIn('src="data:image/png;base64,', node[field])
            self.assertNotIn('src="figures/', node[field])
        self.assertEqual(self.input_path.read_text(encoding="utf-8"), original_json)
        self.assertIn('href="paper.pdf#page=4"', output.read_text(encoding="utf-8"))

    def test_check_validates_assets_and_writes_nothing(self):
        self.input_path.write_text(json.dumps(document()), encoding="utf-8")
        output = self.directory / "reader.html"
        code, _, error = self.run_main(output, "--check")
        self.assertEqual(code, 1)
        self.assertIn("missing", error)
        self.asset(content=b"not a PNG")
        code, _, error = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("file signature", error)
        self.asset()
        code, message, error = self.run_main(output, "--check")
        self.assertEqual(code, 0, error)
        self.assertIn("Valid:", message)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
