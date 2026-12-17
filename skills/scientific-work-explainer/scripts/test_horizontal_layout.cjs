#!/usr/bin/env node
'use strict';

// Verify declared graph geometry without a browser, CSS layout, or network.
// Usage: node test_horizontal_layout.cjs [reader-template-or-generated.html]
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const EPSILON = 1e-7;
const close = (actual, expected) => Math.abs(actual - expected) <= EPSILON;
const within = (value, low, high) => value >= low - EPSILON && value <= high + EPSILON;
const rectangle = ({x, y, width, height}) => ({left:x, top:y, right:x + width, bottom:y + height});
const overlaps = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > EPSILON
  && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > EPSILON;

function extractLayout(source) {
  const startAt = source.indexOf('function wrapText(');
  const endAt = source.indexOf('function revealGraphNode(');
  assert.ok(startAt >= 0 && endAt > startAt, 'layout functions can be isolated for geometry checks');
  return vm.runInNewContext(source.slice(startAt, endAt) + '\nlayoutLogicNode;', {});
}

function segments(pathData) {
  assert.equal(typeof pathData, 'string', 'route is SVG path data');
  const tokenPattern = /[a-zA-Z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?/g;
  const tokens = pathData.match(tokenPattern) || [];
  assert.equal(pathData.replace(tokenPattern, '').replace(/[\s,]/g, ''), '', 'route has no unparsed path data');
  const result = [];
  let point;
  for (let index = 0; index < tokens.length;) {
    const command = tokens[index++];
    assert.ok(['M', 'L', 'H', 'V'].includes(command), `unsupported route command: ${command}`);
    assert.ok(point || command === 'M', 'route begins with an absolute move');
    assert.ok(!point || command !== 'M', 'route stays connected from its source to its destination');
    const first = Number(tokens[index++]);
    const second = ['M', 'L'].includes(command) ? Number(tokens[index++]) : undefined;
    assert.ok(Number.isFinite(first) && (second === undefined || Number.isFinite(second)), 'route coordinates are finite');
    const next = ['M', 'L'].includes(command) ? [first, second]
      : command === 'V' ? [point[0], first] : [first, point[1]];
    if (point && command !== 'M') {
      assert.ok(close(point[0], next[0]) || close(point[1], next[1]), 'routes use orthogonal segments');
      if (!close(point[0], next[0]) || !close(point[1], next[1])) result.push([point, next]);
    }
    point = next;
  }
  assert.ok(result.length, 'route contains a nonzero segment');
  return result;
}

function crossesInterior([first, last], box) {
  return close(first[0], last[0])
    ? box.left + EPSILON < first[0] && first[0] < box.right - EPSILON
      && Math.min(Math.max(first[1], last[1]), box.bottom) - Math.max(Math.min(first[1], last[1]), box.top) > EPSILON
    : box.top + EPSILON < first[1] && first[1] < box.bottom - EPSILON
      && Math.min(Math.max(first[0], last[0]), box.right) - Math.max(Math.min(first[0], last[0]), box.left) > EPSILON;
}

function expectedRanks(node) {
  const ranks = new Map();
  const parents = new Map(node.children.map(id => [id, []]));
  for (const rule of node.logic || []) parents.get(rule.to).push(...rule.from);
  function rank(id, pending = new Set()) {
    if (ranks.has(id)) return ranks.get(id);
    assert.ok(!pending.has(id), 'fixture has no cyclic dependency');
    const next = new Set([...pending, id]);
    const value = Math.max(0, ...parents.get(id).map(from => rank(from, next) + 1));
    ranks.set(id, value);
    return value;
  }
  node.children.forEach(id => rank(id));
  return ranks;
}

function movesRight(segment, label) {
  const [first, last] = segment;
  assert.ok(close(first[1], last[1]) && last[0] > first[0] + EPSILON, `${label}: arrow travels horizontally right`);
}

function verifyLayout(layout, label, byId) {
  assert.ok(Number.isFinite(layout.width) && Number.isFinite(layout.height), `${label}: finite card dimensions`);
  assert.ok(layout.width >= 260 && layout.height >= layout.headerHeight, `${label}: visible card dimensions`);
  if (!layout.children.length) {
    assert.equal(layout.connections.length, 0, `${label}: a leaf or collapsed card has no internal arrows`);
    return;
  }
  assert.ok(layout.bodyY > layout.headerHeight && layout.bodyX >= 0, `${label}: children follow their parent's header`);
  assert.ok(layout.bodyX + layout.bodyWidth <= layout.width && layout.bodyY + layout.bodyHeight < layout.height,
    `${label}: graph body fits in its parent frame`);
  const boxes = [...layout.children];
  const positions = new Map(boxes.map(box => [box.id, box]));
  if (byId) {
    const node = byId.get(layout.id);
    assert.ok(node, `${label}: layout identifies an authored node`);
    assert.deepEqual(boxes.map(box => box.id).sort(), [...node.children].sort(), `${label}: every direct child appears exactly once`);
    const ranks = expectedRanks(node);
    for (const box of boxes) assert.equal(box.rank, ranks.get(box.id), `${label}: ${box.id} has its dependency rank`);
    const expected = new Map();
    for (const rule of node.logic || []) expected.set(rule.to, [...(expected.get(rule.to) || []), ...rule.from]);
    assert.deepEqual([...layout.connections].map(rule => rule.to).sort(), [...expected.keys()].sort(),
      `${label}: only authored conclusions have relation labels and output arrows`);
    for (const connection of layout.connections) {
      const inputs = expected.get(connection.to).sort();
      assert.deepEqual([...connection.from].sort(), inputs, `${label}: relation preserves all authored inputs`);
      assert.deepEqual([...connection.paths].map(route => route.from).sort(), inputs, `${label}: each authored input has exactly one route`);
    }
  }
  for (const box of boxes) {
    assert.ok(box.x >= 0 && box.y >= 0 && box.x + box.width <= layout.bodyWidth && box.y + box.height <= layout.bodyHeight,
      `${label}: ${box.id} fits in local graph body`);
    assert.equal(box.width, box.layout.width, `${label}: ${box.id} reserves its complete nested width`);
    assert.equal(box.height, box.layout.height, `${label}: ${box.id} reserves its complete nested height`);
    verifyLayout(box.layout, `${label}/${box.id}`, byId);
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j];
    assert.ok(!overlaps(rectangle(a), rectangle(b)), `${label}: siblings ${a.id} and ${b.id} do not overlap`);
    if (a.rank === b.rank) {
      assert.ok(close(a.x, b.x), `${label}: equal-rank siblings ${a.id} and ${b.id} share an x column`);
      assert.ok(a.y + a.height <= b.y || b.y + b.height <= a.y,
        `${label}: equal-rank siblings ${a.id} and ${b.id} stack vertically`);
    } else {
      const [before, after] = a.rank < b.rank ? [a, b] : [b, a];
      assert.ok(before.x + before.width < after.x, `${label}: rank ${before.rank} lies entirely left of rank ${after.rank}`);
    }
  }
  const labels = [...layout.connections].map(connection => ({
    to:connection.to, left:connection.x - connection.labelWidth / 2, top:connection.y,
    right:connection.x + connection.labelWidth / 2, bottom:connection.y + connection.labelHeight
  }));
  for (const relation of labels) {
    assert.ok(relation.left >= 0 && relation.right <= layout.bodyWidth
      && relation.top >= 0 && relation.bottom <= layout.bodyHeight, `${label}: ${relation.to} relation label fits in its graph`);
    assert.ok(relation.right > relation.left && relation.bottom > relation.top, `${label}: relation label has positive dimensions`);
    for (const box of boxes) assert.ok(!overlaps(relation, rectangle(box)), `${label}: relation label does not overlap ${box.id}`);
  }
  for (let i = 0; i < labels.length; i++) for (let j = i + 1; j < labels.length; j++) {
    assert.ok(!overlaps(labels[i], labels[j]), `${label}: ${labels[i].to} and ${labels[j].to} relation labels do not overlap`);
  }
  for (const [index, connection] of [...layout.connections].entries()) {
    const relation = labels[index], target = positions.get(connection.to);
    assert.ok(target, `${label}: connection target exists`);
    assert.ok(relation.right < target.x, `${label}: relation label precedes its target horizontally`);
    const allRoutes = [];
    for (const route of connection.paths) {
      const source = positions.get(route.from), routeSegments = segments(route.d);
      assert.ok(source && route.to === connection.to, `${label}: input route names its source and conclusion`);
      assert.ok(source.rank < target.rank, `${label}: input dependency advances in rank`);
      const first = routeSegments[0][0], last = routeSegments.at(-1)[1];
      assert.ok(close(first[0], source.x + source.width) && within(first[1], source.y, source.y + source.height),
        `${label}: ${route.from} input exits its source's right edge`);
      assert.ok(close(last[0], relation.left) && within(last[1], relation.top, relation.bottom),
        `${label}: ${route.from} input enters the relation's left edge`);
      movesRight(routeSegments[0], `${label}: ${route.from} source exit`);
      movesRight(routeSegments.at(-1), `${label}: ${route.from} relation entry`);
      allRoutes.push(...routeSegments);
    }
    const outputSegments = segments(connection.output), first = outputSegments[0][0], last = outputSegments.at(-1)[1];
    assert.ok(close(first[0], relation.right) && within(first[1], relation.top, relation.bottom),
      `${label}: output exits the relation's right edge`);
    // SVG arrowheads stop a few pixels before the card border.
    assert.ok(within(last[0], target.x - 8, target.x) && within(last[1], target.y, target.y + target.height),
      `${label}: output enters the conclusion's left side`);
    movesRight(outputSegments[0], `${label}: relation output exit`);
    movesRight(outputSegments.at(-1), `${label}: conclusion entry`);
    allRoutes.push(...outputSegments);
    for (const segment of allRoutes) {
      for (const point of segment) assert.ok(within(point[0], 0, layout.bodyWidth) && within(point[1], 0, layout.bodyHeight),
        `${label}: every route stays in its graph bounds`);
      for (const box of boxes) assert.ok(!crossesInterior(segment, rectangle(box)),
        `${label}: prerequisite route does not cross ${box.id}'s interior`);
      for (const other of labels) assert.ok(!crossesInterior(segment, other),
        `${label}: prerequisite route does not cross ${other.to}'s relation label`);
    }
  }
}

