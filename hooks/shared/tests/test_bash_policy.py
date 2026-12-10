import contextlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "bash-policy.py"
MAIN = runpy.run_path(str(SCRIPT))["main"]


class BashPolicyTests(unittest.TestCase):
    def invoke(self, command, agent=None, rewritten=None, mode=None, rtk_exit=0, turn_id=None):
        argv = [str(SCRIPT)]
        if mode:
            argv.append(mode)
        if agent:
            argv.extend(["--agent", agent])
        tool_input = {"command": command, "description": "Fixture", "timeout": 1000}
        payload = {"tool_name": "Bash", "tool_input": tool_input}
        if turn_id is not None:
            payload["turn_id"] = turn_id
        rtk_output = {} if rewritten is None else {
            "hookSpecificOutput": {"updatedInput": {"command": rewritten}}
        }
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", argv),
            patch.object(sys, "stdin", io.StringIO(json.dumps(payload))),
            patch("pathlib.Path.is_file", return_value=True),
            patch("os.access", return_value=True),
            patch("subprocess.run", return_value=subprocess.CompletedProcess(
                [], rtk_exit, json.dumps(rtk_output), ""
            )),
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

    def test_git_blocked_before_and_after_rewrite(self):
        for agent in ("claude", "codex"):
            for command, rewritten in (
                ("git push", None),
                ("npm run build && git push", None),
                ("git reset --hard", None),
                ("echo hello", "git push"),
            ):
                with self.subTest(agent=agent, command=command, rewritten=rewritten):
                    with patch.object(sys, "platform", "darwin"):
                        status, stdout, stderr = self.invoke(command, agent, rewritten)
                    self.assertEqual((status, stdout), (2, ""))
                    self.assertIn("disabled by your hook policy", stderr)

    def test_linux_vps_allows_push_but_not_destruction(self):
        for agent in ("claude", "codex"):
            with self.subTest(agent=agent), patch.object(sys, "platform", "linux"):
                self.assertEqual(self.invoke("git push", agent)[0], 0)
                self.assertEqual(self.invoke("git push origin main", agent)[0], 0)
                status, _, stderr = self.invoke("git reset --hard", agent)
                self.assertEqual(status, 2)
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
