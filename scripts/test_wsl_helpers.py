#!/usr/bin/env python3
"""Unit tests for WSL helper scripts using mocked Windows interop binaries.

Uses only the Python standard library and never executes chezmoi.
"""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BIN_DIR = ROOT / 'dot_local' / 'bin'
WSL_HELPERS = ('wsl-open', 'open', 'xdg-open', 'pbcopy', 'pbpaste')


def make_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding='utf-8')
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class WslHelpersTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.staged_bin = self.tmp_path / 'local_bin'
        self.staged_bin.mkdir()
        for name in WSL_HELPERS:
            src = BIN_DIR / f'executable_{name}'
            dst = self.staged_bin / name
            shutil.copyfile(src, dst)
            dst.chmod(0o755)

        self.win_dir = self.tmp_path / 'Windows'
        self.win_sys32 = self.win_dir / 'System32'
        self.win_sys32.mkdir(parents=True)
        self.log_file = self.tmp_path / 'calls.jsonl'

        # Mock rundll32.exe
        make_executable(
            self.win_sys32 / 'rundll32.exe',
            f"""#!/usr/bin/env python3
import json, sys
with open({str(self.log_file)!r}, 'a', encoding='utf-8') as f:
    f.write(json.dumps({{'cmd': 'rundll32.exe', 'args': sys.argv[1:]}}) + '\\n')
""",
        )

        # Mock explorer.exe (intentionally exits 1 to mirror real Windows explorer.exe in WSL)
        make_executable(
            self.win_dir / 'explorer.exe',
            f"""#!/usr/bin/env python3
import json, sys
with open({str(self.log_file)!r}, 'a', encoding='utf-8') as f:
    f.write(json.dumps({{'cmd': 'explorer.exe', 'args': sys.argv[1:]}}) + '\\n')
sys.exit(1)
""",
        )

        # Mock wslpath
        self.mock_wslpath = self.tmp_path / 'wslpath'
        make_executable(
            self.mock_wslpath,
            """#!/usr/bin/env python3
import os, sys
assert sys.argv[1] == '-w', sys.argv
target = os.path.abspath(sys.argv[2])
print(r'\\\\wsl.localhost\\Ubuntu' + target.replace('/', '\\\\'))
""",
        )

        # Mock powershell.exe
        self.mock_pwsh = self.tmp_path / 'powershell.exe'
        make_executable(
            self.mock_pwsh,
            f"""#!/usr/bin/env python3
import json, os, sys
stdin_data = sys.stdin.read() if not sys.stdin.isatty() else ''
with open({str(self.log_file)!r}, 'a', encoding='utf-8') as f:
    f.write(json.dumps({{'cmd': 'powershell.exe', 'args': sys.argv[1:], 'stdin': stdin_data}}) + '\\n')
stdout_override = os.environ.get('MOCK_PWSH_STDOUT')
if stdout_override is not None:
    sys.stdout.write(stdout_override)
""",
        )

        self.wsl_env = os.environ.copy()
        self.wsl_env.update({
            'WSL_DISTRO_NAME': 'Ubuntu-26.04',
            'WSL_WIN_DIR': str(self.win_dir),
            'WSL_WIN_SYSTEM32': str(self.win_sys32),
            'WSL_WSLPATH': str(self.mock_wslpath),
            'WSL_POWERSHELL': str(self.mock_pwsh),
        })

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def read_calls(self) -> list[dict]:
        if not self.log_file.exists():
            return []
        return [
            json.loads(line)
            for line in self.log_file.read_text(encoding='utf-8').splitlines()
            if line.strip()
        ]

    def test_shell_scripts_have_valid_posix_syntax(self) -> None:
        for name in WSL_HELPERS:
            script = BIN_DIR / f'executable_{name}'
            self.assertTrue(script.is_file(), script)
            proc = subprocess.run(['sh', '-n', str(script)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, (script, proc.stderr))

    def test_wsl_open_url_preserves_query_ampersands(self) -> None:
        url = 'https://example.com/oauth?state=abc&scope=read%20write&prompt=consent'
        proc = subprocess.run(
            [str(self.staged_bin / 'wsl-open'), url],
            env=self.wsl_env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        calls = self.read_calls()
        self.assertEqual(
            calls,
            [{'cmd': 'rundll32.exe', 'args': ['url.dll,FileProtocolHandler', url]}],
        )

    def test_wsl_open_local_file_and_explorer_exit_1(self) -> None:
        sample = self.tmp_path / 'sample file.txt'
        sample.write_text('hello\n', encoding='utf-8')
        proc = subprocess.run(
            [str(self.staged_bin / 'wsl-open'), str(sample)],
            env=self.wsl_env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]['cmd'], 'explorer.exe')
        self.assertTrue(calls[0]['args'][0].endswith('sample file.txt'))

    def test_wsl_open_no_args_opens_current_dir(self) -> None:
        proc = subprocess.run(
            [str(self.staged_bin / 'wsl-open')],
            cwd=str(self.tmp_path),
            env=self.wsl_env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]['cmd'], 'explorer.exe')
        self.assertIn(self.tmp_path.name, calls[0]['args'][0])

    def test_wsl_open_missing_local_path_fails(self) -> None:
        missing = self.tmp_path / 'does-not-exist'
        proc = subprocess.run(
            [str(self.staged_bin / 'wsl-open'), str(missing)],
            env=self.wsl_env,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('no such file or directory', proc.stderr)
        self.assertEqual(self.read_calls(), [])

    def test_wsl_open_help(self) -> None:
        proc = subprocess.run(
            [str(self.staged_bin / 'wsl-open'), '--help'],
            env=self.wsl_env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('Usage: wsl-open', proc.stdout)

    def test_open_and_xdg_open_delegate_to_wsl_open(self) -> None:
        url = 'https://github.com/unagi/dotfiles'
        for wrapper in ('open', 'xdg-open'):
            proc = subprocess.run(
                [str(self.staged_bin / wrapper), url],
                env=self.wsl_env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, (wrapper, proc.stderr))
        calls = self.read_calls()
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0]['args'], ['url.dll,FileProtocolHandler', url])
        self.assertEqual(calls[1]['args'], ['url.dll,FileProtocolHandler', url])

    def test_pbcopy_passes_utf8_and_empty_input(self) -> None:
        payload = '日本語テスト 🎉\n2行目'
        for data in (payload, ''):
            proc = subprocess.run(
                [str(self.staged_bin / 'pbcopy')],
                input=data,
                env=self.wsl_env,
                capture_output=True,
                text=True,
                encoding='utf-8',
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0]['cmd'], 'powershell.exe')
        self.assertEqual(calls[0]['stdin'], payload)
        self.assertIn('Set-Clipboard', calls[0]['args'][-1])
        self.assertEqual(calls[1]['stdin'], '')

    def test_pbpaste_invokes_powershell_and_outputs_stdout(self) -> None:
        env = self.wsl_env.copy()
        env['MOCK_PWSH_STDOUT'] = 'クリップボード内容\nline2'
        proc = subprocess.run(
            [str(self.staged_bin / 'pbpaste')],
            env=env,
            capture_output=True,
            text=True,
            encoding='utf-8',
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, 'クリップボード内容\nline2')
        calls = self.read_calls()
        self.assertEqual(len(calls), 1)
        self.assertIn('Get-Clipboard -Raw', calls[0]['args'][-1])

    def test_non_wsl_environment_fails_safely(self) -> None:
        if Path('/proc/sys/fs/binfmt_misc/WSLInterop').exists():
            self.skipTest('Running on an actual WSL kernel with WSLInterop present')
        non_wsl_env = {
            k: v for k, v in os.environ.items()
            if k not in ('WSL_INTEROP', 'WSL_DISTRO_NAME')
        }
        for cmd in ('wsl-open', 'pbcopy', 'pbpaste'):
            proc = subprocess.run(
                [str(self.staged_bin / cmd)],
                input='',
                env=non_wsl_env,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc.returncode, 0, cmd)
            self.assertIn('WSL', proc.stderr, cmd)

    def test_chezmoiignore_guards_wsl_helpers(self) -> None:
        ignore_text = (ROOT / '.chezmoiignore').read_text(encoding='utf-8')
        self.assertIn('hasKey .chezmoi "kernel"', ignore_text)
        for name in WSL_HELPERS:
            self.assertIn(f'.local/bin/{name}', ignore_text)


if __name__ == '__main__':
    unittest.main()