const leaf = (id, title = id) => ({id, title, children:[], logic:[]});
function fixture(layoutLogicNode, nodes, label) {
  const byId = new Map(nodes.map(node => [node.id, node]));
  const layout = layoutLogicNode('root', byId, new Set(nodes.filter(node => node.children.length).map(node => node.id)), 'root');
  verifyLayout(layout, label, byId);
  return layout;
}

function runSyntheticCases(layoutLogicNode) {
  const parallel = fixture(layoutLogicNode, [
    {id:'root', title:'Independent observations', children:['p','q','r'], logic:[]},
    leaf('p', 'An independent estimate'), leaf('q', 'A separate construction'), leaf('r', 'An unrelated bound')
  ], 'parallel observations');
  assert.equal(parallel.connections.length, 0, 'parallel observations never acquire invented arrows');
  assert.ok(parallel.children.every(child => child.rank === 0), 'parallel observations all stay in the initial column');

  const diamond = fixture(layoutLogicNode, [
    {id:'root', title:'A diamond with an independent observation', children:['d','c','unrelated','a','b'], logic:[
      {from:['a'], to:'b', label:'First implication'}, {from:['a'], to:'c', label:'Second implication with a longer explanation'},
      {from:['b'], to:'d', label:'First necessary condition'}, {from:['c'], to:'d', label:'Second necessary condition'}
    ]}, leaf('a'), leaf('b'), leaf('c'), leaf('d'), leaf('unrelated')
  ], 'diamond and separate observation');
  const joined = diamond.connections.find(connection => connection.to === 'd');
  assert.equal(joined.paths.length, 2, 'the diamond has one shared conclusion with both required inputs');
  assert.equal(diamond.connections.length, 3, 'separate rules with a common target share one relation and output');
  assert.ok(diamond.width > diamond.height, 'a short diamond reads across a horizontal canvas');

  const skip = fixture(layoutLogicNode, [
    {id:'root', title:'Original estimate and its consequence are both required', children:['a','parallel','b','c'], logic:[
      {from:['a'], to:'b', label:'Intermediate consequence'},
      {from:['a','b'], to:'c', label:'Combine the original estimate with its later consequence'}
    ]}, leaf('a'),
    {id:'parallel', title:'An independent construction with several parts', children:['p1','p2','p3'], logic:[]},
    leaf('p1'), leaf('p2'), leaf('p3'), leaf('b'), leaf('c')
  ], 'skip-rank dependency beside an expanded parallel group');
  const skipPath = skip.connections.find(connection => connection.to === 'c').paths.find(route => route.from === 'a');
  const intervening = skip.children.find(child => child.id === 'b');
  assert.ok(segments(skipPath.d).some(([first, last]) => close(first[1], last[1])
    && Math.min(first[0], last[0]) <= intervening.x && Math.max(first[0], last[0]) >= intervening.x + intervening.width
    && (first[1] < intervening.y || first[1] > intervening.y + intervening.height)),
  'a skip-rank dependency passes above or below the intervening column');

  const nested = fixture(layoutLogicNode, [
    {id:'root', title:'Uneven nested inputs combine after an intermediate step', children:['wide','tall','middle','small','result'], logic:[
      {from:['wide'], to:'middle', label:'A wide derivation supplies this result'},
      {from:['tall'], to:'small', label:'The independent tall construction supplies another result with a deliberately long explanation'},
      {from:['wide','middle','small'], to:'result', label:'All three prerequisites are necessary for the final inference'}
    ]},
    {id:'wide', title:'A wide expanded argument', children:['w1','w2','w3'], logic:[
      {from:['w1'], to:'w2', label:'Derive the second estimate'}, {from:['w2'], to:'w3', label:'Finish the argument'}
    ]}, leaf('w1'), leaf('w2'), leaf('w3'),
    {id:'tall', title:'A tall expanded collection', children:['t1','t2','t3','t4','t5'], logic:[]},
    ...['t1','t2','t3','t4','t5'].map(id => leaf(id, 'An independent observation with a title spanning several lines')),
    {id:'middle', title:'A nested intermediate join', children:['m1','m2','m3'], logic:[
      {from:['m1','m2'], to:'m3', label:'Both nested estimates are required'}
    ]}, leaf('m1'), leaf('m2'), leaf('m3'), leaf('small'), leaf('result')
  ], 'uneven expanded groups, joins, and a skip-rank input');
  const nestedPositions = new Map(nested.children.map(child => [child.id, child]));
  assert.ok(nestedPositions.get('wide').width > nestedPositions.get('tall').width, 'fixture includes unequal widths within a column');
  assert.ok(nestedPositions.get('tall').height > nestedPositions.get('wide').height, 'fixture includes unequal heights within a column');
  assert.equal(nested.connections.find(connection => connection.to === 'result').paths.length, 3,
    'three-input inference retains its complete conjunction');
  return 4;
}

module.exports = {extractLayout, segments, verifyLayout, runSyntheticCases};

if (require.main === module) {
  const input = process.argv[2] || path.resolve(__dirname, '../assets/reader.html');
  const count = runSyntheticCases(extractLayout(fs.readFileSync(input, 'utf8')));
  console.log(`PASS: ${count} horizontal DAG fixtures; ranks, ports, nesting, labels, and route clearance.`);
  console.log('Declared geometry only; browser layout and visual appearance are not evaluated.');
}
