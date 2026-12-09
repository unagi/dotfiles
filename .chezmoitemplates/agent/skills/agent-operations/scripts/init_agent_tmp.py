#!/usr/bin/env python3
"""Safely initialize or verify workspace-local .agent-tmp/ per operations.md rules."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

EXCLUDE_ENTRY = '/.agent-tmp/'
SLUG_RE = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$')


def run_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ['git', *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding='utf-8',
    )


def init_agent_tmp(cwd: Path, task: str | None = None, check_only: bool = False) -> tuple[bool, str]:
    top = run_git(cwd, 'rev-parse', '--show-toplevel')
    if top.returncode != 0 or not top.stdout.strip():
        return False, 'Not inside a Git repository; do not initialize .agent-tmp automatically.'
    repo_root = Path(top.stdout.strip()).resolve()

    exclude_proc = run_git(repo_root, 'rev-parse', '--git-path', 'info/exclude')
    if exclude_proc.returncode != 0 or not exclude_proc.stdout.strip():
        return False, 'Unable to resolve Git info/exclude path.'
    exclude_path = Path(exclude_proc.stdout.strip())
    if not exclude_path.is_absolute():
        exclude_path = (repo_root / exclude_path).resolve()

    tmp_dir = repo_root / '.agent-tmp'
    if tmp_dir.is_symlink():
        return False, '.agent-tmp must not be a symlink.'
    if tmp_dir.exists() and not tmp_dir.is_dir():
        return False, '.agent-tmp exists and is not a directory.'

    tracked = run_git(repo_root, 'ls-files', '--', '.agent-tmp')
    if tracked.returncode != 0:
        return False, 'Unable to check Git tracked files for .agent-tmp.'
    if tracked.stdout.strip():
        return False, '.agent-tmp contains Git-tracked files; stop and confirm with user.'

    existing_lines = exclude_path.read_text(encoding='utf-8').splitlines() if exclude_path.is_file() else []
    has_entry = any(line.strip() == EXCLUDE_ENTRY for line in existing_lines)

    if check_only:
        ignored = run_git(repo_root, 'check-ignore', '-q', '.agent-tmp/')
        if not has_entry or ignored.returncode != 0:
            return False, '.agent-tmp is not excluded in Git info/exclude.'
        return True, '.agent-tmp'

    if not has_entry:
        exclude_path.parent.mkdir(parents=True, exist_ok=True)
        existing = exclude_path.read_text(encoding='utf-8') if exclude_path.is_file() else ''
        prefix = '' if (not existing or existing.endswith('\n')) else '\n'
        with exclude_path.open('a', encoding='utf-8', newline='\n') as fh:
            fh.write(f'{prefix}{EXCLUDE_ENTRY}\n')

    ignored = run_git(repo_root, 'check-ignore', '-q', '.agent-tmp/')
    if ignored.returncode != 0:
        return False, 'Git exclude verification failed for .agent-tmp.'

    tmp_dir.mkdir(exist_ok=True)
    status = run_git(repo_root, 'status', '--porcelain', '--', '.agent-tmp')
    if status.returncode != 0 or status.stdout.strip():
        return False, '.agent-tmp is not untracked/ignored cleanly.'

    rel_out = '.agent-tmp'
    if task is not None:
        if not SLUG_RE.match(task):
            return False, 'Invalid --task slug (use 1-64 chars of [a-zA-Z0-9._-]).'
        task_dir = tmp_dir / task
        if task_dir.is_symlink():
            return False, 'Task directory must not be a symlink.'
        task_dir.mkdir(exist_ok=True)
        rel_out = f'.agent-tmp/{task}'
    return True, rel_out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cwd', default='.', help='Directory inside the target Git repository')
    parser.add_argument('--task', default=None, help='Optional per-task subdirectory slug under .agent-tmp/')
    parser.add_argument('--check-only', action='store_true', help='Verify exclusion and safety without modifying files')
    args = parser.parse_args()

    ok, msg = init_agent_tmp(Path(args.cwd), task=args.task, check_only=args.check_only)
    if ok:
        print(msg)
        return 0
    print(f'ERROR: {msg}', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
