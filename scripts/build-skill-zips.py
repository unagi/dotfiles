#!/usr/bin/env python3
"""Build deterministic, self-contained Open Agent Skills ZIP archives from docs/skills-catalog.json.

Expands `{{ include "..." }}` templates and strips `.tmpl` suffixes using only the Python
standard library (never invokes chezmoi). Optionally packages pinned external skills from
`.chezmoidata/external_skills.json` with strict SHA256 verification.
"""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tarfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FIXED_ZIP_DATE_TIME = (2026, 1, 1, 0, 0, 0)
REGULAR_FILE_ATTR = (0o100644) << 16
EXEC_FILE_ATTR = (0o100755) << 16


def _load_validator():
    script_path = Path(__file__).with_name('validate-agent-rules.py')
    spec = importlib.util.spec_from_file_location('validate_agent_rules', script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'Unable to load validator module from {script_path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _is_executable_own_file(rel_path: str, content: bytes) -> bool:
    if rel_path.startswith('scripts/') and (rel_path.endswith('.py') or rel_path.endswith('.sh')):
        return True
    return content.startswith(b'#!')


def write_deterministic_zip(dest: Path, entries: dict[str, tuple[bytes, bool]]) -> tuple[str, int]:
    """Write a reproducible ZIP archive and return (sha256_hex, size_bytes)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode='w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arcname in sorted(entries.keys()):
            data, is_exec = entries[arcname]
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix permissions
            info.external_attr = EXEC_FILE_ATTR if is_exec else REGULAR_FILE_ATTR
            zf.writestr(info, data)
    raw = buf.getvalue()
    dest.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest(), len(raw)


def _fetch_external_archive(
    skill: dict[str, object],
    cache: dict[str, bytes],
    archive_dir: Path | None,
) -> bytes:
    repo = str(skill['repo'])
    commit = str(skill['commit'])
    expected_sha256 = str(skill['sha256'])
    archive_prefix = str(skill['archive_prefix'])
    cache_key = f'{repo}@{commit}:{expected_sha256}'
    if cache_key in cache:
        return cache[cache_key]

    raw: bytes | None = None
    if archive_dir is not None:
        for candidate in (
            archive_dir / f'{archive_prefix}.tar.gz',
            archive_dir / f'{expected_sha256}.tar.gz',
        ):
            if candidate.is_file():
                raw = candidate.read_bytes()
                break

    if raw is None:
        url = f'https://github.com/{repo}/archive/{commit}.tar.gz'
        req = urllib.request.Request(url, headers={'User-Agent': 'dotfiles-skill-zip-builder'})
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()

    actual_sha256 = hashlib.sha256(raw).hexdigest()
    if actual_sha256 != expected_sha256:
        raise ValueError(
            f'SHA256 mismatch for {repo}@{commit}: expected {expected_sha256}, got {actual_sha256}'
        )
    cache[cache_key] = raw
    return raw


def _extract_external_skill_files(
    skill: dict[str, object],
    archive_bytes: bytes,
) -> dict[str, tuple[bytes, bool]]:
    prefix = str(skill['archive_prefix'])
    source_path = str(skill['source_path'])
    audited_files = skill['files']
    assert isinstance(audited_files, list)

    wanted: dict[str, tuple[str, bool]] = {}
    for item in audited_files:
        assert isinstance(item, dict)
        rel = str(item['path'])
        member_path = f'{prefix}/{source_path}/{rel}'
        wanted[member_path] = (rel, bool(item.get('executable', False)))

    extracted: dict[str, tuple[bytes, bool]] = {}
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode='r:gz') as tf:
        for member in tf.getmembers():
            if member.name not in wanted:
                continue
            if not member.isfile():
                raise ValueError(f'Audited external skill entry is not a regular file: {member.name}')
            fh = tf.extractfile(member)
            if fh is None:
                raise ValueError(f'Unable to read tar member: {member.name}')
            rel, is_exec = wanted[member.name]
            extracted[rel] = (fh.read(), is_exec)

    missing = sorted(rel for member_path, (rel, _) in wanted.items() if rel not in extracted)
    if missing:
        raise ValueError(f"External skill {skill['name']!r} missing audited file(s) in archive: {missing}")
    return extracted


def build_skill_zips(
    root: Path,
    out_dir: Path,
    *,
    include_external: bool = False,
    external_archive_dir: Path | None = None,
) -> dict[str, object]:
    """Build per-skill and bundle ZIPs under out_dir and return the generated manifest."""
    v = _load_validator()

    catalog_errors = v.validate_skills_catalog(root)
    if catalog_errors:
        raise ValueError('Skill catalog validation failed:\n' + '\n'.join(catalog_errors))

    if include_external:
        ext_errors = v.validate_external_skills(root)
        if ext_errors:
            raise ValueError('External skills validation failed:\n' + '\n'.join(ext_errors))

    catalog = json.loads((root / v.SKILLS_CATALOG_REL).read_text(encoding='utf-8'))
    own_skills = catalog['own_skills']

    ext_skills: list[dict[str, object]] = []
    ext_manifest_path = root / '.chezmoidata/external_skills.json'
    if ext_manifest_path.is_file():
        ext_data = json.loads(ext_manifest_path.read_text(encoding='utf-8'))
        ext_skills = ext_data.get('external_skills', [])

    own_files_by_name: dict[str, dict[str, tuple[bytes, bool]]] = {}
    skill_records: list[dict[str, object]] = []
    checksum_lines: list[tuple[str, str]] = []

    for skill in own_skills:
        if not skill.get('zip_export'):
            continue
        name = str(skill['name'])
        source_dir = root / str(skill['source_dir'])
        expanded = v.expand_skill_dir(root, source_dir)

        if 'SKILL.md' not in expanded:
            raise ValueError(f'Expanded skill {name!r} is missing SKILL.md')
        skill_md_text = expanded['SKILL.md'].decode('utf-8')
        fm, body = v.parse_frontmatter(skill_md_text, f'{name}/SKILL.md')
        if fm is None or fm.get('name') != name or not body.strip():
            raise ValueError(f'Expanded skill {name!r} has invalid SKILL.md frontmatter or empty body')

        entries: dict[str, tuple[bytes, bool]] = {}
        for rel_path, data in sorted(expanded.items()):
            if rel_path.endswith('.md'):
                text = data.decode('utf-8')
                if v.INCLUDE_RE.search(text):
                    raise ValueError(f'Unexpanded include remaining in {name}/{rel_path}')
            entries[f'{name}/{rel_path}'] = (data, _is_executable_own_file(rel_path, data))

        own_files_by_name[name] = entries
        zip_rel = f'skills/{name}.zip'
        sha256, size_bytes = write_deterministic_zip(out_dir / zip_rel, entries)
        checksum_lines.append((sha256, zip_rel))
        skill_records.append({
            'name': name,
            'scope': skill['scope'],
            'remote_tier': skill['remote_tier'],
            'path': zip_rel,
            'sha256': sha256,
            'size_bytes': size_bytes,
            'files': sorted(entries.keys()),
        })

    ext_files_by_name: dict[str, dict[str, tuple[bytes, bool]]] = {}
    external_records: list[dict[str, object]] = []
    if include_external:
        archive_cache: dict[str, bytes] = {}
        for ext in ext_skills:
            name = str(ext['name'])
            archive_bytes = _fetch_external_archive(ext, archive_cache, external_archive_dir)
            raw_files = _extract_external_skill_files(ext, archive_bytes)
            entries = {
                f'{name}/{rel}': payload
                for rel, payload in sorted(raw_files.items())
            }
            ext_files_by_name[name] = entries
            zip_rel = f'external-skills/{name}.zip'
            sha256, size_bytes = write_deterministic_zip(out_dir / zip_rel, entries)
            checksum_lines.append((sha256, zip_rel))
            external_records.append({
                'name': name,
                'scope': ext['scope'],
                'remote_tier': ext['remote_tier'],
                'repo': ext['repo'],
                'commit': ext['commit'],
                'path': zip_rel,
                'sha256': sha256,
                'size_bytes': size_bytes,
                'files': sorted(entries.keys()),
            })

    bundle_records: list[dict[str, object]] = []
    for bundle in catalog['bundles']:
        if bundle.get('include_external') and not include_external:
            continue
        bname = str(bundle['name'])
        matched_own, matched_ext = v.select_bundle_skills(own_skills, ext_skills, bundle)
        combined: dict[str, tuple[bytes, bool]] = {}
        member_names: list[str] = []
        for s in matched_own:
            sname = str(s['name'])
            combined.update(own_files_by_name[sname])
            member_names.append(sname)
        for e in matched_ext:
            ename = str(e['name'])
            combined.update(ext_files_by_name[ename])
            member_names.append(ename)

        zip_rel = f'bundles/{bname}.zip'
        sha256, size_bytes = write_deterministic_zip(out_dir / zip_rel, combined)
        checksum_lines.append((sha256, zip_rel))
        bundle_records.append({
            'name': bname,
            'description': bundle['description'],
            'include_external': bundle['include_external'],
            'members': sorted(member_names),
            'path': zip_rel,
            'sha256': sha256,
            'size_bytes': size_bytes,
        })

    manifest: dict[str, object] = {
        'schema_version': 1,
        'include_external': include_external,
        'skills': skill_records,
        'external_skills': external_records,
        'bundles': bundle_records,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    checksum_text = ''.join(f'{digest}  {rel}\n' for digest, rel in sorted(checksum_lines, key=lambda x: x[1]))
    (out_dir / 'SHA256SUMS.txt').write_text(checksum_text, encoding='utf-8')
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--out', type=Path, required=True, help='Output directory for generated ZIPs and manifest')
    parser.add_argument(
        '--include-external',
        action='store_true',
        help='Also package pinned external skills from .chezmoidata/external_skills.json (fetches & verifies SHA256)',
    )
    parser.add_argument(
        '--external-archive-dir',
        type=Path,
        default=None,
        help='Optional local directory of pre-downloaded <archive_prefix>.tar.gz archives (used before HTTPS)',
    )
    args = parser.parse_args()

    manifest = build_skill_zips(
        args.root,
        args.out,
        include_external=args.include_external,
        external_archive_dir=args.external_archive_dir,
    )
    print(
        f"Built {len(manifest['skills'])} own skill ZIPs, "
        f"{len(manifest['external_skills'])} external skill ZIPs, "
        f"and {len(manifest['bundles'])} bundles in {args.out}"
    )
    return 0


if __name__ == '__main__':
    sys.exit(main())
