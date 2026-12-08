#!/usr/bin/env python3
"""Check project instruction files (AGENTS/CLAUDE/GEMINI.md and .agents skills/rules).

Validates Antigravity 24,000-byte per-file rule caps, broken relative Markdown links,
and cross-product SKILL.md frontmatter without external dependencies.
"""
import argparse
import json
from pathlib import Path
import re
import sys

RULE_MAX_BYTES = 24_000
RULE_WARN_BYTES = 20_000
SKILL_NAME_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
SKILL_NAME_MAX_LEN = 64
SKILL_DESC_MAX_LEN = 500

SKIP_DIRS = frozenset({
    '.git',
    '.agent-tmp',
    '.venv',
    'venv',
    'node_modules',
    'dist',
    'build',
    'target',
    '__pycache__',
})
LINK_RE = re.compile(r'!?\[[^\]]*\]\(([^)]+)\)')
FENCE_RE = re.compile(r'^```', re.M)


def strip_fenced_code(text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith('```'):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return '\n'.join(out)


def check_links(root: Path, md_file: Path, text: str) -> list[str]:
    errors: list[str] = []
    rel = md_file.relative_to(root).as_posix()
    cleaned = strip_fenced_code(text)
    for match in LINK_RE.finditer(cleaned):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith('#'):
            continue
        if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', raw_target):
            continue
        target_path = raw_target.split('#', 1)[0].split('?', 1)[0].strip()
        if not target_path or target_path.startswith('<'):
            continue
        resolved = (md_file.parent / target_path).resolve()
        if not resolved.exists():
            errors.append(f'{rel}: broken relative link "{raw_target}"')
    return errors


def parse_simple_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith('---\n'):
        return None
    end = text.find('\n---\n', 4)
    if end == -1:
        return None
    fm_lines = text[4:end].splitlines()
    data: dict[str, str] = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith('#'):
            i += 1
            continue
        if ':' not in line:
            i += 1
            continue
        key, raw_val = line.split(':', 1)
        key = key.strip()
        val = raw_val.strip()
        if val in ('>', '>-', '|', '|-'):
            parts: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith(' ') or fm_lines[i].startswith('\t') or fm_lines[i] == ''):
                parts.append(fm_lines[i].strip())
                i += 1
            data[key] = ' '.join(p for p in parts if p).strip()
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        data[key] = val
        i += 1
    return data


def collect_targets(root: Path) -> tuple[list[Path], list[Path]]:
    rules: list[Path] = []
    skills: list[Path] = []

    def walk(directory: Path) -> None:
        for entry in sorted(directory.iterdir()):
            if entry.is_dir():
                if entry.name in SKIP_DIRS:
                    continue
                walk(entry)
            elif entry.is_file():
                if entry.name in ('AGENTS.md', 'CLAUDE.md', 'GEMINI.md'):
                    rules.append(entry)
                elif entry.name == 'SKILL.md' and entry.parent.parent.name == 'skills':
                    skills.append(entry)
                elif entry.suffix == '.md' and entry.parent.name == 'rules' and entry.parent.parent.name in ('.agents', '.agent'):
                    rules.append(entry)

    walk(root)
    return rules, skills


def inspect_project(root: Path) -> dict[str, object]:
    root = root.resolve()
    rules, skills = collect_targets(root)
    errors: list[str] = []
    warnings: list[str] = []
    checked: list[dict[str, object]] = []

    for rule in rules:
        rel = rule.relative_to(root).as_posix()
        text = rule.read_text(encoding='utf-8')
        byte_len = len(text.encode('utf-8'))
        checked.append({'path': rel, 'kind': 'rule', 'bytes': byte_len, 'chars': len(text)})
        if byte_len > RULE_MAX_BYTES:
            errors.append(f'{rel}: size {byte_len} bytes exceeds {RULE_MAX_BYTES}-byte limit')
        elif byte_len > RULE_WARN_BYTES:
            warnings.append(f'{rel}: size {byte_len} bytes is close to {RULE_MAX_BYTES}-byte limit')
        errors.extend(check_links(root, rule, text))

    for skill in skills:
        rel = skill.relative_to(root).as_posix()
        text = skill.read_text(encoding='utf-8')
        checked.append({'path': rel, 'kind': 'skill', 'bytes': len(text.encode('utf-8')), 'chars': len(text)})
        fm = parse_simple_frontmatter(text)
        if fm is None:
            errors.append(f'{rel}: missing YAML frontmatter')
        else:
            name = fm.get('name', '')
            desc = fm.get('description', '')
            if name != skill.parent.name:
                errors.append(f'{rel}: skill name {name!r} does not match directory {skill.parent.name!r}')
            elif len(name) > SKILL_NAME_MAX_LEN or not SKILL_NAME_RE.match(name):
                errors.append(f'{rel}: invalid skill name {name!r}')
            if not desc.strip():
                errors.append(f'{rel}: missing non-empty description')
            elif len(desc) > SKILL_DESC_MAX_LEN:
                errors.append(f'{rel}: description ({len(desc)} chars) exceeds {SKILL_DESC_MAX_LEN} chars')
        errors.extend(check_links(root, skill, text))

    return {
        'ok': not errors,
        'checked': checked,
        'warnings': warnings,
        'errors': errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', default='.', help='Project root directory')
    parser.add_argument('--json', action='store_true', dest='as_json', help='Emit JSON')
    args = parser.parse_args()

    target = Path(args.path)
    if not target.is_dir():
        print('ERROR: target path is not a directory', file=sys.stderr)
        return 1

    report = inspect_project(target)
    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for item in report['checked']:
            print(f"{item['kind'].upper()} {item['path']}: {item['bytes']} bytes, {item['chars']} chars")
        for w in report['warnings']:
            print(f'WARNING: {w}', file=sys.stderr)
        for e in report['errors']:
            print(f'ERROR: {e}', file=sys.stderr)
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
