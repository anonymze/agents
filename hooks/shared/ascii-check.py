#!/usr/bin/env python3
"""PreToolUse hook (Claude Code + Codex): block file edits if the new content
contains forbidden non-ASCII typographic chars. Exit 2 denies the tool call.
Claude: reads content/new_string/new_source/edits. Codex: reads the added lines
of the apply_patch command."""
import json
import sys

BANNED = {
    "\u2014": "-",    # em dash
    "\u2013": "-",    # en dash
    "\u2018": "'",    # left single quote
    "\u2019": "'",    # right single quote / apostrophe
    "\u201C": '"',    # left double quote
    "\u201D": '"',    # right double quote
    "\u2026": "...",  # horizontal ellipsis
    "\u00AB": '"',    # left guillemet
    "\u00BB": '"',    # right guillemet
    "\u2192": "->",   # rightwards arrow
}

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)

if not isinstance(data, dict):
    sys.exit(0)
tool_input = data.get("tool_input", {}) or {}
if not isinstance(tool_input, dict):
    sys.exit(0)

parts = []
for key in ("content", "new_string", "new_source"):
    v = tool_input.get(key)
    if isinstance(v, str):
        parts.append(v)
edits = tool_input.get("edits", [])
for edit in edits if isinstance(edits, list) else []:
    if isinstance(edit, dict):
        v = edit.get("new_string")
        if isinstance(v, str):
            parts.append(v)

if data.get("tool_name") == "apply_patch":
    command = tool_input.get("command")
    if isinstance(command, str):
        parts.extend(
            line[1:]
            for line in command.splitlines()
            if line.startswith("+")
        )

text = "\n".join(parts)
found = sorted({c for c in text if c in BANNED})
if not found:
    sys.exit(0)

mapping = ", ".join(f"`{c}` -> `{BANNED[c]}`" for c in found)
sys.stderr.write(
    "BLOCKED: forbidden non-ASCII typographic chars detected: "
    + " ".join(found)
    + "\nUse ASCII equivalents: " + mapping
    + "\nRedo the edit replacing every banned char.\n"
)
sys.exit(2)
