# AI testers of {{APP_NAME}}

Claude Code agents use the app as newcomers, each on its own Android emulator or iOS simulator in GitHub Actions, with a persona (small screen, 200% text, tablet, dark mode). Each one writes a bug report with screenshots. They add to written tests without replacing them: two runs never take the same path.

[in-app]Before each run, they read the app's README ([{{README_REL}}]({{README_LINK}})): what the app is, how to sign in, the test shortcuts, what is simulated. It follows the app; `/app-readme-test` rewrites it.
[separate]Before each run, they read [APP_NOTES.md](APP_NOTES.md), a copy of the app's README ({{APP_REPO}}, `{{README_REL}}`): what the app is, how to sign in, the test shortcuts, what is simulated. After each update of that README (`/app-readme-test` rewrites it), copy it here, commit and push.

## Run

- GitHub, repo {{REPO}}, Actions tab, "Agent testers", "Run workflow". Or: `gh workflow run agent-testers.yml --repo {{REPO}}`.
- By default, the Android personas {{ANDROID}}. Options, `-f name=value`:
  - `android_personas=camille,ines`: other Android personas, `none` for none.
  - `ios_personas=hugo,manon`: iOS personas, on macOS.
[in-app]  - `ref=<branch>`: another branch of the app. It must contain `{{FOLDER}}/`: branch it from the default branch.
[separate]  - `ref=<branch>`: another branch of the app.
  - `brief=briefs/<file>.md`: one feature, with a brief written like `briefs/ankidroid.md`. Only the default brief (`AGENT_BRIEF.md`) points to the app's README: a custom brief cites it itself.
  - `bug_report="<steps>"`: reproduce a bug.
  - `model=haiku`: less usage, for repeated runs.
  - `build_args=--max-workers=1`: one Gradle task at a time, slower, when the Android build still runs out of memory.
- Follow: `gh run watch --repo {{REPO}}`.

## Read the results

From this folder: `bash scripts/collect.sh <run id>`, the id from `gh run list --workflow agent-testers.yml --repo {{REPO}}`.

- Reports are encrypted before they leave GitHub: only the private key of the machine that ran `setup.sh` opens them (`~/.mobile-agent-testers/`).
- They land in `runs/<run id>/`, ignored by git, with `SUMMARY.md` grouping the duplicates.
- Check each finding on its screenshots before filing it: an agent sometimes misreads a screen.

## Set up, once

[in-app]1. This folder and `.github/workflows/agent-testers.yml` are committed on the default branch: GitHub runs a manual workflow only from it.
[separate]1. This repo is pushed to GitHub ({{REPO}}).
2. `./setup.sh`, from this folder, in a terminal. It makes the encryption key pair and the `ARTIFACT_PASSPHRASE` secret, asks for the Claude token (`claude setup-token` for a subscription, else an API key), then commits and pushes `results_public.pem`.
[in-app]3. `gh secret set APP_ENV --repo {{REPO}} < ../{{ENV_REL}}`: the app's build variables (`EXPO_PUBLIC_*`, SDK keys), `KEY=value` lines.
[separate]3. `gh secret set APP_ENV --repo {{REPO}} < <app repo>/{{ENV_REL}}`: the app's build variables (`EXPO_PUBLIC_*`, SDK keys), `KEY=value` lines.
[separate]4. `gh secret set SOURCE_REPO_TOKEN --repo {{REPO}}`: a fine-grained GitHub token, read-only (Contents: Read) on {{APP_REPO}}.

Another machine, without the private key: `./setup.sh` makes a new pair there and pushes its public key. Later runs open on that machine only.

## Costs and limits

- GitHub's machines are free for a public repo. In a private repo, minutes are counted, and a macOS minute (iOS) counts ten times.
- With a Claude subscription, no bill, but usage counts against the 5-hour and weekly limits, shared with the rest of the work: 4 to 6 phones per run.
- Inside the phones, analytics hosts (`block_hosts`) and OTA updates (`u.expo.dev`) are blocked: stats stay clean, and the run tests the compiled code.
- `collect.sh` sends the reports' titles, screens and severities to Claude, through the machine's Claude Code login, to group duplicates. `SUMMARY_GROUPING=0` skips it.
- Android grants every permission at install: a refusal (camera, location) is tested by hand.
- Android 16 (`ines`) ignores the portrait lock on tablets: the app opens in landscape, then the agent rotates it.
- A phone fails when the APK does not install, when the agent stops on an error (quota used up) or when it writes no report.

## Origin

A copy of [{{UPSTREAM}}](https://github.com/{{UPSTREAM}}) (MIT license, `LICENSE`), pinned at `{{SHA7}}` and adapted to Expo apps by the ci-agent-testers kit: the project's package manager, the `APP_ENV` secret, OTA blocked, extra personas (`personas.json`).
[in-app]Only what runs the testers is copied. Update: reinstall from the kit, keeping `results_public.pem`.
[separate]Update: reinstall from the kit, keeping `results_public.pem` and `APP_NOTES.md`.
