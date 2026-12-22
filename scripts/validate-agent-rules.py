#!/usr/bin/env python3
"""Validate Antigravity rule limits, deduplication, and cross-product skill/agent schemas.

Uses only the Python standard library and never executes chezmoi.
"""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
INCLUDE_RE = re.compile(r'{{\s*include "([^"]+)"\s*}}')

# Antigravity official per-file rule cap: 24,000 bytes (UTF-8) after include expansion.
ANTIGRAVITY_RULE_MAX_BYTES = 24_000
ANTIGRAVITY_RULE_WARN_BYTES = 20_000

# Conservative static budget for Antigravity's 20,000-token aggregate always-on rules cap.
ANTIGRAVITY_AGGREGATE_MAX_BYTES = 36_000
ANTIGRAVITY_AGGREGATE_MAX_CHARS = 15_000

VALID_RULE_TRIGGERS = frozenset({'always_on', 'model_decision', 'glob', 'manual'})

# Cross-product Agent Skills limits (strictest across Antigravity, Codex, Claude Code).
SKILL_NAME_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
SKILL_NAME_MAX_LEN = 64
SKILL_DESC_MAX_LEN = 500
GITHUB_REPO_RE = re.compile(r'^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$')
COMMIT_SHA_RE = re.compile(r'^[0-9a-f]{40}$')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
EXTERNAL_SKILL_TARGETS = frozenset({'codex', 'claude', 'antigravity'})

ANTIGRAVITY_BUILTIN_AGENTS = frozenset({
    'self',
    'research',
    'browser',
    'image-generator',
    'deepagent',
    'review-agent',
})
ANTIGRAVITY_ALLOWED_TOOLS = frozenset({
    'read_file',
    'edit_file',
    'write_file',
    'run_command',
    'manage_task',
    'search_web',
})
PLUGIN_JSON_ALLOWED_KEYS = frozenset({
    'name',
    'displayName',
    'version',
    'description',
    'logo',
    'suggestedPrompts',
    'author',
    'homepage',
    'repository',
    'disabled',
})


def read_repo_text(root: Path, rel_path: str) -> str:
    path = (root / rel_path).resolve()
    if Path(rel_path).is_absolute() or not path.is_relative_to(root.resolve()):
        raise ValueError(f'Path outside repository: {rel_path}')
    return path.read_text(encoding='utf-8')


def expand_template(root: Path, rel_path: str, stack: tuple[str, ...] = ()) -> tuple[str, list[str]]:
    if rel_path in stack:
        raise ValueError('Include cycle: ' + ' -> '.join(stack + (rel_path,)))
    raw = read_repo_text(root, rel_path)
    out: list[str] = []
    includes: list[str] = []
    pos = 0
    for match in INCLUDE_RE.finditer(raw):
        chunk = raw[pos:match.start()]
        if '{{' in chunk or '}}' in chunk:
            raise ValueError(f'Unsupported template expression in {rel_path}')
        out.append(chunk)
        ref = match.group(1)
        includes.append(ref)
        expanded, nested_includes = expand_template(root, ref, stack + (rel_path,))
        out.append(expanded)
        includes.extend(nested_includes)
        pos = match.end()
    tail = raw[pos:]
    if '{{' in tail or '}}' in tail:
        raise ValueError(f'Unsupported template expression in {rel_path}')
    out.append(tail)
    return ''.join(out), includes


def parse_frontmatter(text: str, label: str) -> tuple[dict[str, object] | None, str]:
    """Parse a restricted YAML frontmatter block without external dependencies."""
    if not text.startswith('---\n'):
        return None, text
    end = text.find('\n---\n', 4)
    if end == -1:
        if text.endswith('\n---'):
            fm_text = text[4:-4]
            body = ''
        else:
            raise ValueError(f'Unclosed YAML frontmatter in {label}')
    else:
        fm_text = text[4:end]
        body = text[end + 5:]

    lines = fm_text.splitlines()
    data: dict[str, object] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            i += 1
            continue
        if line.startswith(' ') or line.startswith('\t'):
            raise ValueError(f'Unexpected indentation in frontmatter of {label}: {line!r}')
        if ':' not in line:
            raise ValueError(f'Invalid frontmatter line in {label}: {line!r}')
        key, raw_val = line.split(':', 1)
        key = key.strip()
        val = raw_val.strip()
        if not key:
            raise ValueError(f'Empty frontmatter key in {label}')

        if val in ('>', '>-', '|', '|-'):
            block_lines: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(' ') or lines[i].startswith('\t') or lines[i] == ''):
                block_lines.append(lines[i].strip())
                i += 1
            if val.startswith('>'):
                data[key] = ' '.join(part for part in block_lines if part).strip()
            else:
                data[key] = '\n'.join(block_lines).strip()
            continue

        if val == '':
            items: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(' ') or lines[i].startswith('\t') or lines[i].strip() == ''):
                s = lines[i].strip()
                if not s or s.startswith('#'):
                    i += 1
                    continue
                if not s.startswith('- '):
                    raise ValueError(f'Unsupported nested frontmatter structure in {label}: {lines[i]!r}')
                items.append(_unquote(s[2:].strip()))
                i += 1
            data[key] = items
            continue

        if val.startswith('[') and val.endswith(']'):
            inner = val[1:-1].strip()
            data[key] = [_unquote(item.strip()) for item in inner.split(',') if item.strip()] if inner else []
        elif val in ('true', 'false'):
            data[key] = (val == 'true')
        else:
            data[key] = _unquote(val)
        i += 1

    return data, body


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
        return value[1:-1]
    return value


