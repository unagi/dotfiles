#!/usr/bin/env python3
"""Inspect workspace development environment definitions without leaking host paths."""
import argparse
import json
from pathlib import Path
import sys


def detect(root: Path) -> dict[str, object]:
    root = root.resolve()
    result: dict[str, object] = {
        'instructions': [],
        'devcontainer': [],
        'node': {},
        'python': [],
        'java': [],
        'task_runners': [],
        'ci_workflows': [],
        'recommended_priority': [],
    }

    for name in ('AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'README.md'):
        if (root / name).is_file():
            result['instructions'].append(name)

    for rel in ('.devcontainer/devcontainer.json', 'devcontainer.json'):
        if (root / rel).is_file():
            result['devcontainer'].append(rel)

    pkg = root / 'package.json'
    version_files = [
        rel for rel in ('mise.toml', '.mise.toml', '.tool-versions', '.node-version')
        if (root / rel).is_file()
    ]
    if pkg.is_file():
        node_info: dict[str, object] = {'manifest': 'package.json'}
        if version_files:
            node_info['version_files'] = version_files
        try:
            data = json.loads(pkg.read_text(encoding='utf-8'))
            if isinstance(data, dict):
                if 'engines' in data:
                    node_info['engines'] = data['engines']
                if 'packageManager' in data:
                    node_info['packageManager'] = data['packageManager']
                scripts = data.get('scripts')
                if isinstance(scripts, dict):
                    node_info['scripts'] = sorted(str(k) for k in scripts.keys())
        except (OSError, json.JSONDecodeError):
            node_info['parse_error'] = True
        result['node'] = node_info

    for rel in ('pyproject.toml', 'uv.lock', '.python-version', 'requirements.txt'):
        if (root / rel).is_file():
            result['python'].append(rel)

    for rel in ('.sdkmanrc', 'pom.xml', 'build.gradle', 'build.gradle.kts', 'gradlew', 'mvnw'):
        if (root / rel).is_file():
            result['java'].append(rel)

    for rel in ('Makefile', 'Justfile', 'Taskfile.yml'):
        if (root / rel).is_file():
            result['task_runners'].append(rel)

    wf_dir = root / '.github' / 'workflows'
    if wf_dir.is_dir():
        result['ci_workflows'] = sorted(
            p.relative_to(root).as_posix()
            for p in wf_dir.iterdir()
            if p.is_file() and p.suffix in ('.yml', '.yaml')
        )

    priority: list[str] = []
    if result['devcontainer']:
        priority.append('devcontainer')
    if result['node']:
        priority.append('mise (mise exec -- ...)')
    if result['python']:
        priority.append('uv (uv run ...)')
    if result['java']:
        priority.append('SDKMAN! (sdk env / sdk use java ...)')
    result['recommended_priority'] = priority
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', default='.', help='Workspace root directory')
    parser.add_argument('--json', action='store_true', dest='as_json', help='Emit JSON')
    args = parser.parse_args()

    root = Path(args.path)
    if not root.is_dir():
        print('Error: target path is not a directory', file=sys.stderr)
        return 1

    info = detect(root)
    if args.as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        for key in ('instructions', 'devcontainer', 'python', 'java', 'task_runners', 'ci_workflows', 'recommended_priority'):
            val = info[key]
            if val:
                print(f'{key}: {", ".join(val)}')
        if info['node']:
            print('node: ' + json.dumps(info['node'], ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
