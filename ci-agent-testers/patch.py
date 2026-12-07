#!/usr/bin/env python3
"""Adapts a copy of mobile-agent-testers to an Expo app.

- dependencies installed with the project's package manager (pnpm, yarn, bun, npm), lockfile and patches included
- build variables (EXPO_PUBLIC_*...) read from the APP_ENV secret
- chosen Node version, OTA updates (u.expo.dev) blocked during tests
- extra personas added, the workflow's defaults pointed at the app
- the app's README read before testing: in the app's repo, or its copy APP_NOTES.md in a separate repo
- --in-app: each job checks out the app's repo into src/ and copies the testers from .agent-testers/ to the root,
  where the workflow expects them; --source-repo: a separate repo, which checks out the app

Each replacement requires its exact original text: a changed upstream makes the script fail instead of half
patching it. Running the script again on a patched copy changes nothing.
"""
import argparse
import json
import pathlib
import re
import sys


def replace(path: pathlib.Path, old: str, new: str, count: int = 1) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return  # already patched
    found = text.count(old)
    if found != count:
        sys.exit(f"{path}: expected {count} occurrence(s) of {old!r}, found {found}. "
                 "The upstream changed: adapt patch.py to the new version.")
    path.write_text(text.replace(old, new), encoding="utf-8")


APP_ENV = '''cd "$1" || exit 1
# ci-agent-testers: the app's build variables (EXPO_PUBLIC_*, SDK keys) from the APP_ENV secret, as a .env file for
# Expo and as the environment of Gradle and Xcode
if [ -n "${APP_ENV:-}" ]; then printf '%s\\n' "$APP_ENV" > .env.local; set -a; . ./.env.local; set +a; fi'''

INSTALL = '''# ci-agent-testers: the app's own package manager, found from its lockfile (this folder or a workspace above it), so its
# lockfile and its patched dependencies apply. A failed install stops the build there, not at a later step
pm() { command -v corepack >/dev/null && q corepack enable || q npm install -g "$1"; }
npm_install() {
  [ -f package.json ] || return 0
  local d=$PWD lock= f
  while [ -z "$lock" ]; do
    for f in pnpm-lock.yaml yarn.lock bun.lock bun.lockb package-lock.json; do [ -f "$d/$f" ] && { lock=$f; break; }; done
    { [ -n "$lock" ] || [ "$d" = / ] || [ -d "$d/.git" ]; } && break
    d=$(dirname "$d")
  done
  case "$lock" in
    pnpm-lock.yaml) pm pnpm && q pnpm install --frozen-lockfile || fail ;;
    yarn.lock) pm yarn && { q yarn install --immutable || q yarn install --frozen-lockfile; } || fail ;;
    bun.lock|bun.lockb) q npm install -g bun && q bun install --frozen-lockfile || fail ;;
    *) q npm ci || q npm install || fail ;;
  esac
}'''

OLD_INSTALL = 'npm_install() { [ -f package.json ] && { q npm ci || q npm install; }; return 0; }'

AGENT_DONE = 'echo "Agent finished (exit $CODE), $(ls "results/$PERSONA" | wc -l) files"'
REPORT_CHECK = AGENT_DONE + '''
# ci-agent-testers: green only once the agent ended well and wrote its report: a used-up quota or a crashed agent
# would otherwise pass with nobody having tested the app
[ "$CODE" = 0 ] && [ -s "results/$PERSONA/report.md" ] || { echo "::error::No report from $PERSONA (agent exit $CODE)"; exit 1; }'''
APK_INSTALL = 'adb install -r -g app.apk || adb install -r app.apk'
SETUP_COMMIT = 'git add results_public.pem && git commit -qm "Add results public key" && git push -q'