def collect_antigravity_rule_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for base_name in ('private_dot_gemini', 'dot_gemini'):
        base = root / base_name
        if not base.is_dir():
            continue
        direct_candidates = [
            base / 'GEMINI.md',
            base / 'GEMINI.md.tmpl',
            base / 'AGENTS.md',
            base / 'AGENTS.md.tmpl',
            base / 'config' / 'AGENTS.md',
            base / 'config' / 'AGENTS.md.tmpl',
            base / 'config' / 'GEMINI.md',
            base / 'config' / 'GEMINI.md.tmpl',
        ]
        for candidate in direct_candidates:
            if candidate.is_file():
                found.append(candidate)
        for pattern in (
            'config/rules/*.md',
            'config/rules/*.md.tmpl',
            'config/plugins/*/rules/*.md',
            'config/plugins/*/rules/*.md.tmpl',
        ):
            found.extend(sorted(p for p in base.glob(pattern) if p.is_file()))
    return sorted(set(found))


def validate_antigravity_rules(root: Path) -> tuple[list[str], list[str], list[dict[str, object]]]:
    errors: list[str] = []
    warnings: list[str] = []
    stats: list[dict[str, object]] = []

    always_on_bytes = 0
    always_on_chars = 0
    include_owners: dict[str, list[str]] = {}

    for path in collect_antigravity_rule_files(root):
        rel = path.relative_to(root).as_posix()
        try:
            expanded, includes = expand_template(root, rel)
            fm, _ = parse_frontmatter(expanded, rel)
        except (OSError, ValueError) as exc:
            errors.append(f'{rel}: {exc}')
            continue

        byte_len = len(expanded.encode('utf-8'))
        char_len = len(expanded)
        trigger = 'always_on'
        if fm and 'trigger' in fm:
            raw_trigger = fm['trigger']
            if not isinstance(raw_trigger, str) or raw_trigger not in VALID_RULE_TRIGGERS:
                errors.append(f'{rel}: unsupported rule trigger {raw_trigger!r}')
                continue
            trigger = raw_trigger

        stats.append({
            'path': rel,
            'trigger': trigger,
            'bytes': byte_len,
            'chars': char_len,
        })

        if byte_len > ANTIGRAVITY_RULE_MAX_BYTES:
            errors.append(
                f'{rel}: expanded rule size {byte_len} bytes exceeds '
                f'Antigravity per-file limit ({ANTIGRAVITY_RULE_MAX_BYTES} bytes)'
            )
        elif byte_len > ANTIGRAVITY_RULE_WARN_BYTES:
            warnings.append(
                f'{rel}: expanded rule size {byte_len} bytes is close to '
                f'Antigravity per-file limit ({ANTIGRAVITY_RULE_MAX_BYTES} bytes)'
            )

        if trigger == 'always_on':
            always_on_bytes += byte_len
            always_on_chars += char_len
            for inc in set(includes):
                include_owners.setdefault(inc, []).append(rel)

    if always_on_bytes > ANTIGRAVITY_AGGREGATE_MAX_BYTES:
        errors.append(
            f'Antigravity always-on rules total {always_on_bytes} bytes exceeds '
            f'conservative aggregate budget ({ANTIGRAVITY_AGGREGATE_MAX_BYTES} bytes)'
        )
    if always_on_chars > ANTIGRAVITY_AGGREGATE_MAX_CHARS:
        errors.append(
            f'Antigravity always-on rules total {always_on_chars} chars exceeds '
            f'conservative aggregate budget ({ANTIGRAVITY_AGGREGATE_MAX_CHARS} chars)'
        )

    for inc, owners in sorted(include_owners.items()):
        if len(owners) > 1:
            errors.append(
                f'Duplicate include of {inc} across always-on Antigravity rules: {", ".join(owners)}'
            )

    return errors, warnings, stats


