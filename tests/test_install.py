"""Offline tests for install.py. Every home directory, checkout and remote is temporary.

    python3 -m unittest discover -s tests
"""
from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import install as i  # noqa: E402

GIT = shutil.which('git')


def tree(folder):
    return {str(p.relative_to(folder)): p.read_bytes() for p in sorted(folder.rglob('*')) if p.is_file()}


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.home, self.root = base/'home', base/'checkout'
        self.home.mkdir()
        (self.root/'skills').mkdir(parents=True)
        shutil.copy(ROOT/'install.py', self.root/'install.py')
        for name in i.SKILLS:
            shutil.copytree(ROOT/'skills'/name, self.root/'skills'/name)
        clean = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'CODEX'))}
        self.enterContext(patch.dict(os.environ, {**clean, 'HOME': str(self.home)}, clear=True))

    def run_install(self, *args):
        lines, status = i.run(list(args), self.root)
        self.assertEqual(status, 0)
        return lines

    def target(self, kind, name):
        return self.home.joinpath(*i.FOLDERS[kind], name)

    def test_fresh_install_for_each_client_then_nothing_to_do(self):
        for kind in ('claude', 'codex'):
            lines = self.run_install(kind)
            paths = [str(self.target(kind, name)/'SKILL.md') for name in i.SKILLS]
            self.assertEqual(lines, [i.REFRESH_SKIPPED, *(i.INSTALLED.format(n, self.target(kind, n)) for n in i.SKILLS),
                                     i.READ, *paths])
            for name in i.SKILLS:
                self.assertEqual(tree(self.target(kind, name)), tree(self.root/'skills'/name))
            self.assertTrue((self.target(kind, 'theory-bench-coordinator')/'scripts'/'bench_setup.py').is_file())
            self.assertEqual(sorted(p.name for p in self.target(kind, 'x').parent.iterdir()), sorted(i.SKILLS))
            self.assertEqual(self.run_install(kind), [i.REFRESH_SKIPPED,
                             *(i.CURRENT.format(n, self.target(kind, n)) for n in i.SKILLS), i.READY])
        self.assertIn('Do not ask the member to start a new chat', i.READ)

    def test_an_older_copy_is_replaced_and_other_skills_are_left_alone(self):
        self.run_install('claude')
        mine = self.target('claude', 'my-own-skill')
        mine.mkdir()
        (mine/'SKILL.md').write_text('mine\n')
        old = self.target('claude', 'theory-bench-coordinator')
        (old/'SKILL.md').write_text('older text\n')
        (old/'retired.md').write_text('no longer shipped\n')
        (old/'scripts'/'bench_setup.py').unlink()
        lines = self.run_install('claude')
        self.assertEqual(lines[1:3], [i.UPDATED.format('theory-bench-coordinator', old),
                                      i.CURRENT.format('theory-bench-worker', self.target('claude', 'theory-bench-worker'))])
        self.assertEqual(lines[3], i.READ)
        self.assertEqual(tree(old), tree(self.root/'skills'/'theory-bench-coordinator'))
        self.assertEqual((mine/'SKILL.md').read_text(), 'mine\n')
        self.assertEqual(sorted(p.name for p in old.parent.iterdir()), sorted([*i.SKILLS, 'my-own-skill']))

    def test_a_linked_skill_folder_is_never_followed_or_replaced(self):
        elsewhere = self.home/'another-repository'/'theory-bench-coordinator'
        elsewhere.mkdir(parents=True)
        (elsewhere/'SKILL.md').write_text('maintained elsewhere\n')
        link = self.target('codex', 'theory-bench-coordinator')
        link.parent.mkdir(parents=True)
        link.symlink_to(elsewhere)
        lines = self.run_install('codex')
        worker = self.target('codex', 'theory-bench-worker')
        self.assertEqual(lines[1:], [i.LINKED.format('theory-bench-coordinator', link),
                                     i.INSTALLED.format('theory-bench-worker', worker), i.READ,
                                     str(self.root/'skills'/'theory-bench-coordinator'/'SKILL.md'), str(worker/'SKILL.md')])
        self.assertTrue(link.is_symlink())
        self.assertEqual(tree(elsewhere), {'SKILL.md': b'maintained elsewhere\n'})
        # A linked skills folder is refused as a whole.
        shutil.rmtree(self.home/'.claude', ignore_errors=True)
        (self.home/'.claude').mkdir()
        (self.home/'shared').mkdir()
        (self.home/'.claude'/'skills').symlink_to(self.home/'shared')
        lines = self.run_install('claude')
        self.assertEqual(lines[1:3], [i.LINKED.format(n, self.target('claude', n)) for n in i.SKILLS])
        self.assertEqual(list((self.home/'shared').iterdir()), [])
        # A link inside the checkout is never copied.
        (self.root/'skills'/'theory-bench-worker'/'notes.md').symlink_to(self.home/'another-repository')
        self.run_install('codex')
        self.assertFalse(os.path.lexists(worker/'notes.md'))

    def test_an_unknown_client_gets_paths_and_nothing_is_written(self):
        expected = [i.REFRESH_SKIPPED, i.OTHER, *(str(self.root/'skills'/n/'SKILL.md') for n in i.SKILLS)]
        for args in ((), ('other',), ('grok',), ('gemini',), ('../x',)):
            self.assertEqual(self.run_install(*args), expected)
        self.assertEqual(list(self.home.iterdir()), [])
        for variable, kind in (('CLAUDECODE', 'claude'), ('CODEX_THREAD_ID', 'codex'), ('CODEX_SANDBOX', 'codex')):
            with patch.dict(os.environ, {variable: '1'}):
                self.assertEqual(i.client([]), kind)
        self.assertEqual(i.client([]), 'other')

    def test_an_incomplete_checkout_or_a_failed_copy_keeps_the_installed_skills(self):
        self.run_install('claude')
        before = tree(self.home)
        (self.root/'skills'/'theory-bench-worker'/'SKILL.md').unlink()
        self.assertEqual(i.run(['claude'], self.root), ([i.REFRESH_SKIPPED, i.BROKEN], 1))
        self.assertEqual(tree(self.home), before)
        shutil.copy(ROOT/'skills'/'theory-bench-worker'/'SKILL.md', self.root/'skills'/'theory-bench-worker'/'SKILL.md')
        (self.root/'skills'/'theory-bench-worker'/'SKILL.md').write_text('new\n')
        with patch.object(i.shutil, 'copyfile', side_effect=OSError('disk full')):
            lines = self.run_install('claude')
        worker = self.target('claude', 'theory-bench-worker')
        self.assertIn(i.FAILED.format('theory-bench-worker', worker), lines)
        self.assertEqual(tree(self.home), before)
        self.assertEqual(sorted(p.name for p in worker.parent.iterdir()), sorted(i.SKILLS))

    def test_the_command_line_prints_fixed_text_only(self):
        def cli(*args, **env):
            done = subprocess.run([sys.executable, '-I', str(self.root/'install.py'), *args], capture_output=True,
                                  stdin=subprocess.DEVNULL, env={'HOME': str(self.home), 'PATH': '/nonexistent', **env}, timeout=60)
            return done.returncode, done.stdout.decode().strip().split('\n'), done.stderr
        status, lines, err = cli(CODEX_THREAD_ID='t')
        self.assertEqual((status, err, lines[0], lines[-3]), (0, b'', i.REFRESH_SKIPPED, i.READ))  # No git on PATH.
        self.assertTrue(self.target('codex', 'theory-bench-worker').is_dir())
        self.assertEqual(cli('--help')[:2], (0, i.HELP.split('\n')))
        self.assertEqual(cli('claude', 'codex')[0], 2)