# the Linux machine of a private repo has 8 GB of RAM and 3 GB of swap (measured 2026-11-23): a React Native release
# build went past both and was killed (exit 143). Tools the build never uses free about 20 GB of disk, 8 GB of which
# become swap; the Android SDK stays
ANDROID_BUILD = "      - name: Build APK (any framework, log kept private)\n"
FREE_DISK = (
    "      - name: Free disk space, add swap   # ci-agent-testers: room for a release build\n"
    "        run: |\n"
    "          sudo rm -rf /usr/share/dotnet /opt/ghc /usr/local/.ghcup /opt/hostedtoolcache/CodeQL /usr/local/share/boost\n"
    "          sudo fallocate -l 8G /swap-build && sudo chmod 600 /swap-build && sudo mkswap /swap-build >/dev/null\n"
    "          sudo swapon /swap-build\n"
    "          df -h / && free -m\n"
)
# a runner out of memory or disk dies without its build log: the free RAM, the swap used and the free disk, each
# minute, say which ran out
ANDROID_RUN = '        run: bash scripts/build/android.sh "$APP_DIR" "${{ inputs.framework }}"\n'
WATCHED_RUN = (
    "        run: |   # ci-agent-testers: free RAM, swap used and free disk each minute, in the public log\n"
    "          ( while sleep 60; do echo \"resources: $(free -m | awk '/Mem:/{print $7}') MB RAM free,"
    " $(free -m | awk '/Swap:/{print $3}') MB swap used,"
    " $(df -h / | awk 'NR==2{print $4}') disk free\"; done ) & trap \"kill $! 2>/dev/null\" EXIT\n"
    '          bash scripts/build/android.sh "$APP_DIR" "${{ inputs.framework }}"\n'
)


def watch_android_build(workflow: pathlib.Path) -> None:
    replace(workflow, ANDROID_BUILD, FREE_DISK + ANDROID_BUILD)
    replace(workflow, ANDROID_RUN, WATCHED_RUN)


BLOCKED = "app.posthog.com eu.i.posthog.com us.i.posthog.com graph.facebook.com api.mixpanel.com api2.amplitude.com"

