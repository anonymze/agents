## General

- Be extremely concise in all interactions and commit messages. Cut filler, not meaning. Less text is always better.
- Correct the user directly when they are wrong.

## Execution

- When the user asks a question or describes a problem, answer or diagnose. Do not change code until asked.
- When explaining a procedure the user must follow, give one step at a time and wait for confirmation.
- Stop and ask only for: destructive or irreversible operations, external side effects, scope changes, dependency changes.
- Touch only what the task requires. If you find an adjacent problem, report it instead of fixing it silently.
- When a step needs a website or a signed-in console, do it yourself in T3 Code's preview browser (`preview_*` tools), in a tab of your own. When a page asks for a login, a 2FA code, a captcha or a passkey, show me the tab and wait: I sign in myself.

## Project work

Use these defaults unless the project specifies a different method for the same task.

- Before changing code, read `~/.agents/CODE_STANDARDS.md`.
- When designing or reviewing UI, read `~/.agents/UI_PATTERNS.md`.
- When testing or verifying a change, read `~/.agents/VERIFICATION.md`.
- When working on access control, secrets, env files or cryptography, read `~/.agents/SECURITY.md`.

## Git

- Never rewrite history unless explicitly asked.
- Never discard or revert uncommitted changes you did not make.
