#!/usr/bin/env python3
import json
from pathlib import Path
import subprocess
import sys


def main():
    try:
        data = json.load(sys.stdin)
    except (ValueError, UnicodeError):
        return 0
    if not isinstance(data, dict) or not isinstance(data.get("tool_input"), dict):
        return 0
    tool_input = data["tool_input"]
    paths = []
    if isinstance(tool_input.get("file_path"), str):
        paths.append(tool_input["file_path"])
    if data.get("tool_name") == "apply_patch":
        patch = tool_input.get("command", "")
        if isinstance(patch, str):
            for line in patch.splitlines():
                for prefix in ("*** Add File: ", "*** Update File: ", "*** Delete File: ", "*** Move to: "):
                    if line.startswith(prefix):
                        paths.append(line[len(prefix):])
    cwd = data.get("cwd")
    cwd = Path(cwd) if isinstance(cwd, str) and cwd else Path.cwd()
    projects = set()
    for name in paths:
        path = Path(name)
        if path.suffix not in {".ts", ".tsx", ".cts", ".mts"}:
            continue
        if not path.is_absolute():
            path = cwd / path
        for parent in path.absolute().parents:
            if (parent / "tsconfig.json").is_file():
                projects.add(parent)
                break
    failed = False
    for project in sorted(projects):
        compiler = next((parent / "node_modules/.bin/tsc" for parent in (project, *project.parents) if (parent / "node_modules/.bin/tsc").is_file()), None)
        if compiler is None:
            continue
        try:
            result = subprocess.run([str(compiler), "--noEmit", "--pretty", "false"], cwd=project, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
        except subprocess.TimeoutExpired:
            print(f"TypeScript check timed out in {project}; run tsc manually.", file=sys.stderr)
            failed = True
            continue
        except OSError as error:
            print(f"Cannot run TypeScript check in {project}: {error.strerror}", file=sys.stderr)
            failed = True
            continue
        if result.returncode:
            print(f"tsc --noEmit failed in {project}:\n" + "\n".join(result.stdout.splitlines()[:40]), file=sys.stderr)
            failed = True
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