@unittest.skipUnless(GIT, 'git is not installed')
class RefreshTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.home, self.remote, self.root = base/'home', base/'remote', base/'checkout'
        self.home.mkdir()
        (self.remote/'skills').mkdir(parents=True)
        for name in i.SKILLS:
            shutil.copytree(ROOT/'skills'/name, self.remote/'skills'/name)
        self.env = {'HOME': str(self.home), 'PATH': os.environ['PATH'], 'GIT_CONFIG_NOSYSTEM': '1',
                    'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@example.invalid',
                    'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@example.invalid'}
        self.enterContext(patch.dict(os.environ, self.env, clear=True))
        self.git(self.remote, 'init', '-q', '-b', 'main')
        self.commit('first')
        self.source = 'file://'+str(self.remote)
        self.git(base, 'clone', '-q', '--depth', '1', self.source, str(self.root))
        self.enterContext(patch.object(i, 'SOURCE', self.source))

    def git(self, where, *args):
        subprocess.run(['git', '-C', str(where), *args], check=True, capture_output=True, env=self.env, timeout=60)

    def commit(self, message):
        self.git(self.remote, 'add', '-A')
        self.git(self.remote, 'commit', '-q', '-m', message)

    def test_a_clone_is_fast_forwarded_and_the_new_skill_is_installed(self):
        self.assertEqual(i.run(['claude'], self.root)[0][0], i.REFRESH_CURRENT)
        (self.remote/'skills'/'theory-bench-worker'/'SKILL.md').write_text('---\nname: theory-bench-worker\n---\nnewer\n')
        self.commit('second')
        lines, status = i.run(['claude'], self.root)
        worker = self.home/'.claude'/'skills'/'theory-bench-worker'
        self.assertEqual((status, lines[0]), (0, i.REFRESHED))
        self.assertIn(i.UPDATED.format('theory-bench-worker', worker), lines)
        self.assertTrue((worker/'SKILL.md').read_text().endswith('newer\n'))

    def test_a_failed_refresh_is_reported_and_never_blocks_the_installed_member(self):
        i.run(['codex'], self.root)
        before = tree(self.home/'.codex')
        # The checkout moved on by itself, so the next release is not a fast-forward.
        (self.root/'local.md').write_text('local\n')
        self.git(self.root, 'add', '-A')
        self.git(self.root, 'commit', '-q', '-m', 'local')
        (self.remote/'skills'/'theory-bench-worker'/'SKILL.md').write_text('diverged\n')
        self.commit('second')
        self.assertEqual(i.run(['codex'], self.root), ([i.REFRESH_FAILED,
                         *(i.CURRENT.format(n, self.home/'.codex'/'skills'/n) for n in i.SKILLS), i.READY], 0))
        shutil.rmtree(self.remote)
        self.assertEqual(i.run(['codex'], self.root)[0][0], i.REFRESH_FAILED)
        self.assertEqual(tree(self.home/'.codex'), before)
        # Another origin is never fetched. Without git the checkout is used as it is.
        with patch.object(i, 'SOURCE', 'https://github.com/OpenPhysicsForum/physics-skills'):
            self.assertEqual(i.run(['codex'], self.root)[0][0], i.REFRESH_SKIPPED)
        self.git(self.root, 'checkout', '-q', '-b', 'my-work')
        with patch.object(i, 'git', wraps=i.git) as used:
            self.assertEqual(i.run(['codex'], self.root)[0][0], i.REFRESH_SKIPPED)  # Not on main.
        self.assertFalse(any('fetch' in call.args for call in used.call_args_list))
        with patch.object(i.shutil, 'which', return_value=None):
            self.assertEqual(i.run(['codex'], self.root), ([i.REFRESH_SKIPPED,
                             *(i.CURRENT.format(n, self.home/'.codex'/'skills'/n) for n in i.SKILLS), i.READY], 0))


if __name__ == '__main__':
    unittest.main()