def collect_skill_files(root: Path) -> list[Path]:
    patterns = (
        '.agents/skills/*/SKILL.md',
        '.chezmoitemplates/agent/skills/*/SKILL.md',
        'private_dot_agents/skills/*/SKILL.md',
        'private_dot_agents/skills/*/SKILL.md.tmpl',
        'dot_agents/skills/*/SKILL.md',
        'dot_agents/skills/*/SKILL.md.tmpl',
        'private_dot_codex/skills/*/SKILL.md',
        'private_dot_codex/skills/*/SKILL.md.tmpl',
        'dot_codex/skills/*/SKILL.md',
        'dot_codex/skills/*/SKILL.md.tmpl',
        'private_dot_claude/skills/*/SKILL.md',
        'private_dot_claude/skills/*/SKILL.md.tmpl',
        'private_dot_gemini/skills/*/SKILL.md',
        'private_dot_gemini/skills/*/SKILL.md.tmpl',
        'private_dot_gemini/config/skills/*/SKILL.md',
        'private_dot_gemini/config/skills/*/SKILL.md.tmpl',
        'private_dot_gemini/config/plugins/*/skills/*/SKILL.md',
        'private_dot_gemini/config/plugins/*/skills/*/SKILL.md.tmpl',
        'dot_gemini/skills/*/SKILL.md',
        'dot_gemini/skills/*/SKILL.md.tmpl',
        'dot_gemini/config/skills/*/SKILL.md',
        'dot_gemini/config/skills/*/SKILL.md.tmpl',
        'dot_gemini/config/plugins/*/skills/*/SKILL.md',
        'dot_gemini/config/plugins/*/skills/*/SKILL.md.tmpl',
    )
    found: list[Path] = []
    for pattern in patterns:
        found.extend(p for p in root.glob(pattern) if p.is_file())
    return sorted(set(found))


def validate_skills(root: Path) -> list[str]:
    errors: list[str] = []
    for path in collect_skill_files(root):
        rel = path.relative_to(root).as_posix()
        try:
            expanded, _ = expand_template(root, rel)
            fm, body = parse_frontmatter(expanded, rel)
        except (OSError, ValueError) as exc:
            errors.append(f'{rel}: {exc}')
            continue

        if fm is None:
            errors.append(f'{rel}: SKILL.md requires YAML frontmatter with name and description')
            continue

        dir_name = path.parent.name
        name = fm.get('name')
        if not isinstance(name, str) or not name:
            errors.append(f'{rel}: missing string frontmatter field "name"')
        else:
            if name != dir_name:
                errors.append(f'{rel}: skill name {name!r} must match directory name {dir_name!r}')
            if len(name) > SKILL_NAME_MAX_LEN:
                errors.append(f'{rel}: skill name {name!r} exceeds {SKILL_NAME_MAX_LEN} chars')
            if not SKILL_NAME_RE.match(name):
                errors.append(f'{rel}: skill name {name!r} must be lowercase kebab-case')

        desc = fm.get('description')
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f'{rel}: missing non-empty frontmatter field "description"')
        elif len(desc) > SKILL_DESC_MAX_LEN:
            errors.append(
                f'{rel}: skill description ({len(desc)} chars) exceeds '
                f'cross-product limit ({SKILL_DESC_MAX_LEN} chars)'
            )

        if not body.strip():
            errors.append(f'{rel}: skill body must not be empty')
    return errors


def collect_antigravity_agent_files(root: Path) -> list[Path]:
    patterns = (
        'private_dot_gemini/config/agents/*.md',
        'private_dot_gemini/config/agents/*.md.tmpl',
        'private_dot_gemini/config/agents/*/agent.md',
        'private_dot_gemini/config/agents/*/agent.md.tmpl',
        'private_dot_gemini/config/plugins/*/agents/*.md',
        'private_dot_gemini/config/plugins/*/agents/*.md.tmpl',
        'dot_gemini/config/agents/*.md',
        'dot_gemini/config/agents/*.md.tmpl',
        'dot_gemini/config/agents/*/agent.md',
        'dot_gemini/config/agents/*/agent.md.tmpl',
        'dot_gemini/config/plugins/*/agents/*.md',
        'dot_gemini/config/plugins/*/agents/*.md.tmpl',
    )
    found: list[Path] = []
    for pattern in patterns:
        found.extend(p for p in root.glob(pattern) if p.is_file())
    return sorted(set(found))


