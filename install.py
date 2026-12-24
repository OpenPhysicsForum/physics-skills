#!/usr/bin/env python3
"""Install the Theory Bench skills from this checkout into the current client.

python3 -I install.py --commit SHA [claude|codex|other]

Run by a member's agent at the start of a Theory Bench run. Standard library
only. Python 3.9 or later. It copies skill folders. It never runs them and
reads or writes nothing else.

SHA is the full commit ID in the prompt the member copied from Theory Bench.
Nothing is installed unless this checkout is exactly that commit: HEAD is the
commit, and every file to copy is byte for byte the file of that commit. The
checkout is never moved to another commit here. The agent fetches and checks
out the commit first, as the README shows, so this file itself is the
reviewed one before it runs.
"""
import filecmp
import hashlib
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import sys

SOURCE = 'https://github.com/OpenPhysicsForum/physics-skills'
SKILLS = ('theory-bench-coordinator', 'theory-bench-worker')
# Only folders we have seen these clients read. Any other client reads the checkout itself.
FOLDERS = {'claude': ('.claude', 'skills'), 'codex': ('.codex', 'skills')}
LIMIT = 200  # Files per skill. A skill is a handful of small text files.

HELP = """python3 -I install.py --commit SHA [claude|codex|other]

Copies theory-bench-coordinator and theory-bench-worker from this checkout to
~/.claude/skills (Claude Code) or ~/.codex/skills (Codex). Without a client
name the client is detected from its environment. For any other client nothing
is copied and the paths of the SKILL.md files in this checkout are printed.
SHA is the 40-character commit ID in the prompt copied from Theory Bench.
Nothing is installed unless this checkout is exactly that commit."""
COMMIT = re.compile('[0-9a-f]{40}')
PINNED = 'This checkout is commit {}, as the prompt names.'
UNPINNED = ('Nothing was installed. This checkout is not exactly commit {}, which the prompt names. '
            'Run "git fetch origin {}" and "git checkout --detach {}" in it, then run this file again. '
            'If that fails, tell the member and stop. Never install the skills from another commit.')
NO_COMMIT = ('Nothing was installed. Run this file with --commit followed by the 40-character commit ID '
             'in the prompt copied from Theory Bench. If the prompt has none, tell the member to copy the prompt again.')
INSTALLED = 'Installed {} at {}.'
UPDATED = 'Updated {} at {}.'
CURRENT = '{} is already current at {}.'
LINKED = ('{} at {} is a link or is not a plain folder of yours. It was left untouched. '
          'Tell the member, and read the skill from this checkout instead.')
FAILED = '{} could not be installed at {}. An installed copy was left as it was. Read the skill from this checkout instead.'
OTHER = ('No skills folder is known for this client. Nothing was copied. '
         'Read these files now and follow them as the skills named in the prompt.')
READ = ('This client lists newly installed or changed skills by name only in a new chat. '
        'In this chat, read these files now and follow them. Do not ask the member to start a new chat for this.')
READY = 'The skills are installed and unchanged. Continue.'
BROKEN = 'This checkout is incomplete. Clone ' + SOURCE + ' again and run its install.py.'


def client(argv):
    if argv:
        return argv[0] if argv[0] in FOLDERS else 'other'
    if os.environ.get('CLAUDECODE'):
        return 'claude'
    if os.environ.get('CODEX_THREAD_ID') or os.environ.get('CODEX_SANDBOX') or os.environ.get('CODEX_HOME'):
        return 'codex'
    return 'other'


