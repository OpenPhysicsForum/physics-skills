#!/usr/bin/env python3
"""Check optional source metadata and separate scientific/supporting sections."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reader import ValidationError, main, validate
from initial_view import render_source_sections


def document(sources=None):
    return {
        "title": "Source sections demonstration", "audience": "Reader tests", "root_id": "result",
        "nodes": [
            {"id": "result", "title": "Overview", "children": ["detail"], "logic": [],
             "summary_html": '<p>Explore <a href="#node=detail">the detail</a>.</p>',
             "sources": deepcopy(sources if sources is not None else [{"label": "Paper, theorem 1"}])},
            {"id": "detail", "title": "Detail", "children": [],
             "content_html": "<p>A labeled demonstration, not a scientific claim.</p>",
             "sources": [{"label": "Paper, lemma 2"}]},
        ],
    }


def mixed_sources():
    return [
        {"label": "Background one", "category": "background", "description": "A prerequisite theorem."},
        {"label": "Talk", "category": "supporting", "url": "https://example.org/talk", "description": "The author's walkthrough."},
        {"label": "Paper", "url": "sources/paper.pdf#page=12"},
        {"label": "Supplement", "category": "primary", "description": "The detailed proof."},
        {"label": "Code", "category": "supporting", "url": "https://example.org/code", "description": "Reproduces the example."},
        {"label": "Background two", "category": "background"},
    ]


def sections(sources):
    return ElementTree.fromstring('<article>' + render_source_sections(sources) + '</article>')


def labels(list_element):
    return [item.find('a').text if item.find('a') is not None else item.text for item in list_element]


class SourceSectionsTests(unittest.TestCase):
    def build(self, raw, directory):
        input_path = Path(directory) / 'work.json'
        output = Path(directory) / 'index.html'
        original = json.dumps(raw)
        input_path.write_text(original, encoding='utf-8')
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main([str(input_path), '--output', str(output)])
        self.assertEqual(code, 0, stderr.getvalue())
        self.assertEqual(input_path.read_text(encoding='utf-8'), original)
        return output

    def test_optional_fields_survive_validation_without_input_changes(self):
        raw = document(mixed_sources())
        original = deepcopy(raw)
        cleaned = validate(raw)
        self.assertEqual(cleaned['nodes'][0]['sources'], raw['nodes'][0]['sources'])
        self.assertEqual(raw, original)
        self.assertNotIn('category', cleaned['nodes'][0]['sources'][2])
        self.assertNotIn('description', cleaned['nodes'][0]['sources'][2])

    def test_legacy_sources_keep_the_flat_list(self):
        sources = [{'label': 'Paper'}, {'label': 'Notes', 'url': 'notes.pdf#page=2'}]
        cleaned = validate(document(sources))['nodes'][0]['sources']
        self.assertEqual(cleaned, sources)
        expected = ('<section class="sources"><h2 class="section-label">Source references</h2><ol>'
                    '<li>Paper</li><li><a href="notes.pdf#page=2" target="_blank" '
                    'rel="noopener noreferrer">Notes</a></li></ol></section>')
        self.assertEqual(render_source_sections(cleaned).replace('\n', ''), expected)

    def test_invalid_categories_and_descriptions_are_rejected(self):
        for category in (None, False, 42, [], {}, '', 'Primary', 'reference'):
            with self.subTest(category=category):
                raw = document([{'label': 'Paper', 'category': category}])
                with self.assertRaisesRegex(ValidationError, r'sources\[0\]\.category'):
                    validate(raw)
        for description in (None, False, 42, [], {}, '', '  ', *('text' + chr(code) for code in [*range(32), 127])):
            with self.subTest(description=description):
                raw = document([{'label': 'Paper', 'description': description}])
                with self.assertRaisesRegex(ValidationError, r'sources\[0\]\.description'):
                    validate(raw)

    def test_each_node_still_requires_scientific_sources(self):
        for invalid in (None, {}, [], [{'label': 'Talk', 'category': 'supporting'}]):
            for index in (0, 1):
                with self.subTest(invalid=invalid, node=index):
                    raw = document()
                    raw['nodes'][index]['sources'] = invalid
                    with self.assertRaisesRegex(ValidationError, 'sources:'):
                        validate(raw)
        raw = document()
        del raw['nodes'][0]['sources']
        with self.assertRaisesRegex(ValidationError, 'sources:'):
            validate(raw)
        # Background citations can be the scientific sources for a background node.
        validate(document([{'label': 'Earlier theorem', 'category': 'background'}]))

    def test_categories_retain_existing_url_safety_rules(self):
        for category in ('primary', 'supporting', 'background'):
            for url in ('javascript:alert(1)', '//example.org/talk', 'https://user:pass@example.org',
                        'talk%0a.html', 'notes\\talk.html', 'data:text/html,hello'):
                with self.subTest(category=category, url=url):
                    raw = document([{'label': 'Paper'}, {'label': 'Resource', 'category': category, 'url': url}])
                    with self.assertRaisesRegex(ValidationError, r'sources\[1\]\.url'):
                        validate(raw)

    def test_supporting_materials_are_a_sibling_after_ordered_references(self):
        article = sections(mixed_sources())
        self.assertEqual([section.get('class') for section in article], ['sources', 'supporting-materials'])
        reference, supporting = article
        self.assertEqual([heading.text for heading in reference.findall('h3')],
                         ['Paper and primary sources', 'Background literature'])
        self.assertEqual([labels(citations) for citations in reference.findall('ol')],
                         [['Paper', 'Supplement'], ['Background one', 'Background two']])
        self.assertEqual(supporting.find('h2').text, 'Supporting Materials')
        self.assertEqual(labels(supporting.find('ol')), ['Talk', 'Code'])
        for section in article:
            self.assertIsNone(section.find('section'))

    def test_empty_groups_are_omitted_and_descriptions_do_not_require_categories(self):
        article = sections([{'label': 'Paper', 'description': 'The proof.'},
                            {'label': 'Talk', 'category': 'supporting'}])
        self.assertEqual(len(article), 2)
        self.assertEqual(article[0].findall('h3'), [])
        self.assertEqual(article[0].find('ol/li/p').text, 'The proof.')
        background = sections([{'label': 'Earlier theorem', 'category': 'background'}])
        self.assertEqual(len(background), 1)
        self.assertEqual([heading.text for heading in background[0].findall('h3')], ['Background literature'])
        primary = sections([{'label': 'Paper', 'category': 'primary'}])
        self.assertEqual(primary[0].findall('h3'), [])

    def test_metadata_is_literal_text_in_initial_html_and_embedded_payload(self):
        raw = document([{'label': 'Paper <one> & "two"', 'category': 'primary'}, {
            'label': 'Talk </script><img src="bad">', 'category': 'supporting',
            'url': 'https://example.org/talk?title="x"&part=<one>',
            'description': '<script>alert("x")</script> & __TITLE__ <!--SITE_FOOTER--> \u2028\u2029',
        }])
        article = sections(validate(raw)['nodes'][0]['sources'])
        self.assertEqual(article[0].find('ol/li').text, raw['nodes'][0]['sources'][0]['label'])
        material = article[1].find('ol/li')
        self.assertEqual([child.tag for child in material], ['a', 'p'])
        self.assertEqual(material.find('a').text, raw['nodes'][0]['sources'][1]['label'])
        self.assertEqual(material.find('a').get('href'), raw['nodes'][0]['sources'][1]['url'])
        self.assertEqual(material.find('p').text, raw['nodes'][0]['sources'][1]['description'])
        with tempfile.TemporaryDirectory() as directory:
            html = self.build(raw, directory).read_text(encoding='utf-8')
        payload = re.search(r'<script type="application/json" id="reader-data">(.*?)</script>', html, re.S).group(1)
        self.assertEqual(json.loads(payload)['nodes'][0]['sources'], raw['nodes'][0]['sources'])
        self.assertNotIn('<', payload)
        self.assertNotIn('\u2028', payload)
        self.assertNotIn('\u2029', payload)
        self.assertEqual(html.count('<script'), 2)

    @unittest.skipUnless(shutil.which('node'), 'Node.js is required for dynamic reader checks')
    def test_generated_static_and_dynamic_sources_match_across_navigation(self):
        cases = [
            [{'label': 'Paper'}, {'label': 'Notes', 'url': 'sources/notes.pdf#page=2'}],
            [{'label': 'Paper', 'category': 'primary'}],
            [{'label': 'Background', 'category': 'background'}],
            [{'label': 'Paper', 'description': 'Proof <detail> & context.'}, {'label': 'Talk', 'category': 'supporting'}],
            mixed_sources(),
            [{'label': 'Paper'}, {'label': '</script><img src="bad">', 'category': 'supporting',
              'description': '<script>alert("x")</script> & __TITLE__',
              'url': 'https://example.org/talk?title="x"&part=<one>'}],
        ]
        for sources in cases:
            with self.subTest(sources=sources), tempfile.TemporaryDirectory() as directory:
                raw = document(sources)
                raw['nodes'][1]['sources'] = deepcopy(list(reversed(sources)))
                output = self.build(raw, directory)
                result = subprocess.run([shutil.which('node'), str(Path(__file__).with_name('test_reader_runtime.cjs')),
                                         str(output), '--sources-only'], capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
