#!/usr/bin/env python3
"""Validate a structured explanation and package its reader as a single HTML file."""

from __future__ import annotations

import argparse
import base64
import html
from html.parser import HTMLParser
import json
import mimetypes
from pathlib import Path, PurePosixPath
import re
import sys
from typing import Callable
from urllib.parse import unquote, urlsplit

# Resolve this bundled helper even when Python disables automatic script paths.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from initial_view import render_initial_article, render_initial_graph, render_site_footer


ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\Z")
TAGS = {
    "p", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "dl", "dt", "dd",
    "a", "strong", "em", "b", "i", "sub", "sup", "code", "pre", "blockquote",
    "br", "hr", "span", "div", "small", "table", "caption", "thead", "tbody",
    "tfoot", "tr", "th", "td", "figure", "figcaption", "img",
}
VOID_TAGS = {"br", "hr", "img"}
CLASSES = {"math", "equation", "note", "routine", "key-step"}
IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
SOURCE_CATEGORIES = {"primary", "supporting", "background"}


class ValidationError(ValueError):
    """An author-correctable input error."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def nonempty(value: object, where: str) -> str:
    require(isinstance(value, str) and bool(value.strip()), f"{where}: expected nonempty text")
    return value


def url_is_safe(value: str) -> bool:
    try:
        decoded = unquote(value)
        if (any(ord(char) < 33 or ord(char) == 127 for char in value)
                or any(ord(char) < 32 or ord(char) == 127 for char in decoded)
                or "\\" in decoded):
            return False
        parsed = urlsplit(value)
        if parsed.scheme:
            return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.hostname)
            and not parsed.username
            and not parsed.password
            )
        # Relative source files are resolved beside the exported HTML. Never
        # interpret a protocol-relative host or an encoded scheme as local.
        return (not parsed.netloc and bool(parsed.path)
                and not decoded.startswith("/")
                and not urlsplit(decoded).scheme
                and not urlsplit(decoded).netloc)
    except ValueError:
        return False


def validate_site_footer(value: object) -> dict:
    """Validate public footer text without accepting private approval metadata."""
    require(isinstance(value, dict), "site_footer: expected an object")
    require(set(value) <= {"credit", "rights", "rights_url"},
            "site_footer: only credit, rights, and rights_url are supported; keep approval records private")
    footer = {}
    for field in ("credit", "rights"):
        text = nonempty(value.get(field), f"site_footer.{field}")
        require(not any(ord(char) < 32 or ord(char) == 127 for char in text),
                f"site_footer.{field}: use plain text without control characters")
        footer[field] = text
    if "rights_url" in value:
        url = nonempty(value["rights_url"], "site_footer.rights_url")
        require(url_is_safe(url),
                "site_footer.rights_url: expected an http(s) URL or relative source path; "
                "credentials, backslashes, controls, and protocol-relative URLs are not allowed")
        footer["rights_url"] = url
    return footer


def local_image_path(value: str, where: str) -> PurePosixPath:
    """Validate an authored image URL without consulting the filesystem."""
    message = (f"{where}: image src must be a relative local PNG, JPEG, or WebP path; "
               "URLs, absolute paths, traversal, queries, and fragments are not allowed")
    try:
        decoded = unquote(value, errors="strict")
        parsed = urlsplit(decoded)
    except (ValueError, UnicodeError) as error:
        raise ValidationError(message) from error
    require(bool(decoded) and decoded == decoded.strip()
            and not any(ord(char) < 32 or ord(char) == 127 for char in decoded)
            and "\\" not in decoded and "%" not in decoded
            and not parsed.scheme and not parsed.netloc
            and "?" not in decoded and "#" not in decoded, message)
    path = PurePosixPath(decoded)
    require(not path.is_absolute() and ".." not in path.parts
            and path.suffix.lower() in IMAGE_TYPES, message)
    return path


def raster_image_type(content: bytes) -> str | None:
    """Recognize raster signatures and reject clearly incomplete containers.

    This deliberately has no image-library dependency. It checks file identity,
    not every compressed pixel; the browser remains responsible for decoding.
    """
    if (len(content) >= 45 and content.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            and int.from_bytes(content[16:20], "big") > 0
            and int.from_bytes(content[20:24], "big") > 0
            and content.endswith(b"\x00\x00\x00\x00IEND\xaeB`\x82")):
        return "image/png"
    if len(content) >= 4 and content.startswith(b"\xff\xd8\xff") and content.endswith(b"\xff\xd9"):
        return "image/jpeg"
    if (len(content) >= 20 and content[:4] == b"RIFF" and content[8:12] == b"WEBP"
            and int.from_bytes(content[4:8], "little") == len(content) - 8
            and content[12:16] in {b"VP8 ", b"VP8L", b"VP8X"}):
        return "image/webp"
    return None


class SafeFragment(HTMLParser):
    """Re-serialize an explicit allowlist; reject active or ambiguous HTML."""

    def __init__(self, where: str, known_ids: set[str], *,
                 image_resolver: Callable[[str], str] | None = None):
        super().__init__(convert_charrefs=True)
        self.where = where
        self.known_ids = known_ids
        self.image_resolver = image_resolver
        self.stack: list[str] = []
        self.parts: list[str] = []
        self.links: set[str] = set()
        self.text: list[str] = []

    def fail(self, message: str) -> None:
        raise ValidationError(f"{self.where}: {message}")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in TAGS:
            self.fail(f"HTML tag <{tag}> is not allowed")
        clean: list[tuple[str, str]] = []
        seen: set[str] = set()
        href = None
        for key, value in attrs:
            if key in seen:
                self.fail(f"duplicate {key!r} attribute on <{tag}>")
            seen.add(key)
            if value is None:
                self.fail(f"attribute {key!r} requires a value")
            if key == "class":
                if not set(value.split()) <= CLASSES:
                    self.fail(f"class must be one of {', '.join(sorted(CLASSES))}")
            elif key == "title":
                pass
            elif tag == "a" and key == "href":
                href = value
                if not value.startswith("#node=") or value[6:] not in self.known_ids:
                    self.fail(f"link {value!r} must reference an existing #node=<id>; put external URLs in sources")
                self.links.add(value[6:])
            elif tag == "img" and key == "src":
                local_image_path(value, self.where)
                if self.image_resolver is not None:
                    value = self.image_resolver(value)
            elif tag == "img" and key == "alt":
                if not value.strip():
                    self.fail("every <img> needs a nonempty, descriptive alt attribute")
                self.text.append(value)
            elif tag == "img" and key in {"width", "height"}:
                if not re.fullmatch(r"[0-9]+", value) or not value.strip("0"):
                    self.fail(f"image {key} must be a positive integer in pixels")
            elif tag in {"th", "td"} and key in {"colspan", "rowspan"}:
                if not value.isdigit() or not 1 <= int(value) <= 100:
                    self.fail(f"{key} must be an integer from 1 to 100")
            elif tag == "th" and key == "scope":
                if value not in {"row", "col", "rowgroup", "colgroup"}:
                    self.fail("invalid table header scope")
            elif tag == "ol" and key == "start":
                if not re.fullmatch(r"-?\d{1,6}", value):
                    self.fail("ordered list start must be a small integer")
            else:
                self.fail(f"attribute {key!r} on <{tag}> is not allowed")
            clean.append((key, value))
        if tag == "a" and href is None:
            self.fail("every <a> needs an internal href")
        if tag == "a" and "a" in self.stack:
            self.fail("nested links are not allowed")
        if tag == "img" and not {"src", "alt"} <= seen:
            self.fail("every <img> needs a local src and a nonempty, descriptive alt attribute")
        rendered = "".join(f' {key}="{html.escape(value, quote=True)}"' for key, value in clean)
        self.parts.append(f"<{tag}{rendered}>")
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_TAGS:
            self.fail(f"void tag <{tag}> must not have an end tag")
        if not self.stack or self.stack[-1] != tag:
            self.fail(f"unbalanced HTML at </{tag}>")
        self.stack.pop()
        self.parts.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        self.parts.append(html.escape(data, quote=False))
        self.text.append(data)

    def handle_comment(self, data: str) -> None:
        pass  # Comments carry no reader content.

    def handle_decl(self, decl: str) -> None:
        self.fail("HTML declarations are not allowed in content")

    def handle_pi(self, data: str) -> None:
        self.fail("processing instructions are not allowed")

    def unknown_decl(self, data: str) -> None:
        self.fail("HTML declarations are not allowed")

    def finish(self, fragment: str) -> str:
        self.feed(fragment)
        self.close()
        if self.stack:
            self.fail(f"unclosed <{self.stack[-1]}> tag")
        if not "".join(self.text).strip():
            self.fail("must contain readable text")
        return "".join(self.parts)


def validate_logic(node: dict, children: list[str], where: str) -> list[dict]:
    """Validate authored prerequisite relations among one branch's children."""
    require(not children or "logic" in node,
            f"{where}.logic: branches must explicitly list prerequisite relations; use [] for parallel parts")
    rules = node.get("logic", [])
    require(isinstance(rules, list), f"{where}.logic: expected a list")
    require(bool(children) or not rules, f"{where}.logic: leaves cannot have prerequisite relations")
    child_ids = set(children)
    pairs: set[tuple[str, str]] = set()
    outgoing: dict[str, list[str]] = {child: [] for child in children}
    indegree = {child: 0 for child in children}
    cleaned = []
    for index, rule in enumerate(rules):
        rule_where = f"{where}.logic[{index}]"
        require(isinstance(rule, dict), f"{rule_where}: expected an object")
        inputs = rule.get("from")
        require(isinstance(inputs, list) and bool(inputs),
                f"{rule_where}.from: expected a nonempty list of direct-child ids")
        require(all(isinstance(value, str) for value in inputs),
                f"{rule_where}.from: expected direct-child ids")
        require(len(inputs) == len(set(inputs)), f"{rule_where}.from: repeated child id")
        output = nonempty(rule.get("to"), f"{rule_where}.to")
        for child in [*inputs, output]:
            require(child in child_ids, f"{rule_where}: {child!r} is not a direct child")
        require(output not in inputs, f"{rule_where}: a step cannot require itself")
        label = nonempty(rule.get("label"), f"{rule_where}.label")
        require(len(label) <= 120, f"{rule_where}.label: keep the label to at most 120 characters")
        for source in inputs:
            pair = (source, output)
            require(pair not in pairs,
                    f"{rule_where}: repeated prerequisite pair {source!r} -> {output!r}")
            pairs.add(pair)
            outgoing[source].append(output)
            indegree[output] += 1
        cleaned.append({"from": list(inputs), "to": output, "label": label})

    # Each input of a joint requirement precedes its conclusion. Verify that
    # these authored relations admit an order; never derive edges from order.
    ready = [child for child in children if indegree[child] == 0]
    reached = 0
    while ready:
        child = ready.pop()
        reached += 1
        for output in outgoing[child]:
            indegree[output] -= 1
            if indegree[output] == 0:
                ready.append(output)
    require(reached == len(children), f"{where}.logic: prerequisite relations contain a cycle")
    return cleaned


