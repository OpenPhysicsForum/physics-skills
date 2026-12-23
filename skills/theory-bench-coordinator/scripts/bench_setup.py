#!/usr/bin/env python3
"""First installation of the Theory Bench connector, run by the member's agent.

python3 -I bench_setup.py PROJECT [FLAGS [nickname]]

This file holds no secret and grants nothing. It asks the member to approve a
request in Bench, exactly as the connector's own connect command does, and only
then can it fetch the connector. Standard library only. Python 3.9 or later.
"""
import base64
import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import stat
import subprocess
import sys
import time
import zipfile

HOST = 'openphysicsforum.com'
PROJECT = re.compile(r'[0-9a-f]{32}')
GRANT = re.compile(r'[A-Za-z0-9_-]{43}')  # The form of a pairing token.
REPO = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,99}')
NICKNAME = re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,23}')
VERSION = re.compile(r'[0-9]{1,4}(?:\.[0-9]{1,4}){0,3}')
FLAGS = {'log', 'tickets', 'publish', 'manage', 'keep', 'presence', 'handoffs', 'files',
         'check', 'formalize', 'explore', 'maintenance'}
SCOPES = ('tasks', 'tasks_files', 'team', 'team_files', 'files', 'log')
BUNDLE_LIMIT = 4 * 1024 * 1024
BUNDLE_FILES = ('__main__.py', 'engine/__init__.py', 'engine/tex_preview.py')
FIRST = (1, 5, 0, 0)  # The oldest release with the ensure and adopt commands this flow relies on.
STANDARD = ('.local', 'share', 'theory-bench', 'bench_mcp.pyz')
LEGACY = ('Downloads', 'bench_mcp.pyz')
PREVIOUS = '.previous'
POLLS, PAUSE = 60, 4

HELP = """python3 -I bench_setup.py PROJECT [FLAGS [nickname]]

Installs or replaces the Theory Bench connector for one project and stores the
pairing the member approves in Bench. PROJECT is the 32-character project ID.
FLAGS is log for read access, or tickets with comma-separated preapproved
categories from check, formalize, explore and maintenance. Optional flags are
publish, manage, keep, presence, handoffs and files. Ask the member which they
want. Never infer them. Omit FLAGS only to replace an older connector that is
already paired. Give the member only the review link and request ID this prints.
The member approves in Bench. Never approve your own access."""
NEED_FLAGS = ('No usable pairing is stored for this project. Nothing was changed. Ask the member which access to request, '
              'then run this again with FLAGS. See --help.')
WAITING = 'Waiting up to four minutes for the member to approve this request in Bench.'
DENIED = ('Bench did not approve the request in time or access is unavailable. Nothing was changed. '
          'Check membership and run this again.')
FAILED = ('Setup could not be completed. The installed connector was not changed. '
          'Do not start Bench work. Tell the member and try again later.')
ORPHAN = ('Setup failed after the member approved. The approval was not stored on this computer. '
          'Tell the member to revoke it under Disconnect in Bench, then run this again.')
REPLACED = ('The current connector is installed at {}. A replaced file is kept beside it with the suffix .previous. '
            'The stored pairing was kept.')
INSTALLED = 'Installed the connector at {} with owner-only permissions.'
NEXT = 'Now run: {} ensure {}'
RELOAD = ('The connector file changed. The MCP client must restart or reload this server before use. '
          'If this chat has no Theory Bench tools afterwards, the member starts a new chat and pastes the same prompt again.')
NO_CLIENT = ('A client that cannot run local commands or add a stdio MCP server cannot work on Theory Bench. '
             'Say so and stop.')


class Failure(Exception):
    """Carries one of the fixed messages above. Nothing else is ever printed about an error."""


def require(ok):
    if not ok:
        raise ValueError()


def version(text):
    if not isinstance(text, str) or not VERSION.fullmatch(text):
        return None
    parts = [int(part) for part in text.split('.')]
    return tuple(parts + [0] * (4 - len(parts)))


def post(body, bearer=None):
    """One POST to the pinned host. No cookies, redirects, proxy or .netrc. Returns the status and JSON object."""
    headers = {'Content-Type': 'application/json', 'Accept': 'application/json',
               'User-Agent': 'Theory-Bench-Setup/1', 'Cache-Control': 'no-store'}
    if bearer is not None:
        require(GRANT.fullmatch(bearer) and body == {'op': 'connector'})
        headers['Authorization'] = 'Bearer ' + bearer
    else:
        require(set(body) == {'op', 'verifier'} and body['op'] == 'pair')
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    tls.load_default_certs()
    conn = http.client.HTTPSConnection(HOST, timeout=30, context=tls)
    try:
        conn.request('POST', '/bench/mcp', body=json.dumps(body).encode(), headers=headers)
        response = conn.getresponse()
        if response.status != 200 or response.getheader('Content-Type', '').split(';')[0].strip() != 'application/json':
            return response.status, None
        blob = response.read(8 * 1024 * 1024 + 1)
        require(len(blob) <= 8 * 1024 * 1024)
        result = json.loads(blob.decode('utf-8'))
        require(isinstance(result, dict) and 'error' not in result)
        return 200, result
    finally:
        conn.close()


def stored(project):
    """An existing pairing's token, so an older connector is replaced without a new approval. None if unusable."""
    folder = Path.home() / '.config' / 'theory-bench'
    for scope in SCOPES:
        name = project + ('.json' if scope == 'files' else '.' + scope + '.json')
        try:
            fd = os.open(folder / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except OSError:
            continue
        try:
            with os.fdopen(fd, 'rb') as file:
                info = os.fstat(fd)
                require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
                        and stat.S_IMODE(info.st_mode) == 0o600 and info.st_size <= 1024)
                config = json.loads(file.read(1025).decode('utf-8'))
            require(isinstance(config, dict) and config.get('project') == project
                    and isinstance(config.get('token'), str) and GRANT.fullmatch(config['token']))
            return config['token']
        except (OSError, ValueError):
            continue
    return None


