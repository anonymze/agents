#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys


def deny(message):
    print("BLOCKED: " + message, file=sys.stderr)
    raise SystemExit(2)


# Suppressions catastrophiques : effacer ces chemins casse la machine ou le
# compte. Le menage courant (node_modules, dist, .next, /tmp/...) reste permis.
PROTECTED_PATHS = {
    "/", "/bin", "/boot", "/dev", "/etc", "/home", "/lib", "/lib32", "/lib64",
    "/media", "/mnt", "/opt", "/proc", "/root", "/run", "/sbin", "/srv", "/sys",
    "/usr", "/var", "/Applications", "/Library", "/System", "/Users", "/Volumes",
}


def protected_target(argument):
    """Vrai si l'argument vise la racine, un dossier systeme ou le dossier personnel."""
    target = argument.rstrip("*")
    if target in {"~", "$HOME", "${HOME}"}:
        return True
    target = os.path.expandvars(os.path.expanduser(target))
    if not target.startswith("/"):
        return False
    normalized = os.path.normpath(target)
    if normalized != "/":
        normalized = normalized.rstrip("/")
    return normalized in PROTECTED_PATHS or normalized == os.path.normpath(os.path.expanduser("~"))


def check_command(command):
    lines = []
    delimiters = []
    for line in command.splitlines(keepends=True):
        if delimiters:
            delimiter, strip_tabs = delimiters[0]
            candidate = line.rstrip("\r\n")
            if (candidate.lstrip("\t") if strip_tabs else candidate) == delimiter:
                delimiters.pop(0)
            continue
        lines.append(line)
        for match in re.finditer(r"(?<!<)<<(-?)\s*(?:'([^']+)'|\"([^\"]+)\"|([A-Za-z_][A-Za-z0-9_]*))", line):
            delimiters.append((next(group for group in match.groups()[1:] if group is not None), bool(match[1])))
    command = "".join(lines)
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    segments = [[]]
    try:
        for token in lexer:
            if token and all(c in ";&|()\n" for c in token):
                segments.append([])
            else:
                segments[-1].append(token)
    except ValueError:
        deny("Cannot parse shell command; use a simple command.")
    for words in segments:
        while words and (re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", words[0]) or words[0] in {"env", "command", "sudo", "rtk", "exec", "then", "do", "!"}):
            words = words[1:]
        if words and os.path.basename(words[0]) in {"bash", "sh", "zsh"}:
            for index, argument in enumerate(words[1:], 1):
                if argument.startswith("-") and "c" in argument and index + 1 < len(words):
                    check_command(words[index + 1])
                    break
        if words and os.path.basename(words[0]) == "rm":
            for argument in words[1:]:
                if argument.startswith("-"):
                    continue
                if protected_target(argument):
                    deny("Refusing to delete a protected path (" + argument + "). Do it by hand if you really mean it.")
        if not words or os.path.basename(words[0]) != "git":
            continue
        args = words[1:]
        while args and args[0].startswith("-"):
            option = args.pop(0)
            if option in {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--super-prefix"} and args:
                args.pop(0)
        if not args:
            continue
        subcommand, *args = args
        flags = [a for a in args if a.startswith("-")]
        # push goes through on the Linux VPS, where the agent asks first in the conversation (vps.md); what destroys
        # work stays blocked everywhere
        dangerous = (
            subcommand == "push" and sys.platform != "linux"
            or subcommand == "reset" and "--hard" in args
            or subcommand == "clean" and any(a == "--force" or a.startswith("-") and not a.startswith("--") and "f" in a for a in flags)
            or subcommand == "branch" and (any("D" in a for a in flags if not a.startswith("--")) or "--delete" in args and "--force" in args)
            or subcommand in {"checkout", "restore"} and "." in args
        )
        if dangerous:
            deny("This Git operation is disabled by your hook policy (" + subcommand + ").")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", default="all")
    parser.add_argument("--agent", choices=("claude", "codex"))
    args = parser.parse_args()
    mode = args.mode
    try:
        data = json.load(sys.stdin)
    except (ValueError, UnicodeError):
        return
    if not isinstance(data, dict) or not isinstance(data.get("tool_input"), dict):
        return
    agent = args.agent or ("codex" if isinstance(data.get("turn_id"), str) else "claude")
    tool_input = data["tool_input"]
    original = tool_input.get("command")
    if not isinstance(original, str):
        return
    if mode in {"all", "git"}:
        check_command(original)
    if mode == "git":
        return
    command = original
    if re.match(r"^\s*npm(?:\s|$)", command):
        # Only translate commands with the same pnpm spelling and semantics.
        match = re.match(r"^(\s*)npm(\s+)(run|test|start)(?=\s|$)", command)
        if match:
            command = command[:match.start() + len(match[1])] + "pnpm" + command[match.start() + len(match[1]) + 3:]
        elif re.fullmatch(r"\s*npm\s+(?:install|i)\s*", command):
            command = "pnpm install"
        else:
            deny("Use an explicit pnpm command; this npm command cannot be translated safely. For npm ci, use pnpm install --frozen-lockfile only with a pnpm lockfile.")
    data["tool_input"] = {**tool_input, "command": command}
    rtk = Path.home() / ".local/bin/rtk"
    if mode == "all" and rtk.is_file() and os.access(rtk, os.X_OK):
        try:
            result = subprocess.run([str(rtk), "hook", "claude"], input=json.dumps(data), text=True, capture_output=True, timeout=5)
            if result.returncode == 0 and result.stdout.strip():
                output = json.loads(result.stdout)
                rewritten = output.get("hookSpecificOutput", {}).get("updatedInput", {}).get("command")
                if isinstance(rewritten, str):
                    command = rewritten
        except (OSError, ValueError, AttributeError, subprocess.TimeoutExpired):
            pass
    if mode == "all":
        check_command(command)
    if command != original:
        output = {"hookEventName": "PreToolUse", "updatedInput": {**tool_input, "command": command}}
        if agent == "codex":
            output["permissionDecision"] = "allow"
        print(json.dumps({"hookSpecificOutput": output}))


if __name__ == "__main__":
    main()