def validate_antigravity_agents(root: Path) -> list[str]:
    errors: list[str] = []
    for path in collect_antigravity_agent_files(root):
        rel = path.relative_to(root).as_posix()
        try:
            expanded, _ = expand_template(root, rel)
            fm, body = parse_frontmatter(expanded, rel)
        except (OSError, ValueError) as exc:
            errors.append(f'{rel}: {exc}')
            continue

        if fm is None:
            errors.append(f'{rel}: agent definition requires YAML frontmatter')
            continue

        stem = path.name.removesuffix('.tmpl').removesuffix('.md')
        expected_name = path.parent.name if stem == 'agent' else stem
        name = fm.get('name', expected_name)
        if not isinstance(name, str) or not name:
            errors.append(f'{rel}: invalid frontmatter field "name"')
        else:
            if name in ANTIGRAVITY_BUILTIN_AGENTS:
                errors.append(f'{rel}: agent name {name!r} collides with Antigravity built-in agent')
            if not SKILL_NAME_RE.match(name):
                errors.append(f'{rel}: agent name {name!r} must be lowercase kebab-case')

        desc = fm.get('description')
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f'{rel}: missing non-empty frontmatter field "description"')

        for flag in ('subagent', 'mainAgent'):
            if flag in fm and not isinstance(fm[flag], bool):
                errors.append(f'{rel}: frontmatter field {flag!r} must be boolean')

        if 'tools' in fm:
            tools = fm['tools']
            if not isinstance(tools, list) or not all(isinstance(t, str) for t in tools):
                errors.append(f'{rel}: frontmatter field "tools" must be a list of tool names')
            else:
                unknown = sorted(set(tools) - ANTIGRAVITY_ALLOWED_TOOLS)
                if unknown:
                    errors.append(f'{rel}: unsupported Antigravity tool(s): {", ".join(unknown)}')

        if not body.strip():
            errors.append(f'{rel}: agent body must not be empty')
    return errors


def validate_plugin_manifests(root: Path) -> list[str]:
    errors: list[str] = []
    for pattern in (
        'private_dot_gemini/config/plugins/*/plugin.json',
        'dot_gemini/config/plugins/*/plugin.json',
    ):
        for path in sorted(root.glob(pattern)):
            rel = path.relative_to(root).as_posix()
            try:
                data = json.loads(path.read_text(encoding='utf-8'))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f'{rel}: invalid JSON: {exc}')
                continue
            if not isinstance(data, dict):
                errors.append(f'{rel}: plugin.json must be a JSON object')
                continue
            unknown = sorted(set(data.keys()) - PLUGIN_JSON_ALLOWED_KEYS)
            if unknown:
                errors.append(f'{rel}: unknown top-level plugin.json field(s): {", ".join(unknown)}')
    return errors


