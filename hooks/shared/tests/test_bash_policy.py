import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "bash-policy.py"
MAIN = runpy.run_path(str(SCRIPT))["main"]


class BashPolicyTests(unittest.TestCase):
    def invoke(self, command, agent=None, rewritten=None, mode=None, rtk_exit=0, turn_id=None, cwd=None):
        argv = [str(SCRIPT)]
        if mode:
            argv.append(mode)
        if agent:
            argv.extend(["--agent", agent])
        tool_input = {"command": command, "description": "Fixture", "timeout": 1000}
        payload = {"tool_name": "Bash", "tool_input": tool_input}
        if cwd is not None:
            payload["cwd"] = str(cwd)
        if turn_id is not None:
            payload["turn_id"] = turn_id
        rtk_output = {} if rewritten is None else {
            "hookSpecificOutput": {"updatedInput": {"command": rewritten}}
        }
        run = subprocess.run

        def run_with_rtk_stub(argv, **kwargs):
            if argv[0] == "git":
                return run(argv, **kwargs)
            self.assertEqual(argv[1:], ["hook", "claude"])
            return subprocess.CompletedProcess(argv, rtk_exit, json.dumps(rtk_output), "")

        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", argv),
            patch.object(sys, "stdin", io.StringIO(json.dumps(payload))),
            patch("pathlib.Path.is_file", return_value=True),
            patch("os.access", return_value=True),
            patch("subprocess.run", side_effect=run_with_rtk_stub),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            try:
                MAIN()
                status = 0
            except SystemExit as error:
                status = error.code
        return status, stdout.getvalue(), stderr.getvalue()

    def assert_rewrite(self, agent, rewritten=None, rtk_exit=0):
        status, stdout, stderr = self.invoke(
            "npm run build", agent, rewritten, rtk_exit=rtk_exit
        )
        self.assertEqual((status, stderr), (0, ""))
        output = json.loads(stdout)["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "PreToolUse")
        self.assertEqual(output["updatedInput"], {
            "command": rewritten if rewritten and not rtk_exit else "pnpm run build",
            "description": "Fixture",
            "timeout": 1000,
        })
        if agent == "codex":
            self.assertEqual(output.get("permissionDecision"), "allow")
        else:
            self.assertNotIn("permissionDecision", output)

    def test_npm_rewrite_and_claude_permissions(self):
        for agent in (None, "claude", "codex"):
            with self.subTest(agent=agent):
                self.assert_rewrite(agent)

    def test_codex_payload_without_agent_flag(self):
        status, stdout, stderr = self.invoke("npm run build", turn_id="codex-turn")
        self.assertEqual((status, stderr), (0, ""))
        output = json.loads(stdout)["hookSpecificOutput"]
        self.assertEqual(output["updatedInput"]["command"], "pnpm run build")
        self.assertEqual(output.get("permissionDecision"), "allow")

    def test_explicit_agent_takes_precedence(self):
        status, stdout, stderr = self.invoke("npm run build", "claude", turn_id="codex-turn")
        self.assertEqual((status, stderr), (0, ""))
        self.assertNotIn("permissionDecision", json.loads(stdout)["hookSpecificOutput"])

    def test_rtk_rewrite(self):
        for agent in ("claude", "codex"):
            with self.subTest(agent=agent):
                self.assert_rewrite(agent, "rtk pnpm run build")

    def test_rtk_failure_keeps_npm_rewrite(self):
        self.assert_rewrite("codex", "ignored", rtk_exit=1)

    def test_unchanged_command_has_no_permission_decision(self):
        for agent in ("claude", "codex"):
            with self.subTest(agent=agent):
                self.assertEqual(self.invoke("echo hello", agent), (0, "", ""))

    def assert_policy(self, *, allowed=(), blocked=(), cwd=None):
        for agent in ("claude", "codex"):
            for command in (*allowed, *blocked):
                with self.subTest(agent=agent, command=command):
                    status, stdout, stderr = self.invoke(command, agent, cwd=cwd)
                    if command in blocked:
                        self.assertEqual((status, stdout), (2, ""))
                        self.assertIn("BLOCKED:", stderr)
                    else:
                        self.assertEqual((status, stdout, stderr), (0, "", ""))

    def test_ordinary_git(self):
        self.assert_policy(allowed=(
            "git push", "git push -u origin feature", "git pull", "git fetch",
            "git commit -m 'git rebase'", "git merge topic", "git switch feature",
            "git checkout feature/login", "git checkout -b feature/login main",
            "git branch topic", "git stash", "git stash pop", "git stash push -m clear",
            "git cherry-pick topic", "git revert HEAD", "git reset --soft HEAD~1",
            "git reset --mixed HEAD", "git restore --staged .", "git restore -S -- file",
            "git clean -n", "git clean -nfdx", "git clean --force --dry-run",
        ))

    def test_rebase_and_amend(self):
        self.assert_policy(allowed=("git rebase -i main", "git commit --amend --no-edit"))

    def test_local_branch_and_tag_deletion(self):
        self.assert_policy(allowed=(
            "git branch -d topic", "git branch -D topic", "git branch --delete topic",
            "git tag -d v1", "git tag --delete v1",
        ))

    def test_history_destruction(self):
        self.assert_policy(
            allowed=("git gc", "git reflog show", "git update-ref refs/heads/topic HEAD"),
            blocked=(
                "git reflog expire --all", "git reflog delete HEAD@{1}",
                "git gc --prune=now", "git filter-branch HEAD", "git filter-repo",
                "git update-ref -d refs/heads/topic",
            ),
        )

    def test_github_deletion_and_forced_ref_update(self):
        self.assert_policy(
            allowed=(
                "gh repo view", "gh api -X GET repos/a/b/git/refs",
                "gh api repos/a/b/git/refs/heads/topic -F force=false",
                "gh api repos/a/b/issues -f title=force",
            ),
            blocked=(
                "gh repo delete a/b --yes", "gh api -X DELETE repos/a/b",
                "gh api repos/a/b --method=DELETE", "gh api -XDELETE repos/a/b",
                "gh api repos/a/b/git/refs/heads/main -F force=true",
                "gh api -X PATCH /repos/a/b/git/refs/heads/work --field=force=true",
                "gh api repos/a/b/git/refs/heads/work -fforce=true",
            ),
        )

    def repo(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1"))
        self.git(root, "init", "-q", "-b", "main")
        (root / "file").write_text("original")
        (root / ".gitignore").write_text("ignored\n")
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "base")
        return root

    def git(self, root, *args):
        subprocess.run(["git", "-C", str(root), "-c", "user.name=Test",
                        "-c", "user.email=test@example.com", *args], check=True)

    def test_working_tree_protection(self):
        root = self.repo()
        commands = (
            "git reset --hard", "git checkout -qf main", "git switch --discard-changes main",
            "git checkout file", "git checkout -- file", "git checkout HEAD file", "git checkout .",
            "git restore file", "git restore .", "git restore --staged --worktree file",
            "git restore -SW file", "git stash drop", "git stash clear",
        )
        self.assert_policy(cwd=root, allowed=commands)
        (root / "file").write_text("modified")
        self.git(root, "add", "file")
        (root / "main").write_text("branch and file")
        self.assert_policy(cwd=root, blocked=commands, allowed=(
            "git checkout main", "git checkout main --", "git restore --staged file",
            "git reset --mixed HEAD", "git switch topic",
        ))

    def test_git_directory_and_missing_context(self):
        root = self.repo()
        other = self.repo()
        (other / "untracked").touch()
        prefix = f'git -C "{root}" -C "../{other.name}"'
        self.assert_policy(
            cwd=root,
            allowed=(f'git -C "{root}" restore .',),
            blocked=(f"{prefix} reset --hard", f"git -C{other} checkout file",
                     f"cd {other} && git restore .", "git -C missing reset --hard"),
        )

    def test_force_remove_uses_target_worktree(self):
        root = self.repo()
        other = root / "linked"
        self.git(root, "worktree", "add", "-q", "--detach", str(other))
        commands = ("git worktree remove --force linked", f"git worktree remove -f {other}")
        self.assert_policy(cwd=root, allowed=commands)
        (other / "file").write_text("modified")
        self.assert_policy(cwd=root, blocked=commands, allowed=("git worktree remove linked",))

    def test_clean_only_protects_files_at_risk(self):
        root = self.repo()
        (root / "file").write_text("modified")
        (root / "empty").mkdir()
        self.assert_policy(cwd=root, allowed=("git clean -f", "git clean -fd", "git clean -fdx"))
        (root / "cache").mkdir()
        (root / "cache" / "ignored").touch()
        self.assert_policy(cwd=root, allowed=("git clean -fd",), blocked=("git clean -fdx", "git clean -fX"))
        (root / "untracked").touch()
        self.assert_policy(
            cwd=root, allowed=("git clean -nfdx",),
            blocked=("git clean -f", "git clean -fd", "git clean -fdx", "git clean --force"),
        )

    def test_forced_branch_creation_preserves_reachable_tips(self):
        root = self.repo()
        self.git(root, "branch", "topic")
        commands = ("git checkout -B topic", "git switch -Ctopic", "git switch --force-create=topic")
        self.assert_policy(cwd=root, allowed=commands + ("git checkout -B new", "git switch -C new"))
        self.git(root, "switch", "-q", "topic")
        self.git(root, "commit", "-qm", "unique", "--allow-empty")
        self.git(root, "switch", "-q", "main")
        self.assert_policy(cwd=root, blocked=commands)
        self.git(root, "branch", "backup", "topic")
        self.git(root, "switch", "-q", "backup")
        self.git(root, "commit", "-qm", "descendant", "--allow-empty")
        self.assert_policy(cwd=root, allowed=commands)

    def test_lease_with_includes_protects_main(self):
        root = self.repo()
        push = "git push --force-with-lease --force-if-includes"
        self.assert_policy(
            cwd=root,
            allowed=(f"{push} origin topic", f"{push} origin HEAD:refs/heads/topic"),
            blocked=(push, f"{push} origin HEAD", f"{push} origin main",
                     f"{push} origin topic:main", f"{push} origin refs/heads/main",
                     f"{push} --all origin", f"{push} origin topic HEAD:main"),
        )
        self.git(root, "switch", "-qc", "topic")
        self.assert_policy(cwd=root, allowed=(push, f"{push} origin HEAD"),
                           blocked=(f"{push} origin HEAD:main",))
        self.git(root, "config", "remote.origin.push", "HEAD:main")
        self.assert_policy(cwd=root, blocked=(f"{push} origin", push))

    def test_force_respects_configured_destinations(self):
        root = self.repo()
        self.git(root, "switch", "-qc", "topic")
        push = "git push --force-with-lease --force-if-includes"
        self.git(root, "config", "push.default", "upstream")
        self.git(root, "config", "branch.topic.remote", "origin")
        self.git(root, "config", "branch.topic.merge", "refs/heads/main")
        self.assert_policy(cwd=root, blocked=(push,), allowed=(f"{push} origin topic",))
        self.git(root, "config", "remote.origin.push", "refs/heads/topic:refs/heads/main")
        self.assert_policy(
            cwd=root,
            blocked=(f"{push} origin topic", f"{push} origin refs/heads/topic", f"{push} origin HEAD"),
            allowed=(f"{push} origin topic:topic", f"{push} origin other"),
        )

    def test_lease_without_includes(self):
        self.assert_policy(blocked=(
            "git push --force-with-lease origin topic",
            "git push --force-with-lease=topic:abc123 origin topic",
            "git push --force-with-lease --no-force-if-includes origin topic",
        ))

    def test_unconditional_force_and_mirror(self):
        self.assert_policy(blocked=(
            "git push --force origin topic", "git push -uf origin topic",
            "git push --force-with-lease --force-if-includes -f origin topic",
            "git push origin +topic", "git push origin +HEAD:refs/heads/topic",
            "git push --mirror", "git push --prune origin",
        ))

    def test_remote_deletion_requires_known_branch_other_than_main_and_preprod(self):
        root = self.repo()
        self.git(root, "update-ref", "refs/remotes/origin/done", "HEAD")
        self.git(root, "update-ref", "refs/remotes/origin/other", "HEAD")
        self.git(root, "commit", "-qm", "merged", "--allow-empty")
        self.git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.git(root, "update-ref", "refs/remotes/origin/preprod", "HEAD")
        self.git(root, "commit", "-qm", "pending", "--allow-empty")
        self.git(root, "update-ref", "refs/remotes/origin/wip", "HEAD")
        self.assert_policy(
            cwd=root,
            allowed=("git push --delete origin done", "git push origin :done",
                     "git push --delete done", "git push origin :refs/heads/done",
                     "git push origin --delete done other", "git push origin :done :other",
                     "git push --delete origin wip", "git push origin :wip",
                     "git push origin -d done wip"),
            blocked=("git push origin :missing", "git push origin -d done missing",
                     "git push origin :main", "git push origin --delete main",
                     "git push origin :refs/heads/main", "git push origin :heads/main",
                     "git push origin :preprod", "git push origin --delete preprod",
                     "git push --delete preprod", "git push origin :refs/heads/preprod",
                     "git push origin :heads/preprod", "git push origin -d done preprod",
                     'git push origin ":$branch"',
                     "git push other :done", "git push origin :refs/tags/done"),
        )
        self.assert_policy(
            cwd=self.repo(),
            allowed=(f'git -C "{root}" push origin -d done', f'git -C "{root}" push origin :done :wip'),
            blocked=("git push origin -d done",),
        )

    def test_git_blocked_before_and_after_rewrite(self):
        for agent in ("claude", "codex"):
            for command, rewritten in (
                ("npm run build && git push -f", None),
                ("git push --mirror", "echo hello"),
                ("echo hello", "rtk git push --force"),
            ):
                with self.subTest(agent=agent, command=command, rewritten=rewritten):
                    status, stdout, stderr = self.invoke(command, agent, rewritten)
                    self.assertEqual((status, stdout), (2, ""))
                    self.assertIn("disabled by your hook policy", stderr)

    def test_existing_wrapper_modes(self):
        status, stdout, stderr = self.invoke("npm test", mode="npm")
        self.assertEqual((status, stderr), (0, ""))
        self.assertEqual(
            json.loads(stdout)["hookSpecificOutput"]["updatedInput"]["command"],
            "pnpm test",
        )
        self.assertEqual(self.invoke("git status", mode="git"), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