# in the app's repo, the testers live in this folder: each job checks out the app's repo into src/ (where a separate
# testers repo puts it) and copies the testers to the workspace root, where the workflow expects them
IN_APP_DIR = ".agent-testers"
ROOT_CHECKOUT = re.compile(r"      - uses: actions/checkout@v4\n(?!        if: inputs\.source_repo)")
IN_APP_CHECKOUT = (
    "      - uses: actions/checkout@v4   # ci-agent-testers: the app's repo, its testers in " + IN_APP_DIR + "\n"
    "        with:\n"
    "          path: src\n"
    "          ref: ${{ inputs.ref }}   # the branch to test; empty: the one the workflow runs from\n"
    "          persist-credentials: false\n"
    "      - name: Testers from the app's repo\n"
    "        run: cp -R src/" + IN_APP_DIR + "/. .\n"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", type=pathlib.Path, help="copy of mobile-agent-testers")
    parser.add_argument("--app-dir", required=True, help="the app's folder in its repo (. at the root)")
    parser.add_argument("--app-id", required=True, help="Android package, else iOS bundle id")
    layout = parser.add_mutually_exclusive_group(required=True)
    layout.add_argument("--source-repo", help="separate repo: owner/name of the app's repo to check out")
    layout.add_argument("--in-app", action="store_true", help=f"in the app's repo, folder {IN_APP_DIR}")
    parser.add_argument("--node", required=True, help="Node major version for the builds")
    parser.add_argument("--personas", type=pathlib.Path, required=True, help="personas to add")
    parser.add_argument("--android-personas", required=True, help="Android personas run by default")
    parser.add_argument("--ios-personas", default="none", help="iOS personas run by default (none: Android only)")
    args = parser.parse_args()
    repo = args.repo

    for script in ("scripts/build/android.sh", "scripts/build/ios.sh"):
        path = repo / script
        replace(path, 'cd "$1" || exit 1', APP_ENV)
        replace(path, OLD_INSTALL, INSTALL)
    replace(repo / "scripts/build/ios.sh", "    (cd ios && q pod install) || true; xcbuild ios ;;",
            "    (cd ios && q pod install) || fail; xcbuild ios ;;")
    for script in ("scripts/android/run_agent.sh", "scripts/ios/run_agent.sh"):
        replace(repo / script, AGENT_DONE, REPORT_CHECK)
    replace(repo / "scripts/android/run_agent.sh", APK_INSTALL,
            APK_INSTALL + ' || { echo "::error::The APK did not install"; exit 1; }')
    # in the app's repo, other changes may be staged: the key goes alone
    replace(repo / "setup.sh", SETUP_COMMIT,
            'git add results_public.pem && git commit -qm "Add results public key" -- results_public.pem && git push -q')
    # no template repo, no demo app: setup.sh speaks of the app's own testers
    replace(repo / "setup.sh",
            "# One-time setup of a testers repo (run it from the repo you created from this template):",
            "# One-time setup of the testers (run it from their folder):")
    ios = "" if args.ios_personas == "none" else f", iOS: {args.ios_personas}"
    replace(repo / "setup.sh", "Done. Run the demo (2 Android + 2 iOS testers on the demo app, about 20 min):",
            f"Done. Run the testers (Android: {args.android_personas}{ios}):")
    replace(repo / "tests/test_setup.py", 'self.assertIn("about 20 min", proc.stdout)',
            'self.assertIn("Run the testers", proc.stdout)')

    workflow = repo / ".github/workflows/agent-testers.yml"
    replace(workflow, "          BUILD_ARGS_SECRET: ${{ secrets.BUILD_ARGS }}\n",
            "          BUILD_ARGS_SECRET: ${{ secrets.BUILD_ARGS }}\n"
            "          APP_ENV: ${{ secrets.APP_ENV }}   # ci-agent-testers: the app's .env\n", count=2)
    replace(workflow, "with: { node-version: 20 }", f"with: {{ node-version: {args.node} }}", count=2)
    replace(workflow, '        default: "anna,malik"', f'        default: "{args.android_personas}"')
    replace(workflow, '        default: "clara,jonas"', f'        default: "{args.ios_personas}"')
    replace(workflow, "        default: com.example.tinytodo", f"        default: {args.app_id}")
    # the app sits under src/ in the app's repo, like a separate repo's app
    app_dir = "src" if args.app_dir in ("", ".") else f"src/{args.app_dir}"
    if args.in_app:
        # but this repo is the app's: no second checkout
        replace(workflow, "        default: demo-app", f"        default: {app_dir}")
        text = workflow.read_text(encoding="utf-8")
        if IN_APP_DIR + "/. ." not in text:
            text, found = ROOT_CHECKOUT.subn(IN_APP_CHECKOUT, text)
            if found != 5:
                sys.exit(f"{workflow}: expected 5 checkouts of the testers repo, found {found}. "
                         "The upstream changed: adapt patch.py to the new version.")
            workflow.write_text(text, encoding="utf-8")
        # the copy leaves out the demo app and the docs
        gitignore = repo / ".gitignore"
        gitignore.write_text(gitignore.read_text(encoding="utf-8")
                             .replace("demo-app/android/\ndemo-app/ios/\ndemo-app/.expo/\n", ""), encoding="utf-8")
        replace(repo / "scripts/llm_env.sh", "# see docs/cheaper-models.md.",
                "# see docs/cheaper-models.md in the upstream repo.")
    else:
        replace(workflow, "        default: demo-app", f"        default: {args.app_dir}")
        replace(workflow,
                '        description: owner/name of the app repo (empty = this repo)\n        default: ""',
                f'        description: owner/name of the app repo (empty = this repo)\n        default: "{args.source_repo}"')
    # an Expo build with expo-updates would swap the tested code for the published update of its runtime
    replace(workflow, f'        default: "{BLOCKED}"', f'        default: "{BLOCKED} u.expo.dev"')
    watch_android_build(workflow)

    # in the app's repo, its README is checked out with it (always current); a separate repo keeps a copy
    notes = (f"{app_dir}/README.md" if args.in_app else "APP_NOTES.md")
    replace(repo / "AGENT_BRIEF.md", "# Mission: test the app as a real new user\n",
            "# Mission: test the app as a real new user\n\n"
            f"Read {notes} first: what this app is for, how to sign in, "
            "its test shortcuts, what to leave alone.\n")

    personas_path = repo / "personas.json"
    personas = json.loads(personas_path.read_text(encoding="utf-8"))
    known = {p["id"]: p for p in personas}
    for persona in json.loads(args.personas.read_text(encoding="utf-8")):
        if persona["id"] in known:
            if known[persona["id"]] != persona:
                sys.exit(f"Persona {persona['id']} already in personas.json with other content")
            continue
        personas.append(persona)
    personas_path.write_text(json.dumps(personas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
