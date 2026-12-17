#!/usr/bin/env python3
"""Regression checks for explicit sibling prerequisites in the reader schema."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reader import ValidationError, validate


def example() -> dict:
    return {
        "title": "A small argument",
        "audience": "Researchers",
        "root_id": "result",
        "nodes": [
            {
                "id": "result",
                "title": "The result",
                "children": ["a", "b", "c"],
                "logic": [],
                "summary_html": '<p>Combine <a href="#node=a">A</a>, '
                                '<a href="#node=b">B</a>, and '
                                '<a href="#node=c">C</a>.</p>',
                "sources": [{"label": "Example source, theorem 1"}],
            },
            *[
                {
                    "id": name,
                    "title": name.upper(),
                    "children": [],
                    "content_html": "<p>Explanation.</p>",
                    "sources": [{"label": "Example source, lemma " + name}],
                }
                for name in ("a", "b", "c")
            ],
        ],
    }


def relation(inputs: list[str], output: str) -> dict:
    return {"from": inputs, "to": output, "label": "Use the inputs"}


class LogicValidationTests(unittest.TestCase):
    def setUp(self):
        self.document = example()
        self.root = self.document["nodes"][0]

    def test_explicit_parallel_parts_create_no_arrows(self):
        self.document["nodes"][2]["dependencies"] = ["a"]
        cleaned = validate(self.document)
        self.assertEqual(cleaned["nodes"][0]["logic"], [])
        self.assertEqual(cleaned["nodes"][2]["dependencies"], ["a"])
        self.assertEqual(cleaned["nodes"][2]["logic"], [])

    def test_joint_inputs_remain_one_relation(self):
        self.root["logic"] = [relation(["a", "b"], "c")]
        cleaned = validate(self.document)
        self.assertEqual(cleaned["nodes"][0]["logic"], self.root["logic"])
        self.root["logic"][0]["from"].clear()
        self.assertEqual(cleaned["nodes"][0]["logic"][0]["from"], ["a", "b"])

    def test_ordered_steps_are_accepted(self):
        self.root["logic"] = [relation(["a"], "b"), relation(["b"], "c")]
        self.assertEqual(len(validate(self.document)["nodes"][0]["logic"]), 2)

    def test_branches_require_explicit_logic(self):
        del self.root["logic"]
        with self.assertRaisesRegex(ValidationError, "branches must explicitly"):
            validate(self.document)

    def test_unknown_or_non_child_nodes_are_rejected(self):
        for inputs, output in [(["missing"], "b"), (["a"], "missing"), (["result"], "b")]:
            with self.subTest(inputs=inputs, output=output):
                self.root["logic"] = [relation(inputs, output)]
                with self.assertRaisesRegex(ValidationError, "not a direct child"):
                    validate(self.document)

    def test_self_requirement_is_rejected(self):
        self.root["logic"] = [relation(["a", "b"], "b")]
        with self.assertRaisesRegex(ValidationError, "cannot require itself"):
            validate(self.document)

    def test_cycle_is_rejected(self):
        self.root["logic"] = [relation(["a"], "b"), relation(["b"], "c"), relation(["c"], "a")]
        with self.assertRaisesRegex(ValidationError, "contain a cycle"):
            validate(self.document)

    def test_repeated_pair_across_joint_rules_is_rejected(self):
        self.root["logic"] = [relation(["a", "b"], "c"), relation(["a"], "c")]
        with self.assertRaisesRegex(ValidationError, "repeated prerequisite pair"):
            validate(self.document)

    def test_empty_and_repeated_inputs_are_rejected(self):
        for inputs, message in [([], "nonempty list"), (["a", "a"], "repeated child id")]:
            with self.subTest(inputs=inputs):
                self.root["logic"] = [relation(inputs, "c")]
                with self.assertRaisesRegex(ValidationError, message):
                    validate(self.document)

    def test_labels_are_required_and_short(self):
        for label in (None, "", " " * 5, "x" * 121):
            with self.subTest(label=label):
                rule = relation(["a"], "b")
                if label is None:
                    del rule["label"]
                else:
                    rule["label"] = label
                self.root["logic"] = [rule]
                with self.assertRaisesRegex(ValidationError, "label:"):
                    validate(self.document)

    def test_malformed_relation_types_are_rejected(self):
        for rules in ({}, ["a"], [{"from": "a", "to": "b", "label": "Use A"}],
                      [{"from": [4], "to": "b", "label": "Use A"}]):
            with self.subTest(rules=rules):
                self.root["logic"] = rules
                with self.assertRaises(ValidationError):
                    validate(self.document)

    def test_leaf_accepts_empty_logic_but_not_relations(self):
        leaf = self.document["nodes"][1]
        leaf["logic"] = []
        validate(self.document)
        leaf["logic"] = [relation(["b"], "c")]
        with self.assertRaisesRegex(ValidationError, "leaves cannot"):
            validate(self.document)

    def test_relation_cannot_reach_into_a_grandchild(self):
        nested = deepcopy(self.document["nodes"][1])
        nested["id"] = "grandchild"
        self.document["nodes"].append(nested)
        branch = self.document["nodes"][1]
        branch["children"] = ["grandchild"]
        branch["logic"] = []
        del branch["content_html"]
        branch["summary_html"] = '<p>Use <a href="#node=grandchild">the nested result</a>.</p>'
        self.root["logic"] = [relation(["grandchild"], "b")]
        with self.assertRaisesRegex(ValidationError, "not a direct child"):
            validate(self.document)


if __name__ == "__main__":
    unittest.main()
