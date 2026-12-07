# AI testers in CI for an Expo app

A guide for the agent installing AI testers on an Expo app. Each tester is a Claude Code agent that uses the app on its own Android emulator or iOS simulator, in GitHub Actions, playing a persona (small screen, 200% text, tablet, dark mode). Each one writes a bug report with screenshots. Example: on a tablet in landscape, a floating button covering an empty screen's main button.

In short, to install on an app (the script asks where):

```sh
~/.agents/ci-agent-testers/install.sh <Expo app folder>
# example: ~/.agents/ci-agent-testers/install.sh ~/dev/acme/shop/mobile
```

This kit pins [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) (MIT license) at the version in `UPSTREAM` and adapts it to Expo apps with `patch.py`. It adds to written tests (Maestro, Vitest) without replacing them: two runs never take the same path.

## Where to install: the script's question

The testers are a small tool of their own: a GitHub workflow, Python and Bash scripts, their tests. They live either with the app, or apart.

| | In the app's repo (recommended, `--in-app`) | Separate private repo (`--separate-repo`) |
| --- | --- | --- |
| What is created | `.agent-testers/` (about 450 KB) and `.github/workflows/agent-testers.yml`, not committed | a `<app repo>-testers` folder next to the app's repo, committed, and its GitHub repo with `--create` |
| Access to the app | the workflow reads its own repo | a read-only GitHub token (`SOURCE_REPO_TOKEN`) |
| The app's repo | gets these two; `setup.sh` commits its public key there | gets no file |

In the app's repo, only what runs the testers is copied: not the demo app (the project's lint would read it), the videos, the docs, the Claude plugin or the upstream's own workflows, which would join the app's CI.

Without a terminal (an agent), the script cannot ask: ask the user, with the table's explanation, then pass `--in-app` or `--separate-repo`.

## The kit

| File | Role |
| --- | --- |
| `install.sh` | asks the question, copies the pinned upstream, adapts it, runs its tests, then installs it |
| `patch.py` | adapts a copy: pnpm, yarn or bun from the lockfile; build variables from the `APP_ENV` secret; Node version; `u.expo.dev` blocked, so testers test the compiled code and not the latest OTA update; the workflow's defaults pointed at the app; the app's checkout fitted to the chosen layout |
| `TESTERS_README.md` | the README of each copy, filled by `install.sh`: what the testers do, how to set them up, run them, read their results, their costs and limits |
| `personas.fr.json` | extra personas on French phones (`fr-FR`): Android `camille`, `bernard`, `yasmine`, `lea` (run by default), `ines` (Android 16 tablet in landscape, on request); iOS `hugo`, `manon`, `paul`, plus `clara`, already upstream |
| `/app-readme-test` | rewrites the app's README for agents: architecture, running, "Testing the app" (sign-in, test shortcuts of the testers' build, what is simulated). `install.sh` points to it |
| `APP_NOTES.template.md` | an empty brief, only for a separate repo when the app has no README |

The upstream ships its author's public key: `install.sh` removes it, so reports are never encrypted for someone else. Until `setup.sh` makes the repo's own, the workflow stops and asks for it.

## Before installing

Tell the user, before any command:

- **Cost and model:** the "Costs and limits" section of `TESTERS_README.md`. Claude only (Codex cannot drive the tool).
- **External effects:**
  - `--create` (separate repo) creates a GitHub repo.
  - `setup.sh` (in the app) commits and pushes its public key on the current branch.
  - Run them only with the user's explicit agreement.

## Install

1. Run `install.sh <app folder>`: the folder holding `app.json`; in a monorepo, the app's, e.g. `mobile/`.
   - The script finds the GitHub repo, the app's folder, its id (the Android package, else the iOS bundle id) and the Mac's Node version.
   - Options: `--in-app` or `--separate-repo`, `--node`. For a separate repo: `--dir`, `--name`, `--owner`, `--create`.
2. **The app's README** (the one of the folder holding `app.json`) is the testers' brief. `install.sh` asks whether it describes the project; if not, run `/app-readme-test` on that folder, in the agent open on the project.
   - In the app's repo, testers read it directly, always current.
   - In a separate repo, `install.sh` copies it to `APP_NOTES.md`: copy it again after each update of the README.
   - Without a terminal (`!`, an agent running the script), no question: the hint shows and the install goes on.
3. Then the steps `install.sh` prints, from the "Set up, once" section of the copy's README: commit and push (by the user), `./setup.sh` (by the user, in their terminal), the secrets. Never read, show or ask for a credential or a key; never open `~/.mobile-agent-testers/`.

The install is done when:
- the workflow is on its repo's default branch;
- the app's README is current (its "Testing the app" section);
- the secrets are set: `ARTIFACT_PASSPHRASE`, the Claude token, `APP_ENV`, and `SOURCE_REPO_TOKEN` for a separate repo.

Running and reading the testers afterwards: the copy's README.

## Update the upstream

Replace the SHA in `UPSTREAM` with a reviewed version, then run `install.sh` on a test copy.
- `patch.py` fails when a text it replaces has changed: adapt it to the new version, without working around the error.
- Once the test copy works, replace the existing install, keeping `results_public.pem` and, in a separate repo, `APP_NOTES.md`.

## Known limits

- **GitHub:** tested locally (both layouts, the question, the copy's tests, the files' layout after checkout, the package manager detection, `APP_ENV` loading), not yet on GitHub.
- **Formatting:** a project formatter that also checks hidden folders may flag `.agent-testers/`: add it to its ignores.
- **Android 16 (`ines`):** the upstream was tried up to Android 15 only.
