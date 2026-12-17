"""Check that blind packets expose only approved public reading material.

All source text and SECRET_ markers below are synthetic test sentinels.
"""

import copy
import hashlib
import json
from pathlib import Path
import sys
import struct
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_review_packet import ValidationError, build_packet, save_packet


def pixel_png(red=0):
    def chunk(kind, value):
        return struct.pack('>I', len(value)) + kind + value + struct.pack('>I', zlib.crc32(kind + value))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes([0, red, 0, 0])))
            + chunk(b'IEND', b''))


def sample():
    # Deliberately fake leakage-detection markers, not credentials or real sources.
    source = [{"label": "SECRET_SOURCE_CITATION", "url": "https://example.org/SECRET_PAPER"}]
    def leaf(id, text):
        return {"id": id, "title": id.title(), "children": [], "content_html": f"<p>{text}</p>", "sources": source}
    return {
        "title": "SECRET_WORK_TITLE", "audience": "SECRET_SOURCE_METADATA", "root_id": "root",
        "nodes": [
            {"id": "root", "title": "Result", "children": ["prior", "step"], "logic": [{"from": ["prior"], "to": "step", "label": "Use input"}],
             "summary_html": '<p>Combine <a href="#node=prior">a prior result</a> and <a href="#node=step">the step</a>.</p>', "sources": source},
            leaf("prior", "PUBLIC_PREREQUISITE"),
            {"id": "step", "title": "Step", "children": ["detail"], "logic": [],
             "summary_html": '<p>The step follows from <a href="#node=detail">this guarantee</a>.</p>', "sources": source},
            leaf("detail", "SECRET_DESCENDANT_PROOF"),
        ],
    }


class PacketTest(unittest.TestCase):
    def test_root_has_child_titles_but_no_descendant_text_or_sources(self):
        packet = build_packet(sample(), "root")
        serialized = json.dumps(packet)
        self.assertNotIn("SECRET_", serialized)
        self.assertNotIn("PUBLIC_PREREQUISITE", serialized)
        self.assertEqual([n["id"] for n in packet["target"]["child_titles_only"]], ["prior", "step"])

    def test_approved_prerequisite_and_ancestor_are_public_text_only(self):
        packet = build_packet(sample(), "step", prerequisites=["prior"], context_nodes=["root"])
        serialized = json.dumps(packet)
        self.assertIn("PUBLIC_PREREQUISITE", serialized)
        self.assertNotIn("SECRET_", serialized)
        self.assertEqual(packet["available_node_ids"], ["step", "root", "prior"])

    def test_descendants_and_self_cannot_be_supplied_as_context(self):
        for args in ({"prerequisites": ["detail"]}, {"context_nodes": ["detail"]}, {"prerequisites": ["step"]}):
            with self.assertRaises(ValidationError):
                build_packet(sample(), "step", **args)

    def test_context_must_be_an_ancestor(self):
        with self.assertRaises(ValidationError):
            build_packet(sample(), "step", context_nodes=["prior"])

    def test_revision_tracks_reviewed_text_not_hidden_material(self):
        data = sample()
        original = build_packet(data, "step", prerequisites=["prior"])["revision"]
        changed = copy.deepcopy(data)
        changed["nodes"][3]["content_html"] = "<p>OTHER_SECRET_DETAIL</p>"
        self.assertEqual(original, build_packet(changed, "step", prerequisites=["prior"])["revision"])
        changed["nodes"][1]["content_html"] = "<p>Changed prerequisite guarantee</p>"
        self.assertNotEqual(original, build_packet(changed, "step", prerequisites=["prior"])["revision"])

    def test_leaf_packet_contains_its_complete_public_content(self):
        packet = build_packet(sample(), "prior")
        self.assertEqual(packet["target"]["kind"], "leaf")
        self.assertIn("PUBLIC_PREREQUISITE", packet["target"]["html"])
        self.assertEqual(packet["target"]["child_titles_only"], [])

    def test_hidden_figures_are_neither_read_nor_included(self):
        data = sample()
        before = build_packet(data, 'root')
        data['nodes'][3]['content_html'] += '<figure><img src="missing.png" alt="Hidden proof"><figcaption>SECRET_FIGURE</figcaption></figure>'
        self.assertEqual(before, build_packet(data, 'root'))

    def test_visible_figure_requires_file_context(self):
        data = sample()
        data['nodes'][1]['content_html'] += '<img src="plot.png" alt="Public plot">'
        with self.assertRaisesRegex(ValidationError, 'supply input_path'):
            build_packet(data, 'prior')

    def test_approved_figure_is_copied_and_hashed_but_hidden_figure_is_not(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / 'work.json'
            data = sample()
            data['nodes'][1]['content_html'] += '<figure><img src="plot.png" alt="Public plot"><figcaption>Public caption</figcaption></figure>'
            data['nodes'][3]['content_html'] += '<img src="missing.png" alt="Hidden proof">'
            image = pixel_png()
            (base / 'plot.png').write_bytes(image)
            packet = build_packet(data, 'step', prerequisites=['prior'], input_path=source)
            self.assertEqual(len(packet['images']), 1)
            asset = packet['images'][0]
            self.assertEqual(asset['referenced_by'], ['prior'])
            self.assertEqual(asset['sha256'], hashlib.sha256(image).hexdigest())
            self.assertNotIn(str(base), json.dumps(packet))
            output = base / 'isolated/step.json'
            save_packet(packet, output, source)
            self.assertEqual((output.parent / asset['path']).read_bytes(), image)
            self.assertEqual(json.loads(output.read_text()), packet)
            self.assertEqual(len(list((output.parent / 'images').iterdir())), 1)
            (base / 'plot.png').write_bytes(pixel_png(255))
            changed = build_packet(data, 'step', prerequisites=['prior'], input_path=source)
            self.assertNotEqual(packet['revision'], changed['revision'])
            with self.assertRaisesRegex(ValidationError, 'figure changed'):
                save_packet(packet, output, source)


if __name__ == "__main__":
    unittest.main()
