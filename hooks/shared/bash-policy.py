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


def check_gh(args):
    while args and args[0].startswith("-"):
        option = args.pop(0)
        if option in {"-R", "--repo", "--hostname"} and args:
            args.pop(0)
    if args[:2] == ["repo", "delete"]:
        deny("GitHub repository deletion is disabled.")
    if args[:1] != ["api"]:
        return
    fields = iter(args[1:])
    refs = force = False
    for word in fields:
        if word in {"--method", "-X"}:
            word = "--method=" + next(fields, "")
        if word.lower() in {"--method=delete", "-xdelete", "-x=delete"}:
            deny("GitHub API deletion is disabled.")
        if re.search(r"(^|/)git/refs?([/?]|$)", word):
            refs = True
        if word in {"--input", "--force"} or word.startswith("--input="):
            force = True
        if re.fullmatch(r"(?:(?:--(?:raw-)?field=|-[fF]=?))?force=(?!false$).+", word):
            force = True
    if refs and force:
        deny("Forced or opaque GitHub ref updates are disabled.")


def read_git(cwd, *args, missing_ok=False):
    if cwd is None:
        deny("Cannot determine which Git working tree to check.")
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
            cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, timeout=3,
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"},
        )
    except (OSError, ValueError, subprocess.TimeoutExpired):
        deny("Cannot inspect the Git repository.")
    if result.returncode == 1 and missing_ok:
        return ""
    if result.returncode:
        deny("Git could not verify the repository or reference.")
    return os.fsdecode(result.stdout)


def dirty(cwd):
    return bool(read_git(cwd, "status", "--porcelain", "--untracked-files=normal", "--ignore-submodules=none"))


def is_branch(cwd, name):
    refs = read_git(cwd, "for-each-ref", "--format=%(refname)", "refs/heads")
    return "refs/heads/" + name in refs.splitlines()


def only_ref_to_tip(cwd, name):
    if not name or "$" in name or "`" in name:
        return True
    if not is_branch(cwd, name):
        return False
    ref = "refs/heads/" + name
    refs = read_git(cwd, "for-each-ref", "--format=%(refname)", "--contains=" + ref)
    return not any(other != ref for other in refs.splitlines())


def worktree_path(cwd, name):
    entries = read_git(cwd, "worktree", "list", "--porcelain", "-z").split("\0")
    roots = [Path(line[9:]).resolve() for line in entries if line.startswith("worktree ")]
    target = (cwd / name).resolve()
    if target in roots:
        return target
    matches = [root for root in roots if root.parts[-len(Path(name).parts):] == Path(name).parts]
    return matches[0] if len(matches) == 1 else None


def git_options(subcommand, args):
    # Short options can be combined. Stop at an option taking a value (-ofoo, -Btopic).
    takes_value = {
        "push": {"-o", "--push-option", "--repo", "--receive-pack", "--exec"},
        "clean": {"-e", "--exclude"},
        "checkout": {"-b", "-B", "--orphan", "--conflict"},
        "switch": {"-c", "-C", "--create", "--force-create", "--orphan", "--conflict"},
        "restore": {"-s", "--source", "--conflict"},
    }.get(subcommand, ())
    options = {}
    operands = []
    paths = []
    words = iter(args)
    for word in words:
        if word == "--":
            paths = list(words)
            operands.extend(paths)
            break
        if word.startswith("--"):
            option, equals, value = word.partition("=")
            if not equals and option in takes_value:
                value = next(words, "")
            options[option] = value
        elif word.startswith("-") and word != "-":
            for index, letter in enumerate(word[1:], 1):
                option = "-" + letter
                options[option] = ""
                if option in takes_value:
                    options[option] = word[index + 1:] or next(words, "")
                    break
        else:
            operands.append(word)

    return options, operands, paths


def lease_refs(cwd, remote, refs):
    def config(key):
        return read_git(cwd, "config", "--get", key, missing_ok=True).strip()

    if refs and all(":" in ref for ref in refs):
        return refs
    head = read_git(cwd, "symbolic-ref", "-q", "HEAD", missing_ok=True).strip()
    branch = head.removeprefix("refs/heads/")
    remote = (remote or config(f"branch.{branch}.pushRemote") or config("remote.pushDefault")
              or config(f"branch.{branch}.remote") or "origin")
    mappings = read_git(cwd, "config", "--get-all", f"remote.{remote}.push", missing_ok=True).splitlines()
    if refs:
        # A shorthand source can acquire a different destination via remote.<name>.push.
        resolved = []
        for ref in refs:
            if ":" in ref:
                resolved.append(ref)
                continue
            source = branch if ref == "HEAD" else ref.removeprefix("refs/heads/")
            resolved.append(source)
            for mapping in mappings:
                src, _, dst = mapping.removeprefix("+").partition(":")
                if src == "HEAD":
                    src = branch
                if dst and src.removeprefix("refs/heads/") == source:
                    resolved.append(mapping)
        return resolved
    if mappings:
        return mappings
    mode = config("push.default")
    if mode in {"upstream", "tracking"}:
        return [config(f"branch.{branch}.merge")]
    if mode == "matching":
        return [":"]
    return [branch]