def validate_external_skills(root: Path) -> list[str]:
    manifest = root / '.chezmoidata/external_skills.json'
    if not manifest.is_file():
        return []
    rel = manifest.relative_to(root).as_posix()
    try:
        data = json.loads(manifest.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as exc:
        return [f'{rel}: invalid JSON: {exc}']

    if not isinstance(data, dict) or not isinstance(data.get('external_skills'), list):
        return [f'{rel}: expected JSON object with "external_skills" list']

    own_skill_names = {p.parent.name for p in collect_skill_files(root)}
    seen_names: set[str] = set()
    errors: list[str] = []

    for idx, item in enumerate(data['external_skills']):
        label = f'{rel}[{idx}]'
        if not isinstance(item, dict):
            errors.append(f'{label}: entry must be an object')
            continue

        name = item.get('name')
        if not isinstance(name, str) or not name:
            errors.append(f'{label}: missing string "name"')
        else:
            if not SKILL_NAME_RE.match(name) or len(name) > SKILL_NAME_MAX_LEN:
                errors.append(f'{label}: invalid external skill name {name!r}')
            if name in seen_names:
                errors.append(f'{label}: duplicate external skill name {name!r}')
            seen_names.add(name)
            if name in own_skill_names:
                errors.append(f'{label}: external skill {name!r} collides with repository-owned skill')

        repo = item.get('repo')
        if not isinstance(repo, str) or not GITHUB_REPO_RE.match(repo):
            errors.append(f'{label}: invalid GitHub repo {repo!r}')

        commit = item.get('commit')
        if not isinstance(commit, str) or not COMMIT_SHA_RE.match(commit):
            errors.append(f'{label}: "commit" must be a 40-char lowercase hex SHA (branches/tags prohibited)')

        sha256 = item.get('sha256')
        if not isinstance(sha256, str) or not SHA256_RE.match(sha256):
            errors.append(f'{label}: "sha256" must be a 64-char lowercase hex checksum')

        prefix = item.get('archive_prefix')
        if not isinstance(prefix, str) or not prefix or '/' in prefix or '..' in prefix:
            errors.append(f'{label}: invalid "archive_prefix" {prefix!r}')
        elif isinstance(commit, str) and COMMIT_SHA_RE.match(commit) and commit not in prefix:
            errors.append(f'{label}: "archive_prefix" must include pinned commit SHA')

        source_path = item.get('source_path')
        if (
            not isinstance(source_path, str)
            or not source_path
            or source_path.startswith('/')
            or '..' in Path(source_path).parts
        ):
            errors.append(f'{label}: invalid relative "source_path" {source_path!r}')

        targets = item.get('targets')
        if not isinstance(targets, list) or not targets or not all(isinstance(t, str) for t in targets):
            errors.append(f'{label}: "targets" must be a non-empty list of agent names')
        else:
            unknown = sorted(set(targets) - EXTERNAL_SKILL_TARGETS)
            if unknown:
                errors.append(f'{label}: unsupported target(s): {", ".join(unknown)}')
            if len(targets) != len(set(targets)):
                errors.append(f'{label}: duplicate entries in "targets"')

        files = item.get('files')
        if not isinstance(files, list) or not files:
            errors.append(f'{label}: "files" must be a non-empty list of audited files')
        else:
            file_paths: list[str] = []
            for fidx, fitem in enumerate(files):
                if not isinstance(fitem, dict):
                    errors.append(f'{label}.files[{fidx}]: must be an object')
                    continue
                fpath = fitem.get('path')
                if (
                    not isinstance(fpath, str)
                    or not fpath
                    or fpath.startswith('/')
                    or '..' in Path(fpath).parts
                ):
                    errors.append(f'{label}.files[{fidx}]: invalid relative path {fpath!r}')
                    continue
                file_paths.append(fpath)
                if 'executable' in fitem and not isinstance(fitem['executable'], bool):
                    errors.append(f'{label}.files[{fidx}]: "executable" must be boolean')
            if 'SKILL.md' not in file_paths:
                errors.append(f'{label}: "files" must include "SKILL.md"')
            if len(file_paths) != len(set(file_paths)):
                errors.append(f'{label}: duplicate file paths in "files"')

    return errors


def validate_all(root: Path) -> tuple[list[str], list[str], list[dict[str, object]]]:
    rule_errors, warnings, rule_stats = validate_antigravity_rules(root)
    errors = list(rule_errors)
    errors.extend(validate_skills(root))
    errors.extend(validate_antigravity_agents(root))
    errors.extend(validate_plugin_manifests(root))
    errors.extend(validate_external_skills(root))
    return errors, warnings, rule_stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--format', choices=['text', 'json'], default='text')
    args = parser.parse_args()

    errors, warnings, rule_stats = validate_all(args.root)
    if args.format == 'json':
        print(json.dumps({
            'ok': not errors,
            'rules': rule_stats,
            'warnings': warnings,
            'errors': errors,
        }, ensure_ascii=False, indent=2))
    else:
        for stat in rule_stats:
            print(
                f"RULE {stat['path']} [{stat['trigger']}]: "
                f"{stat['bytes']}/{ANTIGRAVITY_RULE_MAX_BYTES} bytes, {stat['chars']} chars"
            )
        total_always_bytes = sum(s['bytes'] for s in rule_stats if s['trigger'] == 'always_on')
        total_always_chars = sum(s['chars'] for s in rule_stats if s['trigger'] == 'always_on')
        print(
            f'ALWAYS_ON_TOTAL: {total_always_bytes}/{ANTIGRAVITY_AGGREGATE_MAX_BYTES} bytes, '
            f'{total_always_chars}/{ANTIGRAVITY_AGGREGATE_MAX_CHARS} chars'
        )
        for warning in warnings:
            print(f'WARNING: {warning}', file=sys.stderr)
        for error in errors:
            print(f'ERROR: {error}', file=sys.stderr)

    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
