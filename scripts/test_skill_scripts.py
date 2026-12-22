import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / '.chezmoitemplates/agent/skills/local-dev-env/scripts'
OPS_SCRIPTS_DIR = ROOT / '.chezmoitemplates/agent/skills/agent-operations/scripts'
PROJ_SCRIPTS_DIR = ROOT / '.chezmoitemplates/agent/skills/project-instructions/scripts'


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


detect_env = load_module('detect_env', SCRIPTS_DIR / 'detect_env.py')
init_agent_tmp = load_module('init_agent_tmp', OPS_SCRIPTS_DIR / 'init_agent_tmp.py')
check_instructions = load_module('check_instructions', PROJ_SCRIPTS_DIR / 'check_instructions.py')


class SkillScriptsTests(unittest.TestCase):
    def test_detect_env_identifies_tooling_without_absolute_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'AGENTS.md').write_text('# rules\n', encoding='utf-8')
            (root / '.devcontainer').mkdir()
            (root / '.devcontainer/devcontainer.json').write_text('{}', encoding='utf-8')
            (root / 'mise.toml').write_text('[tools]\nnode = "22"\n', encoding='utf-8')
            (root / 'package.json').write_text(
                json.dumps({'engines': {'node': '>=22'}, 'scripts': {'test': 'vitest', 'lint': 'eslint'}}),
                encoding='utf-8',
            )
            (root / 'pyproject.toml').write_text('[project]\nname = "demo"\n', encoding='utf-8')
            (root / '.sdkmanrc').write_text('java=21\n', encoding='utf-8')
            (root / '.github/workflows').mkdir(parents=True)
            (root / '.github/workflows/ci.yml').write_text('name: ci\n', encoding='utf-8')

            info = detect_env.detect(root)
            self.assertIn('AGENTS.md', info['instructions'])
            self.assertEqual(info['devcontainer'], ['.devcontainer/devcontainer.json'])
            self.assertEqual(info['node']['scripts'], ['lint', 'test'])
            self.assertEqual(info['node']['version_files'], ['mise.toml'])
            self.assertIn('pyproject.toml', info['python'])
            self.assertIn('.sdkmanrc', info['java'])
            self.assertEqual(info['ci_workflows'], ['.github/workflows/ci.yml'])
            self.assertEqual(
                info['recommended_priority'],
                ['devcontainer', 'mise (mise exec -- ...)', 'uv (uv run ...)', 'SDKMAN! (sdk env / sdk use java ...)'],
            )
            serialized = json.dumps(info, ensure_ascii=False)
            self.assertNotIn(str(root.resolve()), serialized)

    def test_init_agent_tmp_in_git_repo_and_rejects_invalid_cases(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Non-git directory must fail safely
            ok, msg = init_agent_tmp.init_agent_tmp(root)
            self.assertFalse(ok)
            self.assertIn('Git repository', msg)

            # Initialize temporary Git repository
            init = subprocess.run(['git', 'init'], cwd=str(root), capture_output=True, text=True)
            self.assertEqual(init.returncode, 0, init.stderr)

            # Before init, --check-only fails
            ok, _ = init_agent_tmp.init_agent_tmp(root, check_only=True)
            self.assertFalse(ok)

            # Initialize with task slug
            ok, rel = init_agent_tmp.init_agent_tmp(root, task='sample-task')
            self.assertTrue(ok, rel)
            self.assertEqual(rel, '.agent-tmp/sample-task')
            self.assertTrue((root / '.agent-tmp/sample-task').is_dir())

            # Idempotent: does not duplicate /.agent-tmp/ entry
            ok2, rel2 = init_agent_tmp.init_agent_tmp(root, task='second-task')
            self.assertTrue(ok2, rel2)
            exclude = (root / '.git/info/exclude').read_text(encoding='utf-8').splitlines()
            self.assertEqual(sum(1 for line in exclude if line.strip() == '/.agent-tmp/'), 1)

            # Invalid slug rejected
            ok3, _ = init_agent_tmp.init_agent_tmp(root, task='../escape')
            self.assertFalse(ok3)

            # --check-only now passes
            ok4, rel4 = init_agent_tmp.init_agent_tmp(root, check_only=True)
            self.assertTrue(ok4, rel4)
            self.assertEqual(rel4, '.agent-tmp')

    def test_check_instructions_detects_limits_broken_links_and_skill_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'docs').mkdir()
            (root / 'docs/guide.md').write_text('# Guide\n', encoding='utf-8')
            (root / 'AGENTS.md').write_text(
                '# Rules\n[ok](docs/guide.md)\n```\n[ignored](missing.md)\n```\n',
                encoding='utf-8',
            )
            skill_dir = root / '.agents/skills/demo-skill'
            skill_dir.mkdir(parents=True)
            (skill_dir / 'SKILL.md').write_text(
                '---\nname: demo-skill\ndescription: Demo skill.\n---\n# Body\n',
                encoding='utf-8',
            )
            ok_report = check_instructions.inspect_project(root)
            self.assertTrue(ok_report['ok'], ok_report['errors'])

            # Introduce oversized rule, broken link, and invalid skill name
            (root / 'GEMINI.md').write_text('[bad](docs/nope.md)\n' + ('a' * 24001), encoding='utf-8')
            bad_skill = root / '.agents/skills/bad-skill'
            bad_skill.mkdir(parents=True)
            (bad_skill / 'SKILL.md').write_text(
                '---\nname: mismatch\ndescription: ""\n---\n# Body\n',
                encoding='utf-8',
            )
            bad_report = check_instructions.inspect_project(root)
            self.assertFalse(bad_report['ok'])
            joined = '\n'.join(bad_report['errors'])
            self.assertIn('exceeds 24000-byte limit', joined)
            self.assertIn('broken relative link', joined)
            self.assertIn('does not match directory', joined)
            self.assertIn('missing non-empty description', joined)

    def test_check_instructions_passes_on_this_repository(self):
        report = check_instructions.inspect_project(ROOT)
        self.assertTrue(report['ok'], report['errors'])


if __name__ == '__main__':
    unittest.main()