def validate(raw: object) -> dict:
    require(isinstance(raw, dict), "document: expected a JSON object")
    title = nonempty(raw.get("title"), "title")
    audience = nonempty(raw.get("audience"), "audience")
    root_id = nonempty(raw.get("root_id"), "root_id")
    nodes = raw.get("nodes")
    require(isinstance(nodes, list) and bool(nodes), "nodes: expected a nonempty list")
    by_id: dict[str, dict] = {}
    for index, node in enumerate(nodes):
        where = f"nodes[{index}]"
        require(isinstance(node, dict), f"{where}: expected an object")
        node_id = nonempty(node.get("id"), f"{where}.id")
        require(bool(ID.fullmatch(node_id)), f"{where}.id: use letters, digits, hyphens, and underscores; start with a letter or digit")
        require(node_id not in by_id, f"duplicate node id: {node_id!r}")
        by_id[node_id] = node
    require(root_id in by_id, f"root_id {root_id!r} does not identify a node")
    known_ids = set(by_id)
    parents: dict[str, str] = {}
    cleaned = []
    for node_id, node in by_id.items():
        where = f"node {node_id!r}"
        title_ = nonempty(node.get("title"), f"{where}.title")
        children = node.get("children")
        dependencies = node.get("dependencies", [])
        for field, values in (("children", children), ("dependencies", dependencies)):
            require(isinstance(values, list), f"{where}.{field}: expected a list")
            require(all(isinstance(value, str) for value in values), f"{where}.{field}: expected node ids")
            require(len(values) == len(set(values)), f"{where}.{field}: repeated node id")
            for other in values:
                require(other in known_ids, f"{where}.{field}: unknown node {other!r}")
                require(other != node_id, f"{where}.{field}: self reference is not allowed")
        for child in children:
            require(child != root_id, f"{where}: root node cannot be a child (cycle)")
            require(child not in parents, f"node {child!r} has more than one parent; use a cross-link for reuse")
            parents[child] = node_id
        logic = validate_logic(node, children, where)
        field = "summary_html" if children else "content_html"
        opposite = "content_html" if children else "summary_html"
        require(not node.get(opposite), f"{where}: {'branch' if children else 'leaf'} nodes use {field}, not {opposite}")
        parser = SafeFragment(f"{where}.{field}", known_ids)
        fragment = parser.finish(nonempty(node.get(field), f"{where}.{field}"))
        missing = set(children) - parser.links
        require(not missing, f"{where}.{field}: link every child in the prose; missing {', '.join(sorted(missing))}")
        sources = node.get("sources")
        require(isinstance(sources, list) and bool(sources), f"{where}.sources: expected at least one precise source citation")
        clean_sources = []
        for index, source in enumerate(sources):
            source_where = f"{where}.sources[{index}]"
            require(isinstance(source, dict), f"{source_where}: expected an object")
            citation = {"label": nonempty(source.get("label"), f"{source_where}.label")}
            if "url" in source:
                url = nonempty(source["url"], f"{source_where}.url")
                require(url_is_safe(url), f"{source_where}.url: expected an http(s) URL or relative source path; credentials, backslashes, controls, and protocol-relative URLs are not allowed")
                citation["url"] = url
            if "category" in source:
                category = source["category"]
                require(isinstance(category, str) and category in SOURCE_CATEGORIES,
                        f"{source_where}.category: expected primary, supporting, or background")
                citation["category"] = category
            if "description" in source:
                description = nonempty(source["description"], f"{source_where}.description")
                require(not any(ord(char) < 32 or ord(char) == 127 for char in description),
                        f"{source_where}.description: use plain text without control characters")
                citation["description"] = description
            clean_sources.append(citation)
        require(any(source.get("category") != "supporting" for source in clean_sources),
                f"{where}.sources: include at least one non-supporting scientific source citation")
        cleaned.append({"id": node_id, "title": title_, "children": children,
                        field: fragment, "sources": clean_sources, "dependencies": dependencies,
                        "logic": logic})

    # Iterative traversal supports deep hierarchies without a Python recursion limit.
    reached: set[str] = set()
    pending = [root_id]
    while pending:
        node_id = pending.pop()
        require(node_id not in reached, f"hierarchy cycle at {node_id!r}")
        reached.add(node_id)
        pending.extend(by_id[node_id]["children"])
    unreachable = known_ids - reached
    require(not unreachable, "nodes unreachable from root (or in a disconnected cycle): " + ", ".join(sorted(unreachable)))
    data = {"title": title, "audience": audience, "root_id": root_id, "nodes": cleaned}
    # Existing work JSON remains valid; new authoring runs supply this field.
    if "site_footer" in raw:
        data["site_footer"] = validate_site_footer(raw["site_footer"])
    return data