def dangerous_push(cwd, options, operands):
    flags = options.keys()
    if flags & {"-f", "--force", "--mirror", "--prune"}:
        return True
    lease = "--force-with-lease" in flags
    if lease and ("--force-if-includes" not in flags
                  or flags & {"--no-force-if-includes", "--all", "--branches"}):
        return True

    delete = flags & {"-d", "--delete"}
    remote = operands[0] if operands else options.get("--repo")
    refs = operands[1:]
    if delete and len(operands) == 1:
        remote, refs = options.get("--repo", "origin"), operands
    if delete and not refs:
        return True
    if lease:
        refs = lease_refs(cwd, remote, refs)

    deletions = set()
    for ref in refs:
        if ref.startswith("+"):
            return True
        destination = ref.rsplit(":", 1)[-1].removeprefix("refs/heads/")
        if delete or (ref.startswith(":") and ref != ":"):
            if remote != "origin" or destination in {"main", "preprod", "HEAD"} or destination.startswith("refs/"):
                return True
            deletions.add("refs/remotes/origin/" + destination)
        if lease:
            if destination == "HEAD":
                destination = read_git(cwd, "symbolic-ref", "--short", "HEAD").strip()
            if destination in {"", "main", "heads/main", "@"} or any(c in destination for c in "*$`?"):
                return True
    if deletions:
        # toute branche distante connue se supprime, fusionnee ou non, sauf main et preprod
        known = read_git(cwd, "for-each-ref", "--format=%(refname)", "refs/remotes/origin/")
        return not deletions.issubset(known.splitlines())
    return False


def dangerous_git(cwd, subcommand, args):
    if subcommand in {"filter-branch", "filter-repo"}:
        return True
    if subcommand == "reflog":
        return args[:1] in (["delete"], ["expire"])
    if subcommand == "gc":
        return "--prune=now" in args
    if subcommand == "update-ref":
        return "-d" in args
    if subcommand == "stash":
        return args[:1] in (["drop"], ["clear"]) and dirty(cwd)
    if subcommand not in {"push", "reset", "clean", "checkout", "restore", "switch", "worktree"}:
        return False

    options, operands, paths = git_options(subcommand, args)
    flags = options.keys()
    if subcommand == "push":
        return dangerous_push(cwd, options, operands)
    if subcommand == "reset":
        return "--hard" in flags and dirty(cwd)
    if subcommand == "worktree":
        if operands[:1] == ["remove"] and flags & {"-f", "--force"}:
            return len(operands) != 2 or dirty(worktree_path(cwd, operands[1]))
        return False
    if subcommand == "clean":
        dry_run = flags & {"-n", "--dry-run"} and "--no-dry-run" not in flags
        if dry_run or not flags & {"-f", "--force"}:
            return False
        exclude = [] if flags & {"-x", "-X"} else ["--exclude-standard"]
        return bool(read_git(cwd, "ls-files", "-o", "--directory", "--no-empty-directory",
                             *exclude, "--", ":/"))
    if subcommand == "restore":
        staged = flags & {"-S", "--staged"} and "--no-staged" not in flags
        return (not staged or bool(flags & {"-W", "--worktree"})) and dirty(cwd)
    for option in flags & {"-B", "-C", "--force-create"}:
        if only_ref_to_tip(cwd, options[option]):
            return True
    if flags & {"-f", "--force", "--discard-changes"}:
        return dirty(cwd)
    if subcommand == "checkout":
        path_options = {"-p", "--patch", "-2", "--ours", "-3", "--theirs", "--pathspec-from-file"}
        if paths or flags & path_options or "." in operands or len(operands) > 1:
            return dirty(cwd)
        if operands and "--" not in args and not flags & {"-b", "-B", "--orphan"}:
            name = operands[0]
            if cwd is None:
                return True
            if (cwd / name).exists() or (cwd / name).is_symlink():
                return not is_branch(cwd, name) and dirty(cwd)
    return False


def change_directory(cwd, directory):
    if cwd is None or any(c in directory for c in "$`*?"):
        return None
    return (cwd / os.path.expanduser(directory)).resolve()


def check_command(command, cwd):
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
        if words and words[0] == "cd":
            cwd = change_directory(cwd, words[-1]) if len(words) > 1 else Path.home()
        if words and os.path.basename(words[0]) in {"bash", "sh", "zsh"}:
            for index, argument in enumerate(words[1:], 1):
                if argument.startswith("-") and "c" in argument and index + 1 < len(words):
                    check_command(words[index + 1], cwd)
                    break
        if words and os.path.basename(words[0]) == "rm":
            for argument in words[1:]:
                if argument.startswith("-"):
                    continue
                if protected_target(argument):
                    deny("Refusing to delete a protected path (" + argument + "). Do it by hand if you really mean it.")
        if words and os.path.basename(words[0]) == "gh":
            check_gh(words[1:])
        if not words or os.path.basename(words[0]) != "git":
            continue
        args = words[1:]
        directory = cwd
        while args and args[0].startswith("-"):
            option = args.pop(0)
            if option.startswith("-C"):
                directory = change_directory(directory, option[2:] or (args.pop(0) if args else ""))
            if option.partition("=")[0] in {"--git-dir", "--work-tree", "--namespace"}:
                directory = None
            if option in {"-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--super-prefix"} and args:
                args.pop(0)
        if not args:
            continue
        subcommand, *args = args
        if dangerous_git(directory, subcommand, args):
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
    cwd = Path(tool_input.get("cwd") or data.get("cwd") or os.getcwd())
    if mode in {"all", "git"}:
        check_command(original, cwd)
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
    if mode == "all" and command != original:
        check_command(command, cwd)
    if command != original:
        output = {"hookEventName": "PreToolUse", "updatedInput": {**tool_input, "command": command}}
        if agent == "codex":
            output["permissionDecision"] = "allow"
        print(json.dumps({"hookSpecificOutput": output}))


if __name__ == "__main__":
    main()
