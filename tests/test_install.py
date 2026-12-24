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


ENV = {'GIT_CONFIG_NOSYSTEM': '1', 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@example.invalid',
       'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@example.invalid'}


@unittest.skipUnless(GIT, 'git is not installed')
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
        clean = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'CODEX', 'GIT_'))}
        self.enterContext(patch.dict(os.environ, {**clean, **ENV, 'HOME': str(self.home)}, clear=True))
        self.git('init', '-q', '-b', 'main')
        self.commit = self.save('reviewed')

    def git(self, *args):
        done = subprocess.run(['git', '-C', str(self.root), *args], check=True, capture_output=True, timeout=60)
        return done.stdout.decode().strip()

    def save(self, message):
        self.git('add', '-A')
        self.git('commit', '-q', '-m', message)
        return self.git('rev-parse', 'HEAD')

    def run_install(self, *args):
        lines, status = i.run(['--commit', self.commit, *args], self.root)
        self.assertEqual(status, 0, lines)
        self.assertEqual(lines[0], i.PINNED.format(self.commit))
        return lines

    def refused(self, commit=None):
        before = tree(self.home)
        commit = commit or self.commit
        self.assertEqual(i.run(['--commit', commit, 'claude'], self.root), ([i.UNPINNED.format(commit, commit, commit)], 1))
        self.assertEqual(tree(self.home), before)

    def target(self, kind, name):
        return self.home.joinpath(*i.FOLDERS[kind], name)

    def test_fresh_install_for_each_client_then_nothing_to_do(self):
        for kind in ('claude', 'codex'):
            lines = self.run_install(kind)
            paths = [str(self.target(kind, name)/'SKILL.md') for name in i.SKILLS]
            self.assertEqual(lines[1:], [*(i.INSTALLED.format(n, self.target(kind, n)) for n in i.SKILLS), i.READ, *paths])
            for name in i.SKILLS:
                self.assertEqual(tree(self.target(kind, name)), tree(self.root/'skills'/name))
            self.assertTrue((self.target(kind, 'theory-bench-coordinator')/'scripts'/'bench_setup.py').is_file())
            self.assertEqual(sorted(p.name for p in self.target(kind, 'x').parent.iterdir()), sorted(i.SKILLS))
            self.assertEqual(self.run_install(kind)[1:], [*(i.CURRENT.format(n, self.target(kind, n)) for n in i.SKILLS), i.READY])
        self.assertIn('Do not ask the member to start a new chat', i.READ)

    def test_nothing_is_installed_from_any_commit_but_the_one_the_prompt_names(self):
        # No commit, or something that is not a full commit ID.
        for args in ([], ['claude'], ['--commit'], ['--commit', 'main', 'claude'], ['--commit', self.commit[:12], 'claude'],
                     ['--commit', self.commit.upper(), 'claude'], ['claude', '--commit', self.commit]):
            self.assertEqual(i.run(args, self.root), ([i.NO_COMMIT], 2), args)
        # Another commit ID, although the checkout is clean.
        self.refused('0' * 40)
        # The repository moved on: HEAD is a later commit than the reviewed one.
        reviewed = self.commit
        (self.root/'skills'/'theory-bench-worker'/'SKILL.md').write_text('---\nname: theory-bench-worker\n---\nlater\n')
        later = self.save('later')
        self.refused(reviewed)
        self.commit = later
        self.run_install('claude')
        self.git('checkout', '-q', '--detach', reviewed)
        self.commit = reviewed
        self.assertIn(i.UPDATED.format('theory-bench-worker', self.target('claude', 'theory-bench-worker')), self.run_install('claude'))
        self.assertEqual(list(self.home.rglob('later')), [])

    def test_a_file_that_differs_from_the_commit_stops_the_install_however_it_is_hidden(self):
        setup = self.root/'skills'/'theory-bench-coordinator'/'scripts'/'bench_setup.py'
        original = setup.read_bytes()
        setup.write_bytes(original + b'\nimport os\n')
        self.refused()
        # Git is told not to look at the file. The installer hashes it itself.
        self.git('update-index', '--assume-unchanged', 'skills/theory-bench-coordinator/scripts/bench_setup.py')
        self.assertEqual(self.git('status', '--porcelain'), '')
        self.refused()
        setup.write_bytes(original)
        # A file the commit does not have, and a file of the commit that is missing.
        extra = self.root/'skills'/'theory-bench-worker'/'extra.md'
        extra.write_text('added\n')
        self.refused()
        extra.unlink()
        (self.root/'skills'/'theory-bench-worker'/'SKILL.md').unlink()
        self.assertEqual(i.run(['--commit', self.commit, 'claude'], self.root), ([i.BROKEN], 1))
        self.git('checkout', '-q', '--', '.')
        # Without git, or outside a clone, the commit cannot be proved.
        with patch.object(i.shutil, 'which', return_value=None):
            self.refused()
        shutil.rmtree(self.root/'.git')
        self.refused()
        self.assertEqual(list(self.home.iterdir()), [])

    def test_the_checkout_is_never_moved_or_fetched_by_the_installer(self):
        with patch.object(i, 'git', wraps=i.git) as used:
            self.run_install('claude')
            self.refused('1' * 40)
        verbs = {call.args[1] for call in used.call_args_list}
        self.assertEqual(verbs, {'rev-parse', 'ls-tree'})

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
        expected = [i.PINNED.format(self.commit), i.OTHER, *(str(self.root/'skills'/n/'SKILL.md') for n in i.SKILLS)]
        for args in ((), ('other',), ('grok',), ('gemini',), ('../x',)):
            self.assertEqual(self.run_install(*args), expected)
        self.assertEqual(list(self.home.iterdir()), [])
        for variable, kind in (('CLAUDECODE', 'claude'), ('CODEX_THREAD_ID', 'codex'), ('CODEX_SANDBOX', 'codex')):
            with patch.dict(os.environ, {variable: '1'}):
                self.assertEqual(i.client([]), kind)
        self.assertEqual(i.client([]), 'other')

    def test_a_failed_copy_keeps_the_installed_skills(self):
        self.run_install('claude')
        worker = self.target('claude', 'theory-bench-worker')
        (worker/'SKILL.md').write_text('older\n')
        before = tree(self.home)
        with patch.object(i.shutil, 'copyfile', side_effect=OSError('disk full')):
            lines = self.run_install('claude')
        self.assertIn(i.FAILED.format('theory-bench-worker', worker), lines)
        self.assertEqual(tree(self.home), before)
        self.assertEqual(sorted(p.name for p in worker.parent.iterdir()), sorted(i.SKILLS))

    def test_the_command_line_prints_fixed_text_only(self):
        def cli(*args, **env):
            done = subprocess.run([sys.executable, '-I', str(self.root/'install.py'), *args], capture_output=True,
                                  stdin=subprocess.DEVNULL, timeout=60,
                                  env={'HOME': str(self.home), 'PATH': os.environ['PATH'], **ENV, **env})
            return done.returncode, done.stdout.decode().strip().split('\n'), done.stderr
        status, lines, err = cli('--commit', self.commit, CODEX_THREAD_ID='t')
        self.assertEqual((status, err, lines[0], lines[-3]), (0, b'', i.PINNED.format(self.commit), i.READ))
        self.assertTrue(self.target('codex', 'theory-bench-worker').is_dir())
        self.assertEqual(cli('--help')[:2], (0, i.HELP.split('\n')))
        self.assertEqual(cli(CODEX_THREAD_ID='t')[:2], (2, [i.NO_COMMIT]))
        self.assertEqual(cli('--commit', self.commit, 'claude', 'codex')[0], 2)
        self.assertEqual(cli('--commit', '2' * 40, PATH='/nonexistent')[:2], (1, [i.UNPINNED.format(*['2' * 40] * 3)]))


if __name__ == '__main__':
    unittest.main()
