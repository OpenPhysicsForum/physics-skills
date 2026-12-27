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
FLAGS = {'log', 'tickets', 'publish', 'manage', 'keep', 'presence', 'handoffs', 'files', 'inputs',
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
publish, manage, keep, presence, handoffs, files and inputs. Dependent work
reads the published result of its inputs from the repository, which needs
files. inputs is the narrower choice for a ticket pairing without files: it
reads only an input that Bench itself published and can verify on its own
copy of the repository, and a ticket with any other input is handed back.
Ask the member which they want. Never infer them. Omit FLAGS only to replace an older connector that is
already paired. Give the member only the review link and request ID this prints.
The member approves in Bench. Never approve your own access."""
NEED_FLAGS = ('No usable pairing is stored for this project. Nothing was changed. Ask the member which access to request, '
              'then run this again with FLAGS. See --help.')
WAITING = 'Waiting up to four minutes for the member to approve this request in Bench.'
CONFIRM_TRIES = 5
CONFIRM_NEEDED = 'Approved in Bench. Type the 6-digit code that Bench now shows in the browser where you approved.'
CONFIRM_WRONG = 'That is not the code Bench shows in your browser. Check it and try again.'
CONFIRM_SHAPE = 'The code is six digits.'
CONFIRM_ENDED = ('Bench ended this request without the right code. Nothing was changed. Run this again and approve '
                 'the new request ID.')
CONFIRM_NO_TERMINAL = ('Bench approved the request and now asks for the 6-digit code shown in the member\'s browser, which only '
                       'a person at a terminal can type. Nothing was changed. Ask the member to run this in their own '
                       'terminal, approve the new request ID it prints, and type the code there: {}')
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


UNSIGNED = ('Bench offered a connector that the Theory Bench maintainers did not sign, or one that is older than '
            'the installed connector. It was refused. The installed connector was not changed. Do not start Bench work. '
            'Tell the member.')
UNREADABLE = ('The file at {} is not a Theory Bench connector whose version can be read, so a release cannot be '
              'compared with it. Nothing was changed. Do not run that file. Tell the member to remove it, or to run '
              'the connector\'s uninstall command, and then to repeat the setup.')
UNPINNED = ('Note: this setup script pins no release key, so the connector is checked by its SHA-256 only '
            'and is not signed.')
CONNECTOR_VERSION = re.compile(
    rb"^INFO = \{'name':'theory-bench', 'version':'([0-9]{1,4}(?:\.[0-9]{1,4}){0,3})'\}$", re.M)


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


# Release signing. See docs/release-signing.md. This block is the same text in bench_mcp.py and bench_setup.py.
# Each entry is the 64 hexadecimal digits of an Ed25519 public key: the current key, then the next one, so
# that a key can be rotated. An entry that is not 64 hexadecimal digits is ignored. With none, every release
# is refused. The first is a placeholder until the owner pins the real key.
RELEASE_KEYS = ('OWNER-MUST-PIN-THE-RELEASE-PUBLIC-KEY', '')
RELEASE_NAMES = ('bench_mcp', 'bench_worker')
_ED_P = 2**255 - 19
_ED_L = 2**252 + 27742317777372353535851937790883648493
_ED_D = -121665 * pow(121666, _ED_P - 2, _ED_P) % _ED_P
_ED_I = pow(2, (_ED_P - 1) // 4, _ED_P)


def _ed_add(a, b):
    """RFC 8032 section 5.1.4, extended coordinates (X, Y, Z, T)."""
    e, f = (a[1] - a[0]) * (b[1] - b[0]) % _ED_P, (a[1] + a[0]) * (b[1] + b[0]) % _ED_P
    g, h = 2 * a[3] * b[3] * _ED_D % _ED_P, 2 * a[2] * b[2] % _ED_P
    return ((f - e) * (h - g) % _ED_P, (h + g) * (f + e) % _ED_P, (h - g) * (h + g) % _ED_P, (f - e) * (f + e) % _ED_P)


def _ed_mul(scalar, point):
    result = (0, 1, 1, 0)
    while scalar > 0:
        if scalar & 1:
            result = _ed_add(result, point)
        point = _ed_add(point, point)
        scalar >>= 1
    return result


def _ed_point(raw):
    """RFC 8032 section 5.1.3. None unless raw is the canonical encoding of a point on the curve."""
    if len(raw) != 32:
        return None
    y = int.from_bytes(raw, 'little')
    sign, y = y >> 255, y & ((1 << 255) - 1)
    if y >= _ED_P:
        return None
    x2 = (y * y - 1) * pow(_ED_D * y * y + 1, _ED_P - 2, _ED_P) % _ED_P
    if x2 == 0:
        if sign:
            return None
        x = 0
    else:
        x = pow(x2, (_ED_P + 3) // 8, _ED_P)
        if (x * x - x2) % _ED_P:
            x = x * _ED_I % _ED_P
        if (x * x - x2) % _ED_P:
            return None
        if x & 1 != sign:
            x = _ED_P - x
    return (x, y, 1, x * y % _ED_P)


_ED_B = _ed_point((4 * pow(5, _ED_P - 2, _ED_P) % _ED_P).to_bytes(32, 'little'))


def ed25519_verify(public, message, signature):
    """RFC 8032 section 5.1.7. Verification only. It handles no secret, so it need not run in constant time."""
    if not (isinstance(public, bytes) and isinstance(message, bytes) and isinstance(signature, bytes)
            and len(public) == 32 and len(signature) == 64):
        return False
    a, r, s = _ed_point(public), _ed_point(signature[:32]), int.from_bytes(signature[32:], 'little')
    if a is None or r is None or s >= _ED_L:
        return False
    k = int.from_bytes(hashlib.sha512(signature[:32] + public + message).digest(), 'little') % _ED_L
    left, right = _ed_mul(s, _ED_B), _ed_add(r, _ed_mul(k, a))
    return ((left[0] * right[2] - right[0] * left[2]) % _ED_P == 0
            and (left[1] * right[2] - right[1] * left[2]) % _ED_P == 0)


def release_statement(name, stated, digest):
    """The exact bytes a release signature covers: which archive, which version and which contents."""
    return ('theory-bench release v1\n%s\n%s\n%s\n' % (name, stated, digest)).encode('ascii')


def release_signed(name, stated, digest, signature):
    """True only if one of the pinned keys signed this name, version and SHA-256. Never raises."""
    import base64
    try:
        if not (name in RELEASE_NAMES and isinstance(stated, str) and re.fullmatch(r'[0-9]{1,4}(?:\.[0-9]{1,4}){0,3}', stated)
                and isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest)
                and isinstance(signature, str) and re.fullmatch('[A-Za-z0-9+/]{86}==', signature)):
            return False
        raw, statement = base64.b64decode(signature.encode('ascii'), validate=True), release_statement(name, stated, digest)
        return any(ed25519_verify(bytes.fromhex(key), statement, raw)
                   for key in RELEASE_KEYS if isinstance(key, str) and re.fullmatch('[0-9a-f]{64}', key))
    except Exception:
        return False
# End of the release signing block.


def trusted_roots():
    """A TLS context with the system's certificate roots only.

    -I does not stop OpenSSL from reading SSL_CERT_FILE and SSL_CERT_DIR, so a variable in the agent's
    environment could add a root. They are removed from this process before the roots are loaded.
    """
    for name in ('SSL_CERT_FILE', 'SSL_CERT_DIR'):
        os.environ.pop(name, None)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    tls.load_default_certs()
    return tls


def post(body, bearer=None):
    """One POST to the pinned host. No cookies, redirects, proxy or .netrc. Returns the status and JSON object."""
    headers = {'Content-Type': 'application/json', 'Accept': 'application/json',
               'User-Agent': 'Theory-Bench-Setup/1', 'Cache-Control': 'no-store'}
    if bearer is not None:
        require(GRANT.fullmatch(bearer) and body == {'op': 'connector'})
        headers['Authorization'] = 'Bearer ' + bearer
    else:
        require(body.get('op') == 'pair' and set(body) in ({'op', 'verifier'}, {'op', 'verifier', 'confirm'})
                and re.fullmatch('[0-9a-f]{64}', body['verifier']) and re.fullmatch('[0-9]{6}', body.get('confirm', '000000')))
    tls = trusted_roots()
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


def stated(data):
    """The version a connector archive states in its own source, as text. None if it is not such an archive."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as bundle:
            found = CONNECTOR_VERSION.findall(bundle.read('__main__.py'))
        return found[0].decode() if len(found) == 1 else None
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        return None


def present(path):
    """The connector already installed at path, as bytes, or None. Read as data only."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_size > BUNDLE_LIMIT:
        os.close(fd)
        return None
    with os.fdopen(fd, 'rb') as file:
        return file.read(BUNDLE_LIMIT + 1)


def pinned():
    """True once a real maintainer key is pinned in RELEASE_KEYS. Until then signing is inactive."""
    return any(isinstance(key, str) and re.fullmatch('[0-9a-f]{64}', key) for key in RELEASE_KEYS)


def release(bearer, current=None, found=None, installed=True):
    """Fetch and check the current connector. None if Bench refuses the token. Never imports or runs it.

    The SHA-256 in the reply proves nothing about who built the archive, because the same reply carries
    both. Unless the archive is byte for byte the one already installed, a pinned maintainer key must have
    signed its name, version and digest, and it must be newer than the installed one.

    `found` is the path of a connector file that exists on this computer, or None when there is none.
    Only then may the installed version be missing. A file that exists and whose version cannot be read
    is never treated as no connector: the release is refused and the member is told to remove the file.

    `installed` says that `current` is the file at the documented install location. Only that file is
    exempt from the checks when the release is byte for byte the same. Any other file, such as an earlier
    download, proves nothing about its own origin: the release is then always checked, with an equal
    version allowed only for identical bytes, the signature required once a key is pinned, and the
    version in the reply required to be the one the archive states.
    """
    status, result = post({'op': 'connector'}, bearer)
    if status in (401, 403):
        return None
    require(status == 200 and {'version', 'sha256', 'bundle'} <= set(result)
            and isinstance(result['bundle'], str) and len(result['bundle']) <= BUNDLE_LIMIT * 4 // 3 + 4
            and isinstance(result['sha256'], str) and re.fullmatch('[0-9a-f]{64}', result['sha256']))
    data = base64.b64decode(result['bundle'].encode('ascii'), validate=True)
    require(0 < len(data) <= BUNDLE_LIMIT
            and secrets.compare_digest(hashlib.sha256(data).hexdigest(), result['sha256']))
    exempt = installed and current is not None and current == data
    if not exempt:
        offered, have = version(result['version']), version(stated(current)) if current else None
        if found is not None and have is None:
            raise Failure(UNREADABLE.format(found))
        # Never back to an older release, nor other bytes at the installed version, whether or not a key is pinned.
        if not (offered is not None and (have is None or offered > have or (offered == have and current == data))):
            raise Failure(UNSIGNED)
        # The signature is required once a real key is pinned. Until then signing is inactive and a
        # signature the host serves is ignored.
        if pinned() and not release_signed('bench_mcp', result['version'], result['sha256'], result.get('signature')):
            raise Failure(UNSIGNED)
    offered = version(result['version'])
    require(offered is not None and offered >= FIRST)
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        items = bundle.infolist()
        require(sorted(item.filename for item in items) == sorted(BUNDLE_FILES))
        require(all(not item.is_dir() for item in items) and bundle.getinfo('__main__.py').file_size > 0
                and sum(item.file_size for item in items) <= BUNDLE_LIMIT)
        require(bundle.testzip() is None)
    require(exempt or stated(data) == result['version'])
    return data


def place():
    """(where the connector is installed, the existing file a release is compared with or None).

    The connector is installed to the one documented location and run only from there. A file there is
    the installed connector. Without one, a download in Downloads from an earlier setup is only a
    candidate: its bytes and version are compared with the release like an installed connector's, and
    it is never run, replaced or moved."""
    home = Path.home()
    standard, legacy = home.joinpath(*STANDARD), home.joinpath(*LEGACY)
    if os.path.lexists(standard):
        return standard, standard
    return standard, (legacy if os.path.lexists(legacy) else None)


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


def request_id(verifier):
    """What the member types into the approval dialog: the same ten characters the host derives. The
    review link carries only the challenge, which does not give them away."""
    return hashlib.sha256(('bench-request-id/' + verifier).encode()).hexdigest()[:10]


def confirm(verifier, again, ask=None, terminal=None):
    """The second step some hosts require: the six digits the approval dialog shows, typed where this runs.

    Returns (200, pairing). Without a terminal nobody can type the code, so the failure names the command
    the member should run themselves and nothing waits. The host ends the request after five wrong codes
    or five minutes."""
    terminal = sys.stdin.isatty() if terminal is None else terminal
    if not terminal:
        raise Failure(CONFIRM_NO_TERMINAL.format(again))
    print(CONFIRM_NEEDED, flush=True)
    for _ in range(CONFIRM_TRIES):
        code = (ask or input)('6-digit code from Bench > ').strip().replace(' ', '')
        if not re.fullmatch('[0-9]{6}', code):
            print(CONFIRM_SHAPE, flush=True)
            continue
        status, config = post({'op': 'pair', 'verifier': verifier, 'confirm': code})
        if status == 409:
            print(CONFIRM_WRONG, flush=True)
            continue
        if status != 200:
            break
        return status, config
    raise Failure(CONFIRM_ENDED)


def approve(project, flags, nickname):
    """The member-approved request. The verifier stays in this process and is never printed."""
    verifier = secrets.token_hex(32)
    challenge = hashlib.sha256(verifier.encode()).hexdigest()
    print('Check this request ID in Bench:', request_id(verifier), flush=True)
    print('https://' + HOST + '/bench/#project=' + project + '&view=agent&access=' + flags + '&challenge=' + challenge
          + ('&nickname=' + nickname if nickname else ''), flush=True)
    print(WAITING, flush=True)
    for _ in range(POLLS):
        time.sleep(PAUSE)
        status, config = post({'op': 'pair', 'verifier': verifier})
        if status in (401, 403):
            continue
        if status == 409:
            again = ' '.join("'" + part.replace("'", "'\\''") + "'" for part in (
                sys.executable, '-I', str(Path(__file__).resolve()), project, flags, *([nickname] if nickname else [])))
            status, config = confirm(verifier, again)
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
    path, found = place()
    require(str(path).isprintable() and (found is None or str(found).isprintable()))
    if not pinned():
        print(UNPINNED, file=sys.stderr, flush=True)
    kept, current = stored(project), present(found) if found else None
    if found is not None and version(stated(current) if current else None) is None:
        raise Failure(UNREADABLE.format(found))     # Before anything is sent or approved.
    data = release(kept, current, found, found == path) if kept else None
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
        data = release(config['token'], current, found, found == path)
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
