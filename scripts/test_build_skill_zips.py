import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
import zipfile

BUILDER_SCRIPT = Path(__file__).with_name('build-skill-zips.py')
spec = importlib.util.spec_from_file_location('build_skill_zips', BUILDER_SCRIPT)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def _create_tar_gz(dest: Path, files: dict[str, bytes]) -> str:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tf:
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo(name=name)
            info.size = len(data)
            info.mtime = 0
            tf.addfile(info, io.BytesIO(data))
    raw = buf.getvalue()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


class BuildSkillZipsTests(unittest.TestCase):
    def test_build_current_repo_flat_bundles(self):
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            out1 = Path(tmp1)
            out2 = Path(tmp2)
            manifest1 = builder.build_skill_zips(builder.ROOT, out1, include_external=False)
            manifest2 = builder.build_skill_zips(builder.ROOT, out2, include_external=False)

            own_names = {s['name'] for s in manifest1['skills']}
            self.assertEqual(
                own_names,
                {
                    'coding-standards',
                    'security-review',
                    'tech-reference',
                    'design-doc',
                    'project-instructions',
                    'ui-ux-design',
                    'colab-ops',
                    'remote-pr-workflow',
                },
            )
            self.assertEqual(manifest1['external_skills'], [])
            bundle_names = {b['name'] for b in manifest1['bundles']}
            self.assertEqual(
                bundle_names,
                {'remote-recommended-bundle', 'remote-all-bundle', 'portable-all-bundle'},
            )
            # Flat output directly in out1 (no nested skills/ or bundles/ directories)
            self.assertEqual(
                {p.name for p in out1.iterdir()},
                {
                    'remote-recommended-bundle.zip',
                    'remote-all-bundle.zip',
                    'portable-all-bundle.zip',
                    'manifest.json',
                    'SHA256SUMS.txt',
                },
            )

            # Reproducibility: identical SHA256 across two separate builds
            self.assertEqual(
                (out1 / 'SHA256SUMS.txt').read_text(encoding='utf-8'),
                (out2 / 'SHA256SUMS.txt').read_text(encoding='utf-8'),
            )

            # Inspect remote-recommended-bundle.zip contents and expanded files
            bundle_zip = out1 / 'remote-recommended-bundle.zip'
            with zipfile.ZipFile(bundle_zip) as zf:
                names = set(zf.namelist())
                top_dirs = {n.split('/', 1)[0] for n in names}
                self.assertEqual(
                    top_dirs,
                    {
                        'coding-standards',
                        'security-review',
                        'tech-reference',
                        'design-doc',
                        'remote-pr-workflow',
                    },
                )
                self.assertIn('coding-standards/SKILL.md', names)
                self.assertIn('coding-standards/references/python.md', names)
                self.assertIn('coding-standards/references/node.md', names)
                self.assertIn('coding-standards/references/java.md', names)
                self.assertFalse(any(n.endswith('.tmpl') for n in names))
                skill_md = zf.read('coding-standards/SKILL.md').decode('utf-8')
                self.assertNotIn('{{ include', skill_md)
                self.assertIn('name: coding-standards', skill_md)
                remote_skill_md = zf.read('remote-pr-workflow/SKILL.md').decode('utf-8')
                self.assertNotIn('{{ include', remote_skill_md)
                self.assertIn('name: remote-pr-workflow', remote_skill_md)
                self.assertIn('デフォルトの Git ブランチ・コミット運用', remote_skill_md)
                self.assertIn('rebase', remote_skill_md)

            # Inspect script executable bit inside remote-all-bundle.zip
            with zipfile.ZipFile(out1 / 'remote-all-bundle.zip') as zf:
                script_info = zf.getinfo('project-instructions/scripts/check_instructions.py')
                unix_mode = script_info.external_attr >> 16
                self.assertEqual(unix_mode & 0o111, 0o111)

    def test_build_with_offline_external_archive_and_sha256_verification(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            repo = tmp / 'repo'
            archive_dir = tmp / 'archives'
            out_dir = tmp / 'out'

            (repo / '.chezmoitemplates/agent/engineering').mkdir(parents=True)
            (repo / '.chezmoitemplates/agent/engineering/demo.md').write_text('# Demo\nBody.\n', encoding='utf-8')
            tmpl = (
                '---\nname: demo-skill\ndescription: Demo portable skill.\n---\n'
                '{{ include ".chezmoitemplates/agent/engineering/demo.md" }}\n'
            )
            for base in (
                'private_dot_agents/skills',
                'private_dot_claude/skills',
                'private_dot_gemini/config/skills',
            ):
                p = repo / base / 'demo-skill/SKILL.md.tmpl'
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(tmpl, encoding='utf-8')

            commit = '1' * 40
            prefix = f'extrepo-{commit}'
            sha = _create_tar_gz(
                archive_dir / f'{prefix}.tar.gz',
                {
                    f'{prefix}/skills/ext-demo/SKILL.md': b'---\nname: ext-demo\ndescription: Ext.\n---\n# Ext\n',
                    f'{prefix}/skills/ext-demo/run.sh': b'#!/bin/sh\necho ok\n',
                    f'{prefix}/skills/ext-demo/UNAUDITED.md': b'should not be extracted\n',
                },
            )
            (repo / '.chezmoidata').mkdir(parents=True)
            (repo / '.chezmoidata/external_skills.json').write_text(
                json.dumps({
                    'external_skills': [
                        {
                            'name': 'ext-demo',
                            'scope': 'portable',
                            'remote_tier': 'recommended',
                            'repo': 'example/extrepo',
                            'commit': commit,
                            'archive_prefix': prefix,
                            'sha256': sha,
                            'source_path': 'skills/ext-demo',
                            'targets': ['codex', 'claude', 'antigravity'],
                            'files': [
                                {'path': 'SKILL.md'},
                                {'path': 'run.sh', 'executable': True},
                            ],
                        }
                    ]
                }),
                encoding='utf-8',
            )
            (repo / 'docs').mkdir(parents=True)
            (repo / 'docs/skills-catalog.json').write_text(
                json.dumps({
                    'schema_version': 1,
                    'target_dirs': {
                        'codex': 'private_dot_agents/skills',
                        'claude': 'private_dot_claude/skills',
                        'antigravity': 'private_dot_gemini/config/skills',
                    },
                    'own_skills': [
                        {
                            'name': 'demo-skill',
                            'scope': 'portable',
                            'local_targets': ['codex', 'claude', 'antigravity'],
                            'remote_tier': 'recommended',
                            'zip_export': True,
                            'source_dir': 'private_dot_agents/skills/demo-skill',
                            'required_includes': ['.chezmoitemplates/agent/engineering/demo.md'],
                        }
                    ],
                    'bundles': [
                        {
                            'name': 'remote-recommended-with-external-bundle',
                            'description': 'Own + external recommended.',
                            'include_external': True,
                            'selector': {
                                'zip_export': True,
                                'remote_tiers': ['recommended'],
                            },
                        }
                    ],
                }),
                encoding='utf-8',
            )

            manifest = builder.build_skill_zips(
                repo,
                out_dir,
                include_external=True,
                external_archive_dir=archive_dir,
            )
            self.assertEqual([e['name'] for e in manifest['external_skills']], ['ext-demo'])

            # Only audited files extracted; UNAUDITED.md must not exist; run.sh is executable
            with zipfile.ZipFile(out_dir / 'remote-recommended-with-external-bundle.zip') as zf:
                self.assertEqual(
                    set(zf.namelist()),
                    {'demo-skill/SKILL.md', 'ext-demo/SKILL.md', 'ext-demo/run.sh'},
                )
                run_mode = zf.getinfo('ext-demo/run.sh').external_attr >> 16
                self.assertEqual(run_mode & 0o111, 0o111)

            # Tampering with archive triggers SHA256 mismatch error
            (archive_dir / f'{prefix}.tar.gz').write_bytes(b'corrupted')
            with self.assertRaisesRegex(ValueError, 'SHA256 mismatch'):
                builder.build_skill_zips(
                    repo,
                    out_dir,
                    include_external=True,
                    external_archive_dir=archive_dir,
                )


if __name__ == '__main__':
    unittest.main()
