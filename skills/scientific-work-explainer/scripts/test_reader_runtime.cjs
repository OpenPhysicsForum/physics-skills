#!/usr/bin/env node
'use strict';

// Pure DOM regression checks: no browser, network, CSS layout, or visual claims.
// Usage: node test_reader_runtime.cjs <generated-reader.html> [--sources-only]
// Full navigation checks use fixtures/runtime-demo.json, built by test_reader_runtime.py.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {extractLayout, segments, verifyLayout, runSyntheticCases} = require('./test_horizontal_layout.cjs');

const arguments_ = process.argv.slice(2);
const inputs = arguments_.filter(argument => argument !== '--sources-only');
if (inputs.length !== 1 || inputs[0].startsWith('--')) {
  console.error('Usage: node test_reader_runtime.cjs <generated-reader.html> [--sources-only]');
  process.exit(2);
}
const input = path.resolve(inputs[0]);
const html = fs.readFileSync(input, 'utf8');
const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
const dataScript = scripts.find(match => /id="reader-data"/.test(match[1]));
assert.ok(dataScript, 'reader contains embedded data');
const data = JSON.parse(dataScript[2]);
const byId = new Map(data.nodes.map(node => [node.id, node]));
const decode = text => text.replace(/&(?:amp|lt|gt|quot|#39|#x27);/g,
  entity => ({'&amp;':'&', '&lt;':'<', '&gt;':'>', '&quot;':'"', '&#39;':"'", '&#x27;':"'"})[entity]);
const log = {focus: [], scroll: [], replacements: []};
let document;

class Element {
  constructor(tag) {
    this.tagName = tag.toUpperCase();
    this.children = []; this.parentElement = null; this.attributes = {};
    this.style = {}; this.dataset = {}; this.events = {}; this._text = '';
    this.clientWidth = 900; this.clientHeight = 600;
    this.scrollLeft = 0; this.scrollTop = 0;
  }
  get id() { return this.attributes.id; }
  set id(value) { this.setAttribute('id', value); }
  get className() { return this.attributes.class || ''; }
  set className(value) { this.setAttribute('class', value); }
  get href() { return this.attributes.href; }
  set href(value) { this.setAttribute('href', value); }
  get target() { return this.attributes.target; }
  set target(value) { this.setAttribute('target', value); }
  get rel() { return this.attributes.rel; }
  set rel(value) { this.setAttribute('rel', value); }
  get classList() { return {contains: token => this.className.split(/\s+/).includes(token)}; }
  setAttribute(key, value) {
    this.attributes[key] = String(value);
    if (key.startsWith('data-')) {
      this.dataset[key.slice(5).replace(/-([a-z])/g, (_, letter) => letter.toUpperCase())] = String(value);
    }
    if (key === 'style') for (const declaration of String(value).split(';')) {
      const [name, val] = declaration.split(':');
      if (name && val) this.style[name.trim()] = val.trim();
    }
  }
  getAttribute(key) { return this.attributes[key] ?? null; }
  removeAttribute(key) { delete this.attributes[key]; }
  append(...values) {
    for (let child of values) {
      if (typeof child === 'string') { const text = new Element('#text'); text._text = child; child = text; }
      if (child.parentElement) child.parentElement.children.splice(child.parentElement.children.indexOf(child), 1);
      this.children.push(child); child.parentElement = this;
    }
  }
  replaceChildren(...children) {
    for (const child of this.children) child.parentElement = null;
    this.children = []; this._text = ''; this.append(...children);
  }
  replaceWith(replacement) {
    const parent = this.parentElement;
    assert.ok(parent, 'replacement target must be in a tree');
    if (this.id === 'graph-stage') {
      assert.equal(replacement.querySelector('#graph-nodes').children.length, 1,
        'interactive replacement already contains its single root frame');
      assert.ok(replacement.querySelector('.flow-node'),
        'interactive replacement already contains its cards');
      assert.ok(Number.parseFloat(replacement.style.width) > 0 && Number.parseFloat(replacement.style.height) > 0,
        'interactive replacement already has nonzero dimensions');
      log.replacements.push(replacement);
    }
    parent.children[parent.children.indexOf(this)] = replacement;
    this.parentElement = null; replacement.parentElement = parent;
  }
  get textContent() { return this._text + this.children.map(child => child.textContent).join(''); }
  set textContent(value) { this.replaceChildren(); this._text = String(value); }
  set innerHTML(value) { this.replaceChildren(); parseFragment(value, this); }
  matches(selector) {
    if (selector === 'a[href^="#node="]') return this.tagName === 'A' && this.href?.startsWith('#node=');
    if (selector.startsWith('.')) return this.classList.contains(selector.slice(1));
    if (selector.startsWith('#')) return this.id === selector.slice(1);
    return this.tagName === selector.toUpperCase();
  }
  closest(selector) {
    return this.matches(selector) ? this : this.parentElement?.closest(selector) || null;
  }
  querySelectorAll(selector) {
    return this.children.flatMap(child => [
      ...(child.matches(selector) ? [child] : []), ...child.querySelectorAll(selector)
    ]);
  }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  addEventListener(type, listener) { (this.events[type] ||= []).push(listener); }
  focus() { document.activeElement = this; log.focus.push(this); }
  scrollIntoView() { log.scroll.push(this); }
  getBoundingClientRect() {
    // Only declared geometry is modeled. This is not CSS layout evaluation.
    let left = 0, top = 0;
    for (let element = this; element; element = element.parentElement) {
      left += Number.parseFloat(element.style.left) || 0;
      top += Number.parseFloat(element.style.top) || 0;
    }
    const linkCard = this.classList.contains('flow-node-link') ? this.parentElement : null;
    const width = Number.parseFloat(this.style.width || linkCard?.style.width) || this.clientWidth;
    const height = Number.parseFloat(this.style.height) || (linkCard ? 120 : this.clientHeight);
    return {left, top, width, height, right: left + width, bottom: top + height};
  }
}

function parseFragment(source, target) {
  const stack = [target], voidTags = new Set(['br', 'hr', 'meta', 'link', 'input', 'img']);
  for (const [token] of source.matchAll(/<!--[\s\S]*?-->|<![^>]*>|<\/?[^>]+>|[^<]+/g)) {
    if (token.startsWith('<!')) continue;
    if (token.startsWith('</')) { stack.pop(); continue; }
    if (!token.startsWith('<')) { stack.at(-1).append(decode(token)); continue; }
    const match = token.match(/^<([\w-]+)([\s\S]*?)\/?\s*>$/);
    assert.ok(match, `unrecognized test HTML token: ${token.slice(0, 50)}`);
    const [, tag, attributes] = match;
    const element = new Element(tag);
    for (const [, name, quoted, single, bare] of attributes.matchAll(
      /([\w:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g)) {
      element.setAttribute(name, decode(quoted ?? single ?? bare ?? ''));
    }
    stack.at(-1).append(element);
    if (!voidTags.has(tag.toLowerCase()) && !token.endsWith('/>')) stack.push(element);
  }
}

const $ = id => document.getElementById(id);
let window, location;
function mount(initialHash = '') {
  document = new Element('#document');
  document.getElementById = id => document.querySelector('#' + id);
  document.createElement = tag => new Element(tag);
  document.createElementNS = (_, tag) => new Element(tag);
  document.activeElement = null;
  // Raw script/style text is not HTML. Parse elements without their contents.
  parseFragment(html.replace(/<(script|style)\b([^>]*)>[\s\S]*?<\/\1>/gi,
    (_, tag, attrs) => `<${tag}${attrs}></${tag}>`), document);
  $('reader-data').textContent = dataScript[2];
  window = new Element('#window');
  location = {hash: initialHash};
}
const start = () => vm.runInNewContext(scripts.at(-1)[2], {document, window, location}, {filename: input});
const cards = () => $('graph-nodes').querySelectorAll('.flow-node');
const scope = id => $('graph-stage').querySelectorAll('svg').find(svg => svg.dataset.scope === id);
const elementsOf = (selector, scopeId) => (scopeId ? scope(scopeId) : $('graph-stage'))?.querySelectorAll(selector) || [];
const edges = scopeId => elementsOf('.logic-edge', scopeId);
const outputs = scopeId => elementsOf('.logic-output', scopeId);
const joins = scopeId => elementsOf('.logic-join', scopeId);
const card = id => cards().find(element => element.dataset.nodeId === id);
const resetLog = () => { log.focus.length = 0; log.scroll.length = 0; };

function click(target, modifiers = {}) {
  assert.ok(target, 'click target exists');
  const event = {target, defaultPrevented: false,
    preventDefault() { this.defaultPrevented = true; }, ...modifiers};
  // Capture bubbling path before listeners replace a clicked graph element.
  const ancestors = []; for (let node = target; node; node = node.parentElement) ancestors.push(node);
  for (const node of ancestors) for (const listener of node.events.click || []) listener(event);
  const link = target.closest('a[href^="#node="]');
  if (link && !event.defaultPrevented && !Object.values(modifiers).some(Boolean) && location.hash !== link.href) {
    location.hash = link.href;
    for (const listener of window.events.hashchange || []) listener({});
  }
}

function verifyGraph(expectedCount, label, expectedInputCount = 0, expectedJoinCount = 0) {
  assert.equal(cards().length, expectedCount, `${label}: cards`);
  assert.equal(edges().length, expectedInputCount, `${label}: authored prerequisite paths`);
  assert.equal(outputs().length, expectedJoinCount, `${label}: conclusion arrows`);
  assert.equal(joins().length, expectedJoinCount, `${label}: labeled relations`);
  const visibleIds = new Set(cards().map(element => element.dataset.nodeId));
  for (const edge of edges()) {
    assert.ok(visibleIds.has(edge.dataset.from) && visibleIds.has(edge.dataset.to), `${label}: edge endpoints exist`);
    const owner = byId.get(edge.closest('svg').dataset.scope);
    assert.ok(owner.children.includes(edge.dataset.from) && owner.children.includes(edge.dataset.to),
      `${label}: prerequisite paths connect children in the same scope`);
    assert.ok(owner.logic.some(rule => rule.to === edge.dataset.to && rule.from.includes(edge.dataset.from)),
      `${label}: each prerequisite path has an authored justification`);
    const sourceBox = card(edge.dataset.from).getBoundingClientRect();
    const targetBox = card(edge.dataset.to).getBoundingClientRect();
    assert.ok(sourceBox.right < targetBox.left, `${label}: rendered prerequisites precede their conclusions horizontally`);
    const [first, next] = segments(edge.getAttribute('d'))[0];
    assert.ok(first[1] === next[1] && first[0] < next[0], `${label}: rendered prerequisite paths exit to the right`);
  }
  for (const join of joins()) {
    const owner = byId.get(join.closest('svg').dataset.scope);
    const expectedInputs = owner.logic.filter(rule => rule.to === join.dataset.to).flatMap(rule => rule.from).sort();
    assert.deepEqual(join.dataset.inputs.split(' ').sort(), expectedInputs, `${label}: relation preserves all required inputs`);
  }
  for (const output of outputs()) {
    const [before, last] = segments(output.getAttribute('d')).at(-1);
    assert.ok(before[1] === last[1] && before[0] < last[0], `${label}: rendered conclusion arrows enter from the left`);
  }
  const stageWidth = Number.parseFloat($('graph-stage').style.width);
  const stageHeight = Number.parseFloat($('graph-stage').style.height);
  for (const element of cards()) {
    const box = element.getBoundingClientRect();
    assert.ok(box.left >= 0 && box.top >= 0 && box.right <= stageWidth && box.bottom <= stageHeight,
      `${label}: ${element.dataset.nodeId} fits inside the chart stage`);
    const parentCard = element.parentElement.closest('.flow-node');
    if (element.dataset.nodeId === data.root_id) assert.equal(parentCard, null, `${label}: root has no enclosing card`);
    else {
      assert.ok(parentCard && byId.get(parentCard.dataset.nodeId).children.includes(element.dataset.nodeId),
        `${label}: children are nested in their actual parent frame`);
      const parentBox = parentCard.getBoundingClientRect();
      assert.ok(box.left > parentBox.left && box.top > parentBox.top && box.right < parentBox.right && box.bottom < parentBox.bottom,
        `${label}: child geometry stays within its parent frame`);
    }
    const siblings = element.parentElement.children.filter(child => child.classList.contains('flow-node'));
    for (const sibling of siblings) if (sibling !== element) {
      const other = sibling.getBoundingClientRect();
      assert.ok(box.right <= other.left || other.right <= box.left || box.bottom <= other.top || other.bottom <= box.top,
        `${label}: siblings ${element.dataset.nodeId} and ${sibling.dataset.nodeId} must not overlap`);
    }
  }
  assert.ok(stageWidth > 0, `${label}: nonzero stage width`);
  assert.ok(stageHeight > 0, `${label}: nonzero stage height`);
}

function sourceSnapshot() {
  return $('article').children.filter(section =>
    section.classList.contains('sources') || section.classList.contains('supporting-materials')
  ).map(section => ({
    className: section.className,
    contents: section.children.filter(child => child.tagName !== '#TEXT').map(child => {
      assert.ok(['H2', 'H3', 'OL'].includes(child.tagName), 'source sections use semantic headings and lists');
      if (child.tagName !== 'OL') return {tag: child.tagName, text: child.textContent};
      return {tag: 'OL', items: child.children.filter(item => item.tagName !== '#TEXT').map(item => {
        assert.equal(item.tagName, 'LI');
        assert.ok(item.children.every(part => ['#TEXT', 'A', 'P'].includes(part.tagName)),
          'citation text cannot introduce active markup');
        const link = item.querySelector('a'), description = item.querySelector('.source-description');
        if (description) assert.ok(description.children.every(part => part.tagName === '#TEXT'),
          'descriptions are plain text');
        return {
          label: link ? link.textContent : item._text + item.children.filter(part => part.tagName === '#TEXT').map(part => part.textContent).join(''),
          url: link?.href ?? null, target: link?.target ?? null, rel: link?.rel ?? null,
          description: description?.textContent ?? null
        };
      })};
    })
  }));
}

function expectedSources(node) {
  const list = entries => ({tag: 'OL', items: entries.map(source => ({
    label: source.label, url: source.url ?? null, target: source.url ? '_blank' : null,
    rel: source.url ? 'noopener noreferrer' : null, description: source.description ?? null
  }))});
  const main = node.sources.filter(source => !source.category || source.category === 'primary');
  const background = node.sources.filter(source => source.category === 'background');
  const supporting = node.sources.filter(source => source.category === 'supporting');
  const referenceContents = [{tag: 'H2', text: 'Source references'}];
  if (background.length) {
    if (main.length) referenceContents.push({tag: 'H3', text: 'Paper and primary sources'}, list(main));
    referenceContents.push({tag: 'H3', text: 'Background literature'}, list(background));
  } else referenceContents.push(list(main));
  const sections = [{className: 'sources', contents: referenceContents}];
  if (supporting.length) sections.push({className: 'supporting-materials', contents: [
    {tag: 'H2', text: 'Supporting Materials'}, list(supporting)
  ]});
  return sections;
}

if (arguments_.includes('--sources-only')) {
  mount();
  const staticSources = sourceSnapshot();
  assert.deepEqual(staticSources, expectedSources(byId.get(data.root_id)), 'initial source sections match authored data');
  start();
  assert.deepEqual(sourceSnapshot(), staticSources, 'startup preserves the static source sections');
  for (const node of data.nodes) {
    location.hash = '#node=' + node.id;
    for (const listener of window.events.hashchange || []) listener({});
    assert.deepEqual(sourceSnapshot(), expectedSources(node), `source sections after navigation to ${node.id}`);
    const external = $('article').querySelectorAll('a').find(link => link.target === '_blank');
    if (external) {
      const selectedHash = location.hash;
      click(external);
      assert.equal(location.hash, selectedHash, 'resource links do not select a scientific node');
    }
  }
  console.log('PASS: source sections, plain-text descriptions, static/runtime parity, and node navigation.');
  process.exit(0);
}

assert.equal(data.nodes.length, 6, 'the synthetic regression fixture contains six nodes');
assert.equal(data.root_id, 'overview', 'full navigation checks use the bundled synthetic fixture');
mount();
const staticFooter = $('site-footer');
const footerText = staticFooter?.textContent;
function verifyFooter() {
  if (!data.site_footer) {
    assert.equal($('site-footer'), null, 'legacy data needs no footer');
    return;
  }
  assert.equal($('site-footer'), staticFooter, 'navigation retains the same static footer');
  assert.equal(staticFooter.closest('main'), null, 'footer is outside the replaceable reading area');
  assert.equal(staticFooter.textContent, footerText, 'navigation preserves complete footer text');
  assert.equal(staticFooter.querySelector('.site-credit').textContent, data.site_footer.credit);
  assert.equal(staticFooter.querySelector('.site-rights').textContent, data.site_footer.rights);
  assert.equal(staticFooter.querySelector('a')?.href, data.site_footer.rights_url);
}
verifyFooter();
verifyGraph(1, 'static HTML before JavaScript');
assert.ok($('article').textContent.includes(byId.get(data.root_id).title), 'static overview is readable before JavaScript');
assert.equal(card(data.root_id).querySelector('.flow-node-link').getAttribute('aria-expanded'), 'false');
start();
verifyFooter();
verifyGraph(1, 'startup');
assert.ok(log.replacements.length, 'startup progressively enhances the prebuilt diagram');

resetLog();
click(card(data.root_id).querySelector('.flow-node-link'));
verifyGraph(4, 'root link expands one level', 2, 1);
assert.equal(card(data.root_id).querySelector('.flow-node-link').getAttribute('aria-expanded'), 'true');
assert.equal(card(data.root_id).querySelector('.flow-toggle').getAttribute('aria-expanded'), 'true');
assert.equal(log.scroll.length, 0, 'root expansion leaves the map in view');
assert.equal($('graph-viewport').scrollLeft, 0, 'opening the root keeps its already visible title in view');
assert.equal(joins(data.root_id).length, 1);
assert.ok(joins(data.root_id)[0].textContent.includes('Both required'), 'both prerequisites meet at an explicit joint requirement');
assert.deepEqual(edges(data.root_id).map(edge => [edge.dataset.from, edge.dataset.to]).sort(),
  [['estimates', 'conclusion'], ['observation', 'conclusion']],
  'the first-level graph combines the two independent inputs at the final inference');
assert.ok(!edges().some(edge => edge.dataset.from === 'observation' && edge.dataset.to === 'estimates'),
  'a related prerequisite link does not invent a logical dependency between parallel inputs');

const branch = byId.get('estimates');
click(card(branch.id).querySelector('.flow-node-link'));
verifyGraph(6, 'nested branch link expands its local graph', 2, 1);
assert.ok(scope(branch.id), 'the expanded branch has its own SVG scope');
assert.equal(edges(branch.id).length, 0, 'parallel estimates have no prerequisite path between them');
assert.equal(outputs(branch.id).length, 0, 'parallel estimates have no conclusion arrow between them');
assert.equal(edges(data.root_id).length, 2, 'expanding an input retains the outer inference');
for (const childId of branch.children) {
  assert.equal(card(childId).parentElement.closest('.flow-node'), card(branch.id), 'parallel estimate is inside its enclosing group');
}

const selectedSummary = $('article').textContent;
click(card(branch.id).querySelector('.flow-toggle'));
verifyGraph(4, 'nested branch collapsed', 2, 1);
assert.equal(card(branch.id).querySelector('.flow-toggle').getAttribute('aria-expanded'), 'false');
assert.equal($('article').textContent, selectedSummary, 'collapsing a selected branch retains its explanation');
click(card(branch.id).querySelector('.flow-node-link'));
verifyGraph(6, 'same-hash branch link re-expands', 2, 1);

const leafId = branch.children.at(-1);
resetLog();
click(card(leafId).querySelector('.flow-node-link'));
assert.equal($('article').children[0].textContent, byId.get(leafId).title, 'graph selection displays leaf explanation');
assert.equal(card(leafId).querySelector('.flow-node-link').getAttribute('aria-current'), 'page');
assert.ok(!log.focus.includes($('reader-main')), 'graph selection keeps focus out of article');
assert.equal(log.scroll.length, 0, 'graph selection does not scroll the page away from the map');
verifyFooter();
if (staticFooter?.querySelector('a')) {
  const selectedHash = location.hash;
  click(staticFooter.querySelector('a'));
  assert.equal(location.hash, selectedHash, 'rights link does not trigger node selection');
  verifyFooter();
}

click($('read-selected'));
assert.equal(document.activeElement, $('reader-main'), 'Read focuses the explanation boundary');
assert.equal(log.scroll.at(-1), $('reader-main'), 'Read scrolls to explanation');
click($('back-to-map'));
assert.equal(log.scroll.at(-1), $('flowchart-panel'), 'Back scrolls to flowchart');
assert.equal(document.activeElement, card(leafId).querySelector('.flow-node-link'), 'Back restores selected box focus');

click($('collapse-all')); verifyGraph(1, 'all collapsed');
assert.ok($('map-status').textContent.includes('inside a collapsed block'), 'hidden selection is explained');
click($('back-to-map'));
assert.equal(document.activeElement, $('map-heading'), 'Back focuses map heading when selected card is hidden');
click($('expand-all')); verifyGraph(6, 'all expanded', 2, 1);
click(card(data.root_id).querySelector('.flow-node-link'));
const proseLink = $('article').querySelector('.prose').querySelector('a[href^="#node="]');
assert.ok(proseLink, 'root prose contains child link');
const proseTarget = proseLink.href.slice(6);
resetLog(); click(proseLink);
assert.equal($('article').children[0].textContent, byId.get(proseTarget).title, 'prose child link changes explanation');
assert.equal(document.activeElement, $('reader-main'), 'prose navigation focuses explanation boundary');
assert.equal(log.scroll.at(-1), $('reader-main'), 'prose navigation brings new explanation into view');

resetLog();
click(card(proseTarget).querySelector('.flow-node-link'));
assert.ok(!log.focus.includes($('reader-main')), 'same-hash map selection also preserves map focus');
assert.equal(log.scroll.length, 0, 'same-hash map selection also preserves page position');

mount('#node=' + leafId);
resetLog(); start();
verifyGraph(6, 'direct leaf URL opens its ancestors', 2, 1);
assert.equal($('article').children[0].textContent, byId.get(leafId).title, 'direct URL selects the requested explanation');
assert.equal(card(leafId).querySelector('.flow-node-link').getAttribute('aria-current'), 'page');
assert.equal(log.scroll.length, 0, 'direct URL startup does not automatically scroll away from the map');

// The shared geometry verifier checks the actual fixture and independent DAGs.
const layoutLogicNode = extractLayout(scripts.at(-1)[2]);
verifyLayout(layoutLogicNode(data.root_id, byId, new Set([data.root_id]), data.root_id), 'first-level geometry', byId);
verifyLayout(layoutLogicNode(data.root_id, byId, new Set([data.root_id, branch.id]), branch.id), 'nested geometry', byId);
runSyntheticCases(layoutLogicNode);

console.log('PASS: collapsed startup, atomic nested graph, authored dependencies, parallel parts, recursive disclosure, direct links, navigation, and horizontal DAG geometry.');
console.log('Pure DOM checks only; browser layout, font metrics, and visual appearance are not evaluated.');
