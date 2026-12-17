"""Source-level regression checks for the visible, script-free initial view."""

from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from initial_view import BOX_WIDTH, TITLE_WIDTH, _title_lines, render_initial_article, render_initial_graph


class Elements(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.elements = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


def sample():
    return {
        'root_id': 'result',
        'nodes': [
            {'id': 'result', 'title': 'How two independent inputs support the final conclusion',
             'children': ['observation', 'estimates', 'conclusion'], 'summary_html': '<p>Root summary</p>',
             'sources': [{'label': 'Synthetic test fixture'}]},
            {'id': 'observation', 'title': 'The first independent input', 'children': []},
            {'id': 'estimates', 'title': 'The second input contains two parallel cases', 'children': ['first-case', 'second-case']},
            {'id': 'first-case', 'title': 'The first case supplies one estimate', 'children': []},
            {'id': 'second-case', 'title': 'The second case supplies another estimate', 'children': []},
            {'id': 'conclusion', 'title': 'Both inputs support the final conclusion', 'children': []},
        ],
    }


class InitialViewTest(unittest.TestCase):
    def test_explicit_word_wrapping_handles_long_words_without_hyphen_breaking(self):
        self.assertEqual(_title_lines('    alpha\n beta    '), ['alpha beta'])
        self.assertEqual(_title_lines('A short-word another-word third'), ['A short-word another-word', 'third'])
        self.assertEqual(_title_lines('x' * 60), ['x' * 29, 'x' * 29, 'xx'])
        self.assertTrue(all(len(line) <= TITLE_WIDTH for line in _title_lines(sample()['nodes'][0]['title'])))

    def test_only_collapsed_root_is_visible_before_script_startup(self):
        data = sample()
        graph = render_initial_graph(data)
        elements = Elements(graph).elements
        cards = [a for tag, a in elements if 'flow-node' in a.get('class', '').split()]
        self.assertEqual([card['data-node-id'] for card in cards], ['result'])
        self.assertIn('selected', cards[0]['class'].split())
        self.assertEqual(cards[0]['style'], 'left:24px;top:24px;width:260px;height:128px')
        self.assertFalse(any(tag in ('path', 'marker') for tag, attrs in elements))
        stage = next(attrs for tag, attrs in elements if attrs.get('id') == 'graph-stage')
        self.assertEqual(stage['style'], 'width:308px;height:176px')
        link = next(attrs for tag, attrs in elements if attrs.get('class') == 'flow-node-link')
        self.assertEqual(link['href'], '#node=result')
        self.assertEqual(link['title'], data['nodes'][0]['title'])
        self.assertEqual(link['aria-label'], data['nodes'][0]['title'])
        self.assertEqual(link['aria-current'], 'page')
        self.assertEqual(link['aria-expanded'], 'false')
        buttons = [attrs for tag, attrs in elements if tag == 'button']
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0]['data-toggle'], 'result')
        self.assertEqual(buttons[0]['aria-expanded'], 'false')
        self.assertIn('+ Expand steps</button>', graph)
        self.assertIn('<span class="flow-title-line">How two independent inputs</span>', graph)
        self.assertIn('<span class="flow-title-line">support the final conclusion</span>', graph)
        self.assertNotIn('The first independent input', graph)

    def test_large_tree_also_starts_at_collapsed_root(self):
        data = sample()
        for index in range(5):
            node_id = f'extra-{index}'
            data['nodes'][2]['children'].append(node_id)
            data['nodes'].append({'id': node_id, 'title': 'Extra detail', 'children': []})
        elements = Elements(render_initial_graph(data)).elements
        cards = [attrs for tag, attrs in elements if 'flow-node' in attrs.get('class', '').split()]
        self.assertEqual([card['data-node-id'] for card in cards], ['result'])
        toggles = {a['data-toggle']: a for tag, a in elements if tag == 'button'}
        self.assertEqual(set(toggles), {'result'})
        self.assertEqual(toggles['result']['aria-expanded'], 'false')

    def test_title_attribute_and_source_escaping_preserves_authored_prose(self):
        data = sample()
        data['nodes'][0]['title'] = '<script> & "proof"'
        data['nodes'][0]['sources'] = [{'label': 'Source <one> & "two"', 'url': 'paper.pdf?q="a"&page=1'}]
        data['nodes'][0]['dependencies'] = ['conclusion']
        graph = render_initial_graph(data)
        article = render_initial_article(data)
        self.assertNotIn('<script>', graph + article)
        self.assertIn('&lt;script&gt;', graph)
        self.assertIn('Root summary', article)
        elements = Elements(article).elements
        source_link = next(a for tag, a in elements if tag == 'a' and a.get('target') == '_blank')
        self.assertEqual(source_link['href'], 'paper.pdf?q="a"&page=1')
        self.assertIn('Context and related results', article)
        self.assertEqual(sum(tag == 'a' and a.get('href', '').startswith('#node=') for tag, a in elements), 4)

    def test_single_leaf_root_has_no_toggle_or_edges(self):
        data = {'root_id': 'one', 'nodes': [{'id': 'one', 'title': 'Single result', 'children': [], 'content_html': '<p>Full explanation</p>', 'sources': [{'label': 'Source'}]}]}
        elements = Elements(render_initial_graph(data)).elements
        self.assertFalse(any(tag in ('button', 'path') for tag, attrs in elements))
        card = next(attrs for tag, attrs in elements if 'flow-node' in attrs.get('class', '').split())
        self.assertEqual(card['data-node-id'], 'one')
        self.assertIn(f'width:{BOX_WIDTH}px;height:75px', card['style'])
        link = next(attrs for tag, attrs in elements if attrs.get('class') == 'flow-node-link')
        self.assertNotIn('aria-expanded', link)
        article = render_initial_article(data)
        self.assertIn('Full explanation', article)
        self.assertNotIn('Explore the parts', article)


if __name__ == '__main__':
    unittest.main()
