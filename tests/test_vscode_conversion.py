from __future__ import annotations

import json
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_CREATOR = ROOT / "skills" / "skill-creator" / "scripts"
SDD = ROOT / "skills" / "subagent-driven-development" / "scripts"


def run(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, cwd=cwd, text=True, encoding="utf-8", capture_output=True)
    if result.returncode:
        raise AssertionError(f"{args[0]} exited {result.returncode}:\n{result.stderr}")
    return result


class VSCodeConversionTests(unittest.TestCase):
    def test_validator_rejects_removed_skill_references(self) -> None:
        spec = importlib.util.spec_from_file_location("catalog_validator", ROOT / "scripts" / "validate_skill_catalog.py")
        assert spec is not None and spec.loader is not None
        validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validator)
        with tempfile.TemporaryDirectory() as temp:
            validator.ROOT = Path(temp)
            skill = Path(temp) / "skills" / "example"
            skill.mkdir(parents=True)
            for removed in ("playwright-cli", "accessibility", "accessibility-compliance", "fixing-motion-performance", "animation-performance", "frontend-debug-workflow", "frontend-task-preflight", "Frontend Debug", "Frontend Task Preflight", "Frontend Researcher", "Frontend Plan Reviewer"):
                with self.subTest(removed=removed):
                    (skill / "SKILL.md").write_text(f"Route this task to `{removed}`.\n", encoding="utf-8")
                    errors: list[str] = []
                    validator.validate_runtime_terms(Path(temp) / "skills", errors)
                    self.assertEqual(1, len(errors))

    def test_catalog_validator(self) -> None:
        result = run(sys.executable, "scripts/validate_skill_catalog.py")
        self.assertIn("56 skills, 10 custom agents, 2 instruction files", result.stdout)

    def test_skill_creator_validates_local_frontmatter_and_packages_from_another_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            working = Path(temp)
            skill = working / "技能" / "example-skill"
            skill.mkdir(parents=True)
            content = (
                "---\nname: example-skill\ndescription: 檢查繁體中文技能。\n"
                "argument-hint: '[files]'\nuser-invocable: false\n"
                "disable-model-invocation: true\ncontext: fork\n---\n\nCheck the supplied files.\n"
            )
            (skill / "SKILL.md").write_text(content, encoding="utf-8")
            result = run(sys.executable, str(SKILL_CREATOR / "quick_validate.py"), str(skill), cwd=working)
            self.assertIn("Skill is valid!", result.stdout)
            output = working / "packages"
            run(sys.executable, str(SKILL_CREATOR / "package_skill.py"), str(skill), str(output), cwd=working)
            with zipfile.ZipFile(output / "example-skill.skill") as archive:
                self.assertEqual((skill / "SKILL.md").read_bytes(), archive.read("example-skill/SKILL.md"))

    def test_skill_creator_rejects_invalid_local_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            skill = Path(temp) / "example-skill"
            skill.mkdir()
            for fields in (
                'user-invocable: "false"',
                'disable-model-invocation: "true"',
                "argument-hint: [files]",
                "context: inline",
                "model: invented-model",
            ):
                with self.subTest(fields=fields):
                    (skill / "SKILL.md").write_text(
                        f"---\nname: example-skill\ndescription: Check files.\n{fields}\n---\nCheck files.\n",
                        encoding="utf-8",
                    )
                    result = subprocess.run(
                        [sys.executable, str(SKILL_CREATOR / "quick_validate.py"), str(skill)],
                        text=True, encoding="utf-8", capture_output=True,
                    )
                    self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                    self.assertNotIn("Traceback", result.stderr)

    @unittest.skipUnless(shutil.which("bash"), "bash is required")
    def test_installer_supports_core_and_full_skill_profiles(self) -> None:
        # Keep the Bash fixture inside the writable checkout so sandboxed Windows
        # runs do not fail while Git Bash crosses into the host temp directory.
        with tempfile.TemporaryDirectory(prefix=".installer-test-", dir=ROOT) as temp:
            target = Path(temp) / ".copilot"
            retired = ("webapp-testing", "playwright-cli", "playwright-best-practices", "browser-testing-with-devtools", "accessibility", "accessibility-compliance", "fixing-motion-performance", "animation-performance", "frontend-debug-workflow", "frontend-task-preflight")
            for name in retired:
                old = target / "skills" / name
                old.mkdir(parents=True)
                (old / "SKILL.md").write_text("old catalog entry\n", encoding="utf-8")
            retired_agents = ("frontend-debug.agent.md", "frontend-task-preflight.agent.md", "frontend-researcher.agent.md", "frontend-plan-reviewer.agent.md")
            agent_dir = target / "agents"
            agent_dir.mkdir()
            for name in retired_agents:
                (agent_dir / name).write_text("old catalog agent\n", encoding="utf-8")
            custom_agent = agent_dir / "personal-customization.agent.md"
            custom_agent.write_text("personal agent\n", encoding="utf-8")
            custom = target / "skills" / "personal-customization"
            custom.mkdir()
            (custom / "keep.txt").write_text("keep\n", encoding="utf-8")
            installer = (ROOT / "scripts" / "install-vscode-chat.sh").as_posix()
            run("bash", installer, "--target", target.as_posix())
            skills = sum((path / "SKILL.md").is_file() for path in (target / "skills").iterdir() if path.is_dir())
            agents = len(list((target / "agents").glob("*.agent.md")))
            instructions = len(list((target / "instructions").glob("*.instructions.md")))
            self.assertEqual((28, 11, 2), (skills, agents, instructions))
            self.assertTrue((target / "skills" / "frontend-ui-engineering" / "SKILL.md").is_file())
            self.assertFalse((target / "skills" / "ant-design").exists())

            run("bash", installer, "--target", target.as_posix(), "--skills", "all")
            skills = sum((path / "SKILL.md").is_file() for path in (target / "skills").iterdir() if path.is_dir())
            self.assertEqual(56, skills)
            pr_template = Path("skills/azure-devops-create-pr/assets/pr-description.md")
            self.assertEqual(
                (ROOT / pr_template).read_bytes(),
                (target / pr_template).read_bytes(),
            )
            self.assertTrue((custom / "keep.txt").is_file())
            self.assertEqual("personal agent\n", custom_agent.read_text(encoding="utf-8"))
            for name in retired:
                self.assertFalse((target / "skills" / name).exists())
            for name in ("antd", "writing-skills", "tailwind-design-system"):
                self.assertFalse((target / "skills" / name).exists())
            for name in retired_agents:
                self.assertFalse((agent_dir / name).exists())

    def test_staged_commit_message_returns_ordered_candidates(self) -> None:
        text = (ROOT / "skills" / "frontend-staged-commit-message" / "SKILL.md").read_text(encoding="utf-8")
        for required in (
            "Output at least five English candidates by default",
            "Before the candidates, provide a short explanation in the user's language",
            "Why these candidates",
            "Commit candidates",
            "Keep every candidate to one line and order them from simple to detailed",
            "1. **Simple**",
            "5. **Most detailed**",
        ):
            self.assertIn(required, text)
        self.assertNotIn("Output exactly one English line", text)

    @unittest.skipUnless(shutil.which("bash"), "bash is required")
    def test_review_extension_install_is_explicit_and_uses_the_packaged_vsix(self) -> None:
        with tempfile.TemporaryDirectory(prefix=".installer-test-", dir=ROOT) as temp:
            fixture = Path(temp)
            source = fixture / "source"
            for directory in ("scripts", "skills/demo", "agents", "instructions", "extensions/frontend-review-dispatcher", "bin"):
                (source / directory).mkdir(parents=True)
            shutil.copy2(ROOT / "scripts/install-vscode-chat.sh", source / "scripts/install-vscode-chat.sh")
            (source / "skills/demo/SKILL.md").write_text("---\nname: demo\ndescription: fixture\n---\nDemo\n", encoding="utf-8")
            (source / "skills/SKILLS_MANIFEST.md").write_text("| Local | demo | core | fixture |\n", encoding="utf-8")
            log = fixture / "code-arguments.txt"
            code = source / "bin/code"
            code.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$@" >> "$DISPATCH_INSTALL_LOG"\n', encoding="utf-8")
            code.chmod(0o755)
            env = dict(os.environ, DISPATCH_INSTALL_LOG=log.as_posix())
            env["PATH"] = str(source / "bin") + os.pathsep + env.get("PATH", "")
            target = fixture / "target"
            installer = source / "scripts/install-vscode-chat.sh"

            def install(*options: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["bash", installer.as_posix(), "--target", target.as_posix(), *options],
                    text=True, encoding="utf-8", capture_output=True, env=env,
                )

            self.assertEqual(0, install().returncode)
            self.assertFalse(log.exists())
            missing = install("--install-review-extension")
            self.assertEqual(1, missing.returncode)
            self.assertIn("Build the review VSIX first", missing.stderr)
            (source / "extensions/frontend-review-dispatcher/frontend-review-dispatcher.vsix").write_bytes(b"vsix fixture")
            self.assertEqual(0, install("--install-review-extension", "--dry-run").returncode)
            self.assertFalse(log.exists())
            installed = install("--install-review-extension")
            self.assertEqual(0, installed.returncode, installed.stdout + installed.stderr)
            args = log.read_text(encoding="utf-8").splitlines()
            self.assertEqual("--install-extension", args[0])
            self.assertTrue(args[1].endswith("/extensions/frontend-review-dispatcher/frontend-review-dispatcher.vsix"))

    def test_skill_creator_resumable_loop_and_holdout_blinding(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            eval_path = temp_path / "eval.json"
            state_path = temp_path / "state.json"
            eval_path.write_text(
                json.dumps(
                    [
                        {"query": "review staged frontend diff", "should_trigger": True},
                        {"query": "audit branch UI changes", "should_trigger": True},
                        {"query": "write a poem", "should_trigger": False},
                        {"query": "explain DNS", "should_trigger": False},
                    ]
                ),
                encoding="utf-8",
            )
            run(
                sys.executable,
                str(SKILL_CREATOR / "run_loop.py"),
                "init",
                "--eval-set",
                str(eval_path),
                "--skill-path",
                str(ROOT / "skills" / "frontend-staged-review-workflow"),
                "--state",
                str(state_path),
                "--holdout",
                "0.5",
            )
            state = json.loads(state_path.read_text(encoding="utf-8"))
            expected = {item["query"]: item["should_trigger"] for item in state["eval_set"]}

            for split in ("train", "test"):
                observations = [
                    {
                        "query": query,
                        "selected_skill": state["skill_name"] if expected[query] else None,
                        "reason": "fixture",
                    }
                    for query in state[f"{split}_queries"]
                ]
                observations_path = temp_path / f"{split}.json"
                observations_path.write_text(json.dumps(observations), encoding="utf-8")
                run(
                    sys.executable,
                    str(SKILL_CREATOR / "run_loop.py"),
                    "score",
                    "--state",
                    str(state_path),
                    "--split",
                    split,
                    "--observations",
                    str(observations_path),
                )

            prompt_path = temp_path / "optimizer.md"
            run(
                sys.executable,
                str(SKILL_CREATOR / "run_loop.py"),
                "prompt",
                "--state",
                str(state_path),
                "--output",
                str(prompt_path),
            )
            prompt = prompt_path.read_text(encoding="utf-8")
            for query in state["test_queries"]:
                self.assertNotIn(query, prompt)

            report_path = temp_path / "report.html"
            run(
                sys.executable,
                str(SKILL_CREATOR / "generate_report.py"),
                str(state_path),
                "--output",
                str(report_path),
            )
            self.assertIn("Best Score", report_path.read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("bash") and shutil.which("git"), "bash and git are required")
    def test_sdd_helpers_capture_tracked_and_untracked_worktree_changes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            run("git", "init", "-q", cwd=repo)
            run("git", "config", "user.email", "test@example.invalid", cwd=repo)
            run("git", "config", "user.name", "Test", cwd=repo)
            (repo / "plan.md").write_text("# Plan\n\n## Task 1: change files\n\nEdit app.txt and add new.txt.\n", encoding="utf-8")
            (repo / "app.txt").write_text("before\n", encoding="utf-8")
            run("git", "add", "plan.md", "app.txt", cwd=repo)
            run("git", "commit", "-qm", "initial", cwd=repo)
            base = run("git", "rev-parse", "HEAD", cwd=repo).stdout.strip()
            (repo / "app.txt").write_text("after\n", encoding="utf-8")
            (repo / "new.txt").write_text("new content\n", encoding="utf-8")

            run("bash", (SDD / "sdd-workspace").as_posix(), "plan.md", cwd=repo)
            run("bash", (SDD / "task-brief").as_posix(), "plan.md", "1", cwd=repo)
            run("bash", (SDD / "review-package").as_posix(), "plan.md", base, "WORKTREE", cwd=repo)

            workspace = repo / ".copilot-workflows" / "sdd" / "plan"
            self.assertTrue((workspace / "task-1-brief.md").is_file())
            packages = list(workspace.glob("review-*.diff"))
            self.assertEqual(1, len(packages))
            review = packages[0].read_text(encoding="utf-8")
            self.assertIn("+after", review)
            self.assertIn("+new content", review)

            empty_range = subprocess.run(
                ["bash", (SDD / "review-package").as_posix(), "plan.md", base, base],
                cwd=repo, capture_output=True,
            )
            self.assertEqual(3, empty_range.returncode, empty_range.stderr.decode("utf-8"))
            unrelated = run("git", "commit-tree", "HEAD^{tree}", "-m", "unrelated root", cwd=repo).stdout.strip()
            unrelated_range = subprocess.run(
                ["bash", (SDD / "review-package").as_posix(), "plan.md", base, unrelated],
                cwd=repo, capture_output=True,
            )
            self.assertEqual(3, unrelated_range.returncode, unrelated_range.stderr.decode("utf-8"))

    @unittest.skipUnless(shutil.which("bash") and shutil.which("git"), "bash and git are required")
    def test_sdd_workspace_disambiguates_plan_names(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            run("git", "init", "-q", cwd=repo)
            base = repo / ".copilot-workflows" / "sdd"
            base.mkdir(parents=True)
            ignore = base / ".gitignore"
            ignore.write_text("# keep local policy\n*.tmp\n", encoding="utf-8")
            for parent in ("alpha", "beta"):
                (repo / parent).mkdir()
                (repo / parent / "plan.md").write_text("# Plan\n", encoding="utf-8")
            helper = (SDD / "sdd-workspace").as_posix()
            first = run("bash", helper, "alpha/plan.md", cwd=repo).stdout.strip()
            second = run("bash", helper, "beta/plan.md", cwd=repo).stdout.strip()
            self.assertNotEqual(first, second)
            self.assertEqual(first, run("bash", helper, "alpha/../alpha/plan.md", cwd=repo).stdout.strip())
            self.assertEqual("# keep local policy\n*.tmp\n", ignore.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
