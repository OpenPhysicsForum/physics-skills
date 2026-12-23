"""Find versioned paper sources in research logs and record reviewed replacements."""
import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import os
import tempfile

ARXIV = re.compile(
    r'(?:https?://(?:www\.|export\.)?arxiv\.org/(?:abs|pdf|html)/|arxiv:\s*)'
    r'(\d{4}\.\d{4,5}|[a-z][a-z.\-]*/\d{7})(?:v([1-9]\d*))?(?:\.pdf)?/?(?:[?#].*)?', re.I)


def identity(source):
    m = ARXIV.fullmatch(source.strip())
    if m:
        return 'arXiv:' + m[1].lower(), int(m[2]) if m[2] else None


def safe(path):
    if not path or path.startswith(('/', 'scratch/', '_scratch/', 'external/')) or any(
            s in ('', '.', '..') for s in path.split('/')) or '\\' in path:
        raise ValueError('Expected a project-relative active path')
    return path


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', nargs=2, metavar=('OLD_LOG', 'NEW_LOG'))
    parser.add_argument('--paths', nargs=2)
    parser.add_argument('--scratch-at')
    parser.add_argument('--inferred', action='store_true')
    parser.add_argument('--record-path')
    args = parser.parse_args()
    root = Path('.openphysics/research')
    log = root / 'contributions.json'
    history = root / 'file-history.json'
    if root.resolve() != Path.cwd()/root or log.is_symlink() or history.is_symlink():
        parser.error('Use regular repository records')
    old = history.read_bytes() if history.exists() else b'[]'
    records = json.loads(old)
    papers = defaultdict(lambda: defaultdict(list))
    refs = {}
    for row in json.loads(log.read_text()):
        if 'Paper' not in row.get('flags', []):
            continue
        ids = {v for s in row.get('sources', []) if (v := identity(s))}
        versions = {v for v in ids if v[1] is not None}
        if len(versions) != 1 or len({v[0] for v in ids}) != 1:
            print(row['id'], 'review source and version manually')
            continue
        doc, version = versions.pop()
        refs[row['id']] = doc, version
        papers[doc][version].append(row['id'])
    if not args.record:
        for doc, versions in sorted(papers.items()):
            print(doc)
            for v in sorted(versions):
                matches = [e for e in records if e.get('documentId') == doc and e.get('version') == v]
                state = matches[0]['scratchAt'] if matches else 'no scratch date'
                print(' v%d' % v, ', '.join(versions[v]), state)
        return
    a, b = args.record
    if not args.paths or not args.scratch_at or not {a,b} <= refs.keys():
        parser.error('Supply both paths, an explicit scratch time and two verified revision log IDs')
    doc, before = refs[a]
    other, after = refs[b]
    if doc != other or before >= after or len(papers[doc][before]) != 1 or len(papers[doc][after]) != 1:
        parser.error('Expected two unambiguous, ordered revisions of one paper')
    stamp = datetime.fromisoformat(args.scratch_at.replace('Z', '+00:00'))
    if stamp.tzinfo is None or 'T' not in args.scratch_at:
        parser.error('scratchAt must include time and timezone')
    src, dst = map(safe, args.paths)
    if src == dst:
        parser.error('Use distinct indexed paths for revisions')
    event = dict(path=src, replacedBy=dst, documentId=doc, version=before,
                 replacedByVersion=after, scratchAt=args.scratch_at, contribution=b,
                 inferred=args.inferred)
    if args.record_path:
        event['recordPath'] = safe(args.record_path)
    if event in records:
        print('Already recorded')
        return
    if any(e['path'] == src or (e.get('documentId'),e.get('version')) == (doc,before) for e in records):
        parser.error('Conflicting history. Review the existing entry.')
    with tempfile.NamedTemporaryFile('w', dir=root, delete=False) as tmp:
        json.dump(records+[event], tmp, indent=2, ensure_ascii=False)
        tmp.write('\n')
    if (history.read_bytes() if history.exists() else b'[]') != old:
        Path(tmp.name).unlink()
        parser.error('History changed during review')
    os.replace(tmp.name, history)
    print('Recorded', doc, before, 'at', args.scratch_at)


if __name__ == '__main__':
    run()
