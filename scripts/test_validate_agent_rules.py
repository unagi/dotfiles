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
            import json
            write(root / '.chezmoidata/external_skills.json', json.dumps(valid))
            self.assertEqual(v.validate_external_skills(root), [])

            invalid = {
                'external_skills': [
                    {
                        'name': 'dev-workflow',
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
            self.assertIn('40-char lowercase hex SHA', joined)
            self.assertIn('64-char lowercase hex checksum', joined)
            self.assertIn('must include "SKILL.md"', joined)

    def test_repository_current_state_is_valid(self):
        errors, _, stats = v.validate_all(v.ROOT)
        self.assertEqual(errors, [])
        self.assertTrue(any(s['path'] == 'private_dot_gemini/GEMINI.md.tmpl' for s in stats))


if __name__ == '__main__':
    unittest.main()
