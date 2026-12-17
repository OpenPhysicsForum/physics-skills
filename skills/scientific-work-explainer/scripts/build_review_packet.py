#!/usr/bin/env python3
"""Create a source-blind, one-node reading packet from a validated explanation.

Run this as the source-aware author. Give reviewers only the resulting packet,
never the input JSON or this command's broader workspace. This is data filtering,
not a filesystem sandbox.
"""

from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reader import ValidationError, load_figure_asset, require, validate


DEFAULT_AUDIENCE = (
    "A graduate student in the work's field with standard graduate coursework, "
    "but no knowledge of this work or its private terminology."
)


def reading(node: dict) -> dict:
    """Copy only the text the reader can see at this node's current level."""
    return {
        "id": node["id"],
        "title": node["title"],
        "kind": "summary" if node["children"] else "leaf",
        "html": node["summary_html" if node["children"] else "content_html"],
    }


class ImageSources(HTMLParser):
    def __init__(self, fragment: str):
        super().__init__(convert_charrefs=True)
        self.sources: list[str] = []
        self.feed(fragment)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "img":
            self.sources.append(dict(attrs)["src"])


def packet_images(readings: list[dict], input_path: Path | None) -> list[dict]:
    """Hash only figures visible in the approved readings, never descendants."""
    images: dict[str, dict] = {}
    for node in readings:
        for source in ImageSources(node["html"]).sources:
            require(input_path is not None,
                    "reviewed text contains a figure: supply input_path to include its image hash")
            if source not in images:
                content, mime = load_figure_asset(source, input_path, "review packet")
                digest = hashlib.sha256(content).hexdigest()
                suffix = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}[mime]
                images[source] = {"source": source, "path": f"images/{digest}{suffix}",
                                  "sha256": digest, "media_type": mime, "referenced_by": []}
            if node["id"] not in images[source]["referenced_by"]:
                images[source]["referenced_by"].append(node["id"])
    return list(images.values())


def save_packet(packet: dict, output: Path, input_path: Path) -> None:
    """Save a packet and just its permitted companion image files."""
    output.parent.mkdir(parents=True, exist_ok=True)
    for asset in packet.get("images", []):
        content, _ = load_figure_asset(asset["source"], input_path, "review packet")
        require(hashlib.sha256(content).hexdigest() == asset["sha256"],
                "figure changed while preparing packet; regenerate the packet")
        destination = output.parent / asset["path"]
        require(destination.resolve().is_relative_to(output.parent.resolve()),
                "packet image destination must stay beside the packet")
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            require(destination.read_bytes() == content, "packet image destination has conflicting content")
        else:
            destination.write_bytes(content)
    output.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_packet(raw: dict, node_id: str, audience: str = DEFAULT_AUDIENCE,
                 prerequisites: list[str] | None = None,
                 context_nodes: list[str] | None = None, *,
                 input_path: Path | None = None) -> dict:
    data = validate(raw)
    nodes = {node["id"]: node for node in data["nodes"]}
    require(node_id in nodes, f"unknown target node: {node_id!r}")
    require(isinstance(audience, str) and bool(audience.strip()), "audience must be nonempty")
    prerequisites = prerequisites or []
    context_nodes = context_nodes or []
    supplied = prerequisites + context_nodes
    require(len(supplied) == len(set(supplied)), "provide each context/prerequisite node only once")
    descendants = set()
    pending = list(nodes[node_id]["children"])
    while pending:
        child = pending.pop()
        descendants.add(child)
        pending.extend(nodes[child]["children"])
    parents = {child: node["id"] for node in nodes.values() for child in node["children"]}
    ancestors = set()
    current = node_id
    while current in parents:
        current = parents[current]
        ancestors.add(current)
    for other in supplied:
        require(other in nodes, f"unknown context/prerequisite node: {other!r}")
        require(other != node_id, "the target cannot be its own prerequisite or context")
        require(other not in descendants,
                f"{other!r} is a descendant of the target; lower-level details must remain hidden")
    for other in context_nodes:
        require(other in ancestors, f"context node {other!r} must be an ancestor of the target")

    target = nodes[node_id]
    packet = {
        "packet_version": 1,
        "audience": audience,
        "reading_boundary": (
            "Assess only this packet using the stated graduate background. Do not read "
            "the source paper, full explanation, other files, or linked descendants. "
            "Ask the author for an unavailable prerequisite when necessary. Prior "
            "knowledge of the specific work must not fill a gap in the displayed text."
        ),
        "target": {
            **reading(target),
            "child_titles_only": [
                {"id": child, "title": nodes[child]["title"]}
                for child in target["children"]
            ],
            "local_logic": target["logic"],
        },
        "prior_context": [reading(nodes[other]) for other in context_nodes],
        "prerequisites": [reading(nodes[other]) for other in prerequisites],
        "available_node_ids": [node_id, *context_nodes, *prerequisites],
    }
    images = packet_images([packet["target"], *packet["prior_context"], *packet["prerequisites"]], input_path)
    if images:
        packet["images"] = images
        packet["reading_boundary"] = packet["reading_boundary"].replace(
            "other files,", "files not listed under images,") + (
            " Inspect the actual pixels of every listed image, using its path relative to "
            "this packet's directory. These exact image files are permitted context; "
            "do not explore their surrounding directories. Alt text is not a substitute "
            "for inspecting the figure. If image viewing is unavailable, report that limitation."
        )
    serialized = json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    packet["revision"] = "sha256:" + hashlib.sha256(serialized.encode()).hexdigest()
    return packet


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Complete work JSON, read by the author only")
    parser.add_argument("--node", required=True, help="One target node")
    parser.add_argument("--output", type=Path, required=True, help="Isolated packet for a fresh reviewer")
    parser.add_argument("--audience", default=DEFAULT_AUDIENCE)
    parser.add_argument("--prerequisite", action="append", default=[], help="Approved prior node; repeat as needed")
    parser.add_argument("--context-node", action="append", default=[], help="Public ancestor summary; repeat as needed")
    args = parser.parse_args(argv)
    if args.input.resolve() == args.output.resolve():
        parser.error("input and output paths must differ")
    try:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        packet = build_packet(raw, args.node, args.audience, args.prerequisite, args.context_node,
                              input_path=args.input)
        save_packet(packet, args.output, args.input)
        print(f"Built blind packet for {args.node!r}: {packet['revision']}")
        return 0
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