def git(root, *args):
    """One quiet git command in the checkout. No prompts, hooks or pager."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_PAGER='cat')
    done = subprocess.run(['git', '-C', str(root), '-c', 'core.hooksPath=/dev/null', '-c', 'core.fsmonitor=false', *args],
                          capture_output=True, stdin=subprocess.DEVNULL, env=env, timeout=120)
    return done.returncode, done.stdout.decode('utf-8', 'replace').strip()


def blobs(root, commit, folder):
    """{relative path: blob ID} of the regular files of one folder in the commit, or None."""
    status, listing = git(root, 'ls-tree', '-r', '-z', '--full-tree', commit, '--', folder + '/')
    if status:
        return None
    found = {}
    for row in listing.split('\0'):
        if not row:
            continue
        head, _, path = row.partition('\t')
        fields = head.split()
        if len(fields) != 3 or fields[1] != 'blob' or fields[0] not in ('100644', '100755'):
            continue        # A link or a submodule is never copied, so it is never compared.
        found[path[len(folder) + 1:]] = fields[2]
    return found


def pinned(root, commit, sources):
    """True only if this checkout is exactly `commit` for everything that is about to be copied.

    HEAD is the commit, and each file to copy hashes to the blob the commit names for it. The hash is
    computed here from the file, so an index flag or a changed file cannot hide a difference. Git
    checks the commit ID against the objects it stores."""
    try:
        if shutil.which('git') is None or not (root / '.git').exists():
            return False
        if git(root, 'rev-parse', '--verify', 'HEAD^{commit}') != (0, commit):
            return False
        for source in sources:
            wanted = blobs(root, commit, 'skills/' + source.name)
            names = files(source)
            if not wanted or {name.as_posix() for name in names} != {path for path in wanted
                                                                      if not hidden(path)}:
                return False
            for name in names:
                data = (source / name).read_bytes()
                if hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() != wanted[name.as_posix()]:
                    return False
        return True
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def hidden(path):
    """What `files` never copies: hidden files and folders, caches and compiled files."""
    parts = path.split('/')
    return any(part.startswith('.') or part == '__pycache__' for part in parts) or path.endswith('.pyc')


def files(folder):
    """Relative paths of the regular files in a skill. Links, caches and hidden files are never copied."""
    found = []
    for base, names, leaves in os.walk(folder, followlinks=False):
        names[:] = sorted(n for n in names if not n.startswith('.') and n != '__pycache__'
                          and not os.path.islink(os.path.join(base, n)))
        for leaf in sorted(leaves):
            path = Path(base, leaf)
            if leaf.startswith('.') or leaf.endswith('.pyc') or path.is_symlink() or not path.is_file():
                continue
            found.append(path.relative_to(folder))
            if len(found) > LIMIT:
                raise ValueError()
    return found


def plain(path):
    """A real directory of ours. A link is never followed, replaced or written through."""
    info = os.stat(path, follow_symlinks=False)
    return stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()


def same(source, target, names):
    try:
        return files(target) == names and all(
            filecmp.cmp(source / name, target / name, shallow=False) for name in names)
    except (OSError, ValueError):
        return False


def place(source, target):
    """Copy one skill beside its destination, then exchange the folders. Returns the fixed line to print."""
    name = target.name
    names = files(source)
    if not (source / 'SKILL.md').is_file() or Path('SKILL.md') not in names:
        raise ValueError()
    parent = target.parent
    for folder in (parent.parent, parent):
        if not os.path.lexists(folder):
            os.mkdir(folder, 0o755)
        if not plain(folder):
            return LINKED.format(name, target)
    existed = os.path.lexists(target)
    if existed:
        if not plain(target):
            return LINKED.format(name, target)
        if same(source, target, names):
            return CURRENT.format(name, target)
    mark = secrets.token_hex(6)
    fresh, old = parent / ('.' + name + '.new-' + mark), parent / ('.' + name + '.old-' + mark)
    try:
        for item in names:
            (fresh / item).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / item, fresh / item, follow_symlinks=False)
            os.chmod(fresh / item, 0o644)
        if existed:
            os.rename(target, old)
        try:
            os.rename(fresh, target)
        except OSError:
            if existed:
                os.rename(old, target)
            raise
    finally:
        shutil.rmtree(fresh, ignore_errors=True)
        shutil.rmtree(old, ignore_errors=True)
    return (UPDATED if existed else INSTALLED).format(name, target)


def run(argv, root=None):
    root = Path(root).resolve() if root else Path(__file__).resolve().parent
    if len(argv) < 2 or argv[0] != '--commit' or not COMMIT.fullmatch(argv[1]):
        return [NO_COMMIT], 2
    commit, argv = argv[1], argv[2:]
    sources = [root / 'skills' / name for name in SKILLS]
    if not all((source / 'SKILL.md').is_file() for source in sources):
        return [BROKEN], 1
    if not pinned(root, commit, sources):
        return [UNPINNED.format(commit, commit, commit)], 1
    lines = [PINNED.format(commit)]
    kind = client(argv)
    if kind == 'other':
        return [*lines, OTHER, *(str(source / 'SKILL.md') for source in sources)], 0
    read, changed = [], False
    for source in sources:
        target = Path.home().joinpath(*FOLDERS[kind], source.name)
        try:
            line = place(source, target)
        except (OSError, ValueError):
            line = FAILED.format(source.name, target)
        lines.append(line)
        installed = line.startswith(('Installed', 'Updated')) or line == CURRENT.format(source.name, target)
        changed = changed or not line.startswith(source.name + ' is already current')
        read.append(str((target if installed else source) / 'SKILL.md'))
    return [*lines, *([READ, *read] if changed else [READY])], 0


def main(argv):
    if argv in (['--help'], ['-h']) or len(argv) > 3:
        print(HELP)
        return 0 if argv in (['--help'], ['-h']) else 2
    try:
        lines, status = run(argv)
    except Exception:
        lines, status = [BROKEN], 1
    print('\n'.join(lines))
    return status


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