def load_figure_asset(src: str, input_path: Path, where: str = "figure") -> tuple[bytes, str]:
    """Read a checked local raster beside the input JSON and return bytes, MIME."""
    directory = input_path.resolve().parent
    relative = local_image_path(src, where)
    path = directory.joinpath(*relative.parts).resolve()
    require(path.is_relative_to(directory),
            f"{where}: image {src!r} resolves outside the input JSON directory")
    require(path.is_file(), f"{where}: image file is missing or not a regular file: {src!r}")
    content = path.read_bytes()
    mime = IMAGE_TYPES[relative.suffix.lower()]
    require(raster_image_type(content) == mime,
            f"{where}: image {src!r} has an invalid, incomplete, or mismatched {mime} file signature")
    return content, mime


def prepare_figure_assets(data: dict, input_path: Path, *, embed: bool = True) -> dict:
    """Check a validated document's local images, optionally embedding a copy.

    Asset paths resolve beside the input JSON, never beside the HTML output.
    Keeping this file-aware pass separate leaves validate() and review-packet
    callers usable with in-memory documents. Neither input object is modified.
    """
    known_ids = {node["id"] for node in data["nodes"]}
    cache: dict[str, str] = {}
    nodes = []
    for node in data["nodes"]:
        field = "summary_html" if node["children"] else "content_html"
        where = f"node {node['id']!r}.{field}"

        def resolve_image(src: str) -> str:
            if src in cache:
                return cache[src]
            content, mime = load_figure_asset(src, input_path, where)
            cache[src] = f"data:{mime};base64,{base64.b64encode(content).decode('ascii')}" if embed else src
            return cache[src]

        fragment = SafeFragment(where, known_ids, image_resolver=resolve_image).finish(node[field])
        nodes.append({**node, field: fragment})
    return {**data, "nodes": nodes}


