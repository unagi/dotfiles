import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('validate-agent-rules.py')
spec = importlib.util.spec_from_file_location('validate_agent_rules', SCRIPT)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


class ValidateAgentRulesTests(unittest.TestCase):
    def test_rule_per_file_byte_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Exactly at 24,000 bytes (8,000 UTF-8 3-byte chars, under 15,000-char aggregate cap) -> passes with warning
            write(root / 'private_dot_gemini/GEMINI.md.tmpl', 'あ' * (v.ANTIGRAVITY_RULE_MAX_BYTES // 3))
            errors, warnings, _ = v.validate_antigravity_rules(root)
            self.assertEqual(errors, [])
            self.assertEqual(len(warnings), 1)

            # 1 byte over 24,000 bytes -> fails
            write(root / 'private_dot_gemini/GEMINI.md.tmpl', ('あ' * (v.ANTIGRAVITY_RULE_MAX_BYTES // 3)) + 'a')
            errors, _, _ = v.validate_antigravity_rules(root)
            self.assertTrue(any('exceeds Antigravity per-file limit' in e for e in errors))

    def test_rule_multibyte_utf8_and_aggregate_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # 3 bytes per Japanese char: 7,000 chars = 21,000 bytes each -> 42,000 bytes total (> 36,000)
            write(root / 'private_dot_gemini/GEMINI.md.tmpl', 'あ' * 7000)
            write(root / 'private_dot_gemini/config/rules/extra.md.tmpl', 'い' * 7000)
            errors, _, _ = v.validate_antigravity_rules(root)
            self.assertTrue(any('conservative aggregate budget' in e for e in errors))

    def test_conditional_rule_excluded_from_always_on_aggregate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root / 'private_dot_gemini/GEMINI.md.tmpl', 'あ' * 5000)
            write(
                root / 'private_dot_gemini/config/rules/on-demand.md.tmpl',
                '---\ntrigger: model_decision\ndescription: conditional\n---\n' + ('い' * 5000),
            )
            errors, _, stats = v.validate_antigravity_rules(root)
            self.assertEqual(errors, [])
            triggers = {s['path']: s['trigger'] for s in stats}
            self.assertEqual(triggers['private_dot_gemini/config/rules/on-demand.md.tmpl'], 'model_decision')

    def test_duplicate_include_across_always_on_rules_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root / '.chezmoitemplates/agent/rules/core.md', '# core\n')
            write(root / 'private_dot_gemini/GEMINI.md.tmpl', '{{ include ".chezmoitemplates/agent/rules/core.md" }}\n')
            write(
                root / 'private_dot_gemini/config/rules/dup.md.tmpl',
                '{{ include ".chezmoitemplates/agent/rules/core.md" }}\n',
            )
            errors, _, _ = v.validate_antigravity_rules(root)
            self.assertTrue(any('Duplicate include' in e for e in errors))

    def test_skill_frontmatter_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(
                root / 'private_dot_gemini/config/skills/ui-ux-design/SKILL.md.tmpl',
                '---\nname: ui-ux-design\ndescription: >-\n  Use for UI/UX design tasks.\n---\n# Body\n',
            )
            self.assertEqual(v.validate_skills(root), [])

            # Name mismatch & description over 500 chars
            write(
                root / 'private_dot_agents/skills/bad-skill/SKILL.md.tmpl',
                '---\nname: wrong-name\ndescription: ' + ('x' * 501) + '\n---\n# Body\n',
            )
            errors = v.validate_skills(root)
            self.assertTrue(any('must match directory name' in e for e in errors))
            self.assertTrue(any('cross-product limit' in e for e in errors))

    def test_antigravity_agent_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(
                root / 'private_dot_gemini/config/agents/worker.md.tmpl',
                '---\nname: worker\ndescription: Scoped implementation worker.\nsubagent: true\nmainAgent: false\ntools: [read_file, edit_file, write_file, run_command]\n---\n# Worker\n',
            )
            self.assertEqual(v.validate_antigravity_agents(root), [])

            # Built-in name collision and unsupported tool
            write(
                root / 'private_dot_gemini/config/agents/research.md.tmpl',
                '---\nname: research\ndescription: Collides with built-in.\ntools: [Bash]\n---\n# Bad\n',
            )
            errors = v.validate_antigravity_agents(root)
            self.assertTrue(any('collides with Antigravity built-in' in e for e in errors))
            self.assertTrue(any('unsupported Antigravity tool' in e for e in errors))

    def test_external_skills_validation(self):
        import json

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(
                root / 'private_dot_agents/skills/dev-workflow/SKILL.md.tmpl',
                '---\nname: dev-workflow\ndescription: Own skill.\n---\n# Body\n',
            )
            valid = {
                'external_skills': [
                    {
                        'name': 'frontend-design',
                        'scope': 'portable',
                        'remote_tier': 'optional',
                        'repo': 'anthropics/skills',
                        'commit': 'a' * 40,
                        'archive_prefix': 'skills-' + ('a' * 40),
                        'sha256': 'b' * 64,
                        'source_path': 'skills/frontend-design',
                        'targets': ['codex', 'claude', 'antigravity'],
                        'files': [{'path': 'SKILL.md'}],
                    }
                ]
            }
            write(root / '.chezmoidata/external_skills.json', json.dumps(valid))
            self.assertEqual(v.validate_external_skills(root), [])

            invalid = {
                'external_skills': [
                    {
                        'name': 'dev-workflow',
                        'scope': 'env-local',
                        'remote_tier': 'invalid',
                        'repo': 'badrepo',
                        'commit': 'main',
                        'archive_prefix': 'skills-main',
                        'sha256': 'short',
                        'source_path': '../escape',
                        'targets': ['unknown-agent'],
                        'files': [{'path': 'README.md'}],
                    }
                ]
            }
            write(root / '.chezmoidata/external_skills.json', json.dumps(invalid))
            errors = v.validate_external_skills(root)
            joined = '\n'.join(errors)
            self.assertIn('collides with repository-owned skill', joined)
            self.assertIn('external skill "scope" must be "portable"', joined)
            self.assertIn('invalid "remote_tier"', joined)
            self.assertIn('40-char lowercase hex SHA', joined)
            self.assertIn('64-char lowercase hex checksum', joined)
            self.assertIn('must include "SKILL.md"', joined)

    def _create_minimal_catalog_repo(self, root: Path) -> dict[str, object]:
        import json

        write(root / '.chezmoitemplates/agent/engineering/demo.md', '# Demo\nPortable content.\n')
        skill_tmpl = (
            '---\nname: demo-skill\ndescription: Portable demo skill.\n---\n'
            '{{ include ".chezmoitemplates/agent/engineering/demo.md" }}\n'
        )
        for base in (
            'private_dot_agents/skills',
            'private_dot_claude/skills',
            'private_dot_gemini/config/skills',
        ):
            write(root / base / 'demo-skill/SKILL.md.tmpl', skill_tmpl)
        write(
            root / '.chezmoitemplates/agent/skills/remote-demo/SKILL.md',
            '---\nname: remote-demo\ndescription: Remote demo.\n---\n# Remote\n',
        )
        write(
            root / '.agents/skills/repo-demo/SKILL.md',
            '---\nname: repo-demo\ndescription: Repo demo.\n---\n# Repo\n',
        )
        catalog: dict[str, object] = {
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
                },
                {
                    'name': 'remote-demo',
                    'scope': 'env-remote',
                    'local_targets': [],
                    'remote_tier': 'recommended',
                    'zip_export': True,
                    'source_dir': '.chezmoitemplates/agent/skills/remote-demo',
                    'required_includes': [],
                },
                {
                    'name': 'repo-demo',
                    'scope': 'repo',
                    'local_targets': [],
                    'remote_tier': 'none',
                    'zip_export': False,
                    'source_dir': '.agents/skills/repo-demo',
                    'required_includes': [],
                },
            ],
            'bundles': [
                {
                    'name': 'remote-recommended-bundle',
                    'description': 'Recommended bundle.',
                    'include_external': False,
                    'selector': {
                        'zip_export': True,
                        'remote_tiers': ['recommended'],
                    },
                }
            ],
        }
        write(root / 'docs/skills-catalog.json', json.dumps(catalog, indent=2))
        return catalog

    def test_skills_catalog_valid_and_drift_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._create_minimal_catalog_repo(root)
            self.assertEqual(v.validate_skills_catalog(root), [])

            # Introduce undeclared extra skill directory in Claude
            write(
                root / 'private_dot_claude/skills/rogue-skill/SKILL.md',
                '---\nname: rogue-skill\ndescription: Rogue.\n---\n# Rogue\n',
            )
            errors = v.validate_skills_catalog(root)
            self.assertTrue(any('drift in private_dot_claude/skills' in e for e in errors))

    def test_skills_catalog_portable_parity_and_leak_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._create_minimal_catalog_repo(root)

            # Break cross-product parity on Claude
            write(
                root / 'private_dot_claude/skills/demo-skill/SKILL.md.tmpl',
                '---\nname: demo-skill\ndescription: Different desc.\n---\n'
                '{{ include ".chezmoitemplates/agent/engineering/demo.md" }}\n',
            )
            errors = v.validate_skills_catalog(root)
            self.assertTrue(any('expanded output differs between codex and claude' in e for e in errors))

            # Leak local path inside shared portable template
            write(
                root / '.chezmoitemplates/agent/engineering/demo.md',
                '# Demo\nSee ~/.codex/config.toml\n',
            )
            errors = v.validate_skills_catalog(root)
            self.assertTrue(any("leaks local path '~/.codex/'" in e for e in errors))

    def test_skills_catalog_scope_invariants(self):
        import json

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalog = self._create_minimal_catalog_repo(root)
            catalog['own_skills'][1]['local_targets'] = ['codex']  # env-remote must not have local_targets
            catalog['own_skills'][2]['zip_export'] = True  # repo must not export zip
            write(root / 'docs/skills-catalog.json', json.dumps(catalog, indent=2))
            errors = v.validate_skills_catalog(root)
            joined = '\n'.join(errors)
            self.assertIn('env-remote skill must have empty local_targets', joined)
            self.assertIn('repo skill must set zip_export=false', joined)

    def test_repository_current_state_is_valid(self):
        self.assertTrue((v.ROOT / 'docs/skills-catalog.json').is_file())
        errors, _, stats = v.validate_all(v.ROOT)
        self.assertEqual(errors, [])
        self.assertTrue(any(s['path'] == 'private_dot_gemini/GEMINI.md.tmpl' for s in stats))


if __name__ == '__main__':
    unittest.main()
