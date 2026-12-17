"""Build the reader's first view without requiring JavaScript to draw it.

Input is the validated, sanitized data returned by build_reader.py. The browser
enhances this initial view with navigation and disclosure controls after load.
Keep these dimensions in sync with the reader's dynamic flowchart renderer.
"""

from __future__ import annotations

from html import escape


BOX_WIDTH = 260
PADDING = 24
TITLE_WIDTH = 29


def _title_lines(title: str) -> list[str]:
    lines, current = [], ''
    for word in title.split():
        if current and len(current) + 1 + len(word) > TITLE_WIDTH:
            lines.append(current)
            current = ''
        while len(word) > TITLE_WIDTH:
            lines.append(word[:TITLE_WIDTH])
            word = word[TITLE_WIDTH:]
        current = f'{current} {word}' if current else word
    if current:
        lines.append(current)
    return lines or ['']


def render_initial_graph(data: dict) -> str:
    """Render the collapsed root before the interactive logic graph starts."""
    node = next(node for node in data["nodes"] if node["id"] == data["root_id"])
    lines = _title_lines(node["title"])
    # Link: 13px padding on both sides of 20px title lines, then 9px
    # margin and a 16px meta line. Toggle: 18px + 14px padding + border.
    card_height = len(lines) * 20 + 51 + (33 if node["children"] else 0) + 4
    width, height = BOX_WIDTH + PADDING * 2, card_height + PADDING * 2
    escaped_id = escape(node["id"], quote=True)
    title = escape(node["title"], quote=True)
    expanded = ' aria-expanded="false"' if node["children"] else ''
    parts = [
        f'<div class="graph-stage" id="graph-stage" style="width:{width}px;height:{height}px">',
        f'<svg class="graph-edges" id="graph-edges" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"></svg>',
        '<div id="graph-nodes">',
        f'<div class="flow-node on-path selected" data-node-id="{escaped_id}" '
        f'style="left:{PADDING}px;top:{PADDING}px;width:{BOX_WIDTH}px;height:{card_height}px">',
        f'<a class="flow-node-link" href="#node={escaped_id}" aria-current="page"{expanded} '
        f'title="{title}" aria-label="{title}" style="padding:13px">',
        '<span class="flow-label" style="line-height:20px">'
        + ''.join(f'<span class="flow-title-line">{escape(line)}</span>' for line in lines)
        + '</span>',
        '<span class="flow-meta" style="line-height:16px;margin-top:9px">Main result</span></a>',
    ]
    if node["children"]:
        parts.append(
            f'<button class="flow-toggle" type="button" data-toggle="{escaped_id}" '
            f'aria-expanded="false" aria-label="Expand: {title}" '
            'style="line-height:18px">+ Expand steps</button>'
        )
    parts.append('</div></div></div>')
    return '\n'.join(parts)


def render_source_sections(sources: list[dict]) -> str:
    """Keep scientific citations and optional supporting materials separate."""
    def citations(entries: list[dict]) -> str:
        parts = ['<ol>']
        for source in entries:
            label = escape(source['label'])
            if source.get('url'):
                url = escape(source['url'], quote=True)
                label = f'<a href="{url}" target="_blank" rel="noopener noreferrer">{label}</a>'
            description = (f'<p class="source-description">{escape(source["description"])}</p>'
                           if 'description' in source else '')
            parts.append(f'<li>{label}{description}</li>')
        parts.append('</ol>')
        return '\n'.join(parts)

    primary = [source for source in sources if source.get('category', 'primary') == 'primary']
    background = [source for source in sources if source.get('category') == 'background']
    supporting = [source for source in sources if source.get('category') == 'supporting']
    parts = ['<section class="sources"><h2 class="section-label">Source references</h2>']
    if background:
        for title, entries in [('Paper and primary sources', primary), ('Background literature', background)]:
            if entries:
                parts.append(f'<h3 class="source-group-title">{title}</h3>{citations(entries)}')
    else:
        # Preserve the legacy flat list when no background group is needed.
        parts[-1] += citations(primary)
    parts.append('</section>')
    if supporting:
        parts.append('<section class="supporting-materials"><h2 class="section-label">Supporting Materials</h2>')
        parts.append(citations(supporting))
        parts.append('</section>')
    return '\n'.join(parts)


def render_initial_article(data: dict) -> str:
    """Render the root article; authored prose was sanitized by the builder."""
    nodes = {node["id"]: node for node in data["nodes"]}
    node = nodes[data["root_id"]]
    children = node["children"]

    def link(node_id: str) -> str:
        return f'<a href="#node={escape(node_id, quote=True)}">{escape(nodes[node_id]["title"])}</a>'

    meta = 'Main explanation' + (f' · {len(children)} parts to explore' if children else '')
    parts = [
        f'<h1>{escape(node["title"])}</h1>',
        f'<p class="node-meta">{meta}</p>',
        '<div class="prose">' + node['summary_html' if children else 'content_html'] + '</div>',
    ]
    if children:
        parts.append('<nav class="next" aria-label="Explore this step"><h2 class="section-label">Explore the parts</h2><ul>')
        parts.extend(f'<li>{link(child)}</li>' for child in children)
        parts.append('</ul></nav>')
    if node.get('dependencies'):
        parts.append('<section class="dependencies"><h2 class="section-label">Context and related results</h2><p>')
        parts.append(' · '.join(link(other) for other in node['dependencies']))
        parts.append('</p></section>')
    parts.append(render_source_sections(node['sources']))
    return '\n'.join(parts)


def render_site_footer(data: dict) -> str:
    """Render public credit and rights as static text, outside the article."""
    footer = data.get("site_footer")
    if footer is None:
        return ""
    credit = escape(footer["credit"])
    rights = escape(footer["rights"])
    if footer.get("rights_url"):
        url = escape(footer["rights_url"], quote=True)
        rights = f'<a href="{url}">{rights}</a>'
    return '\n'.join([
        '<footer class="site-footer" id="site-footer" aria-label="Creation credit and copyright information">',
        f'<p class="site-credit">{credit}</p>',
        f'<p class="site-rights">{rights}</p>',
        '</footer>',
    ])