def embedded_katex(directory: Path | None) -> str:
    if directory is None:
        return ""
    directory = directory.resolve()
    css_path = directory / "katex.min.css"
    css = css_path.read_text(encoding="utf-8")

    def inline_font(match: re.Match) -> str:
        relative = match.group(1).strip("\"' ")
        font = (directory / relative).resolve()
        require(font.is_relative_to(directory), f"KaTeX font leaves distribution directory: {relative}")
        require(font.suffix.lower() in {".woff", ".woff2", ".ttf"}, f"unexpected KaTeX font URL: {relative}")
        mime = mimetypes.guess_type(font.name)[0] or "application/octet-stream"
        encoded = base64.b64encode(font.read_bytes()).decode("ascii")
        return f"url(data:{mime};base64,{encoded})"

    css = re.sub(r"url\(([^)]+)\)", inline_font, css)
    require("@import" not in css.lower(), "KaTeX CSS must not import external stylesheets")
    require("</style" not in css.lower(), "unexpected closing style tag in KaTeX CSS")
    scripts = []
    for relative in ("katex.min.js", "contrib/auto-render.min.js"):
        javascript = (directory / relative).read_text(encoding="utf-8")
        javascript = re.sub(r"</script", r"<\\/script", javascript, flags=re.I)
        scripts.append(f"<script>{javascript}</script>")
    return "<style>" + css + "</style>\n" + "\n".join(scripts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Structured explanation JSON")
    parser.add_argument("output", type=Path, nargs="?", help="Destination HTML (required unless --check)")
    parser.add_argument("--output", dest="named_output", type=Path, help="Destination HTML; alternative to the positional output")
    parser.add_argument("--check", action="store_true", help="Validate only; write no files")
    parser.add_argument("--katex-dir", type=Path, help="Optional local KaTeX dist directory; embeds JS, CSS, and fonts for offline math")
    parser.add_argument("--allow-raw-tex", action="store_true", help="Draft only: permit unrendered TeX when --katex-dir is absent")
    args = parser.parse_args(argv)
    if args.output is not None and args.named_output is not None:
        parser.error("choose either positional output or --output, not both")
    args.output = args.named_output or args.output
    if not args.check and args.output is None:
        parser.error("output is required unless --check is used")
    if not args.check and args.input.resolve() == args.output.resolve():
        parser.error("input and output paths must differ")
    try:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        data = prepare_figure_assets(validate(raw), args.input, embed=not args.check)
        if args.check:
            print(f"Valid: {len(data['nodes'])} nodes, root {data['root_id']!r}.")
            return 0
        has_math = any(re.search(r"\$\$|\\\(|\\\[|(?<!\\)\$[^$\n]+(?<!\\)\$",
                                 node.get("summary_html", node.get("content_html", "")))
                       for node in data["nodes"])
        require(not has_math or args.katex_dir is not None or args.allow_raw_tex,
                "TeX math found: supply --katex-dir for rendered offline equations; use --allow-raw-tex only for a draft")
        template_path = Path(__file__).resolve().parent.parent / "assets" / "reader.html"
        template = template_path.read_text(encoding="utf-8")
        # Ship a real first view: the diagram and overview survive script errors
        # and remain visible before the interactive reader starts.
        initial_graph = render_initial_graph(data)
        payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        # Protect the script raw-text context, including user-authored source labels.
        payload = payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
        payload = payload.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        replacements = {"<!--MATH_ASSETS-->": embedded_katex(args.katex_dir),
                        "<!--INITIAL_ARTICLE-->": render_initial_article(data),
                        "<!--SITE_FOOTER-->": render_site_footer(data),
                        "__TITLE__": html.escape(data["title"]), "__READER_DATA__": payload}
        # Replace slots in one pass so slot-like text inside authored material
        # is never interpreted as another template substitution.
        output = re.sub(r"<!--INITIAL_GRAPH_START-->.*?<!--INITIAL_GRAPH_END-->|<!--INITIAL_ARTICLE-->|<!--MATH_ASSETS-->|<!--SITE_FOOTER-->|__TITLE__|__READER_DATA__",
                        lambda match: initial_graph if match.group(0).startswith("<!--INITIAL_GRAPH_START-->")
                        else replacements[match.group(0)], template, flags=re.S)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
        leaves = sum(not node["children"] for node in data["nodes"])
        math = "embedded KaTeX" if args.katex_dir else "raw TeX draft" if has_math else "no TeX math"
        print(f"Built {args.output}: {len(data['nodes'])} nodes, {leaves} leaves; {math}.")
        return 0
    except (OSError, ValueError, AssertionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