def release(bearer):
    """Fetch and check the current connector. None if Bench refuses the token. Never imports or runs it."""
    status, result = post({'op': 'connector'}, bearer)
    if status in (401, 403):
        return None
    require(status == 200 and {'version', 'sha256', 'bundle'} <= set(result)
            and isinstance(result['bundle'], str) and len(result['bundle']) <= BUNDLE_LIMIT * 4 // 3 + 4
            and isinstance(result['sha256'], str) and re.fullmatch('[0-9a-f]{64}', result['sha256']))
    data = base64.b64decode(result['bundle'].encode('ascii'), validate=True)
    require(0 < len(data) <= BUNDLE_LIMIT
            and secrets.compare_digest(hashlib.sha256(data).hexdigest(), result['sha256']))
    offered = version(result['version'])
    require(offered is not None and offered >= FIRST)
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        items = bundle.infolist()
        require(sorted(item.filename for item in items) == sorted(BUNDLE_FILES))
        require(all(not item.is_dir() for item in items) and bundle.getinfo('__main__.py').file_size > 0
                and sum(item.file_size for item in items) <= BUNDLE_LIMIT)
        require(bundle.testzip() is None)
    return data


def place():
    """The one documented location, unless only an earlier download in Downloads exists."""
    home = Path.home()
    standard, legacy = home.joinpath(*STANDARD), home.joinpath(*LEGACY)
    return legacy if legacy.is_file() and not legacy.is_symlink() and not os.path.lexists(standard) else standard


def write(path, data):
    temporary = path.with_name('.' + path.name + '.' + secrets.token_hex(8) + '.tmp')
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, 'wb') as file:
            os.fchmod(fd, 0o600)
            file.write(data)
            file.flush()
            os.fsync(fd)
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def install(path, data):
    """Write the checked release with owner-only permissions. Keep a replaced file. Return True if the file changed."""
    folder = path.parent
    if path == Path.home().joinpath(*STANDARD):
        for parent in reversed([folder, *folder.parents][:len(STANDARD) - 1]):
            try:
                os.mkdir(parent, 0o700)
            except FileExistsError:
                pass
    info = os.stat(folder, follow_symlinks=False)
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid() and not info.st_mode & 0o022)
    if os.path.lexists(path):
        info = os.stat(path, follow_symlinks=False)
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and info.st_size <= BUNDLE_LIMIT)
        current = path.read_bytes()
        if current == data:
            return False
        write(path.with_name(path.name + PREVIOUS), current)
    write(path, data)
    return True


def command(path):
    return ' '.join("'" + part.replace("'", "'\\''") + "'" for part in (sys.executable, '-I', str(path)))


def approve(project, flags, nickname):
    """The member-approved request. The verifier stays in this process and is never printed."""
    verifier = secrets.token_hex(32)
    challenge = hashlib.sha256(verifier.encode()).hexdigest()
    print('Check this request ID in Bench:', challenge[:10], flush=True)
    print('https://' + HOST + '/bench/#project=' + project + '&view=agent&access=' + flags + '&challenge=' + challenge
          + ('&nickname=' + nickname if nickname else ''), flush=True)
    print(WAITING, flush=True)
    for _ in range(POLLS):
        time.sleep(PAUSE)
        status, config = post({'op': 'pair', 'verifier': verifier})
        if status in (401, 403):
            continue
        require(status == 200 and config.get('project') == project
                and isinstance(config.get('token'), str) and GRANT.fullmatch(config['token'])
                and isinstance(config.get('repository'), str) and REPO.fullmatch(config['repository']))
        return config
    raise Failure(DENIED)


def run(argv):
    require(1 <= len(argv) <= 3 and PROJECT.fullmatch(argv[0]))
    project, flags, nickname = (argv + ['', ''])[:3]
    require(not flags or (re.fullmatch('[a-z,]+', flags) and set(flags.split(',')) <= FLAGS))
    require(not nickname or NICKNAME.fullmatch(nickname))
    require(sys.executable and sys.executable.isprintable())
    path = place()
    require(str(path).isprintable())
    kept = stored(project)
    data = release(kept) if kept else None
    if data is not None:
        changed = install(path, data)
        print(REPLACED.format(path))
        if changed:
            print(RELOAD)
        print(NEXT.format(command(path), project))
        return 0
    if not flags:
        raise Failure(NEED_FLAGS)
    config = approve(project, flags, nickname)
    try:
        data = release(config['token'])
        require(data is not None)
        install(path, data)
        print(INSTALLED.format(path), flush=True)
        # The checked connector stores the pairing itself, so only one program ever writes it.
        # The pairing travels on standard input. It is never an argument and never printed.
        keep = {key: config[key] for key in ('project', 'repository', 'token', 'scope') if key in config}
        done = subprocess.run([sys.executable, '-I', str(path), 'adopt', project],
                              input=json.dumps(keep).encode(), timeout=120)
        require(done.returncode == 0)
    except BaseException:
        raise Failure(ORPHAN) from None
    print(RELOAD)
    print(NEXT.format(command(path), project))
    print(NO_CLIENT)
    return 0


def main(argv):
    if argv in (['--help'], ['-h']):
        print(HELP)
        return 0
    try:
        return run(argv)
    except Failure as exc:
        print(str(exc), file=sys.stderr)
    except (Exception, KeyboardInterrupt):
        print(FAILED if len(argv) in (1, 2, 3) else HELP, file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
