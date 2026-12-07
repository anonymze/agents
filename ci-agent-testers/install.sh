#!/usr/bin/env bash
# Installs the AI testers (mobile-agent-testers, pinned in UPSTREAM, adapted by patch.py) of an Expo app.
# Usage: install.sh <Expo app folder> [--in-app | --separate-repo] [--node 24]
#        separate repo options: [--owner X] [--name N] [--dir D] [--create]
# Without --in-app or --separate-repo, the script asks where to install.
set -euo pipefail
KIT=$(cd "$(dirname "$0")" && pwd)
IN_APP_DIR=.agent-testers
usage() { sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-1}"; }

APP= MODE= OWNER= NAME= DIR= NODE= CREATE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --in-app) MODE=in-app; shift ;;
    --separate-repo) MODE=separate; shift ;;
    --owner) OWNER=$2; shift 2 ;;
    --name) NAME=$2; shift 2 ;;
    --dir) DIR=$2; shift 2 ;;
    --node) NODE=$2; shift 2 ;;
    --create) CREATE=1; shift ;;
    -h|--help) usage 0 ;;
    -*) echo "Unknown option: $1"; usage ;;
    *) APP=$1; shift ;;
  esac
done
[ -n "$APP" ] || usage
for tool in git gh node python3; do command -v "$tool" >/dev/null || { echo "$tool is required"; exit 1; }; done

APP=$(cd "$APP" && pwd -P)
grep -q '"expo"' "$APP/package.json" 2>/dev/null || { echo "$APP is not an Expo app (package.json without expo)"; exit 1; }
ROOT=$(git -C "$APP" rev-parse --show-toplevel)
APP_DIR=$(python3 -c 'import os, sys; print(os.path.relpath(sys.argv[1], sys.argv[2]))' "$APP" "$ROOT")
SLUG=$(git -C "$ROOT" remote get-url origin | sed -E 's#^(git@github\.com:|https://github\.com/)##; s#\.git$##')
case "$SLUG" in */*) ;; *) echo "No GitHub repo found for the app (remote origin: $SLUG)"; exit 1 ;; esac
OWNER=${OWNER:-${SLUG%%/*}}
NAME=${NAME:-${SLUG##*/}-testers}
NODE=${NODE:-$(node -p 'process.versions.node.split(".")[0]')}

if [ -z "$MODE" ]; then
  [ -t 0 ] || { echo "Pass --in-app or --separate-repo (no terminal to ask)"; exit 1; }
  cat <<QUESTION

Where should the AI testers of $SLUG live?

The testers are a small tool of their own: a GitHub workflow, Python and Bash scripts, their tests, about forty
files. They live either with the app, or apart, to keep the app's repo untouched.

  1) In the app's repo (recommended)
     A $IN_APP_DIR/ folder and a .github/workflows/agent-testers.yml workflow in $SLUG.
     No other repo, no access token: the workflow reads its own repo.
     setup.sh will commit its public key to this repo.

  2) In a separate private repo ($OWNER/$NAME)
     The app's repo gets no file. A second repo to create and keep up,
     and a read-only GitHub token so it can read the app.

QUESTION
  while :; do
    read -rp "Your choice [1/2]: " CHOICE || { echo; echo "No answer: install cancelled"; exit 1; }
    case "$CHOICE" in 1) MODE=in-app; break ;; 2) MODE=separate; break ;; esac
  done
fi
[ "$MODE" = separate ] || [ "$CREATE" = 0 ] || { echo "--create only goes with a separate repo"; exit 1; }

# the app's README is the testers' brief on the app (what it is, how to sign in, its test shortcuts): /app-readme-test
# writes it, in any agent
README_FILE="$APP/README.md"
README_REL=$([ "$APP_DIR" = . ] && echo README.md || echo "$APP_DIR/README.md")
ENV_REL=$([ "$APP_DIR" = . ] && echo .env || echo "$APP_DIR/.env")
echo
echo "The AI testers read the app's README ($README_REL) before each run: what the app is,"
echo "how to sign in, its test shortcuts."
if [ -t 0 ]; then
  while :; do
    read -rp "Does the app's README describe the project? [Y/N]: " READY || { echo; echo "No answer: install cancelled"; exit 1; }
    case "$READY" in
      [Yy]) break ;;
      [Nn]) echo "Run /app-readme-test in your agent: without a current README, the testers go in blind."; break ;;
    esac
  done
fi

# its ids: app.json, or the resolved config of a dynamic app.config
if ls "$APP"/app.config.* >/dev/null 2>&1; then
  CONFIG=$(cd "$APP" && npx --no-install expo config --json --type public)
else
  CONFIG=$(cat "$APP/app.json")
fi
IDS=$(printf '%s' "$CONFIG" | node -e '
  const c = JSON.parse(require("fs").readFileSync(0, "utf8")); const e = c.expo ?? c
  console.log([e.android?.package ?? "", e.ios?.bundleIdentifier ?? "", e.name ?? ""].join("|"))')
IFS='|' read -r ANDROID_ID IOS_ID APP_NAME <<<"$IDS"
APP_ID=${ANDROID_ID:-$IOS_ID}
[ -n "$APP_ID" ] || { echo "Neither android.package nor ios.bundleIdentifier in the Expo config"; exit 1; }

if [ "$MODE" = in-app ]; then
  WORKFLOW="$ROOT/.github/workflows/agent-testers.yml"
  for target in "$ROOT/$IN_APP_DIR" "$WORKFLOW"; do [ ! -e "$target" ] || { echo "$target already exists"; exit 1; }; done
  COPY=$(mktemp -d)/testers
  LAYOUT=(--in-app)
  REPO=$SLUG
  TESTERS="$ROOT/$IN_APP_DIR"
else
  DIR=${DIR:-$(dirname "$ROOT")/$NAME}
  [ ! -e "$DIR" ] || { echo "$DIR already exists"; exit 1; }
  COPY=$DIR
  LAYOUT=(--source-repo "$SLUG")
  REPO=$OWNER/$NAME
  TESTERS=$DIR
fi

read -r UPSTREAM SHA < "$KIT/UPSTREAM"
ANDROID_PERSONAS=camille,bernard,yasmine,lea
echo "App: $SLUG ($APP_DIR), $APP_ID, Node $NODE"
echo "Copying $UPSTREAM@${SHA:0:7}"
git clone -q "https://github.com/$UPSTREAM" "$COPY"
git -C "$COPY" -c advice.detachedHead=false checkout -q "$SHA"
rm -rf "$COPY/.git"
# the upstream ships its author's public key: results would be encrypted for him. Without one, the workflow stops
# and asks for setup.sh, which makes this repo's own key
rm -f "$COPY/results_public.pem"

python3 "$KIT/patch.py" "$COPY" "${LAYOUT[@]}" --app-dir "$APP_DIR" --app-id "$APP_ID" --node "$NODE" \
  --personas "$KIT/personas.fr.json" --android-personas "$ANDROID_PERSONAS" --ios-personas none
if [ "$MODE" = separate ]; then
  # a separate repo's agents get the built app, not its code: they read a copy of its README
  if [ -f "$README_FILE" ]; then
    cp "$README_FILE" "$COPY/APP_NOTES.md"
  else
    sed "1s/.*/# About ${APP_NAME:-this app}/" "$KIT/APP_NOTES.template.md" > "$COPY/APP_NOTES.md"
    echo "No README in the app: APP_NOTES.md is the empty template"
  fi
fi
if [ "$MODE" = in-app ]; then
  # inside the app: only what runs the testers. Out go the demo (an app the project's tools would lint), 23 MB of
  # videos, the docs, the Claude plugin and the upstream's own workflows, which would join the app's CI
  (cd "$COPY" && rm -rf assets demo-app docs plugins skills .claude-plugin CHANGELOG.md setup.ps1 \
    tests/test_skill_copy.py .github/workflows/tests.yml .github/workflows/release.yml)
fi
# the upstream's README and privacy note speak of its template repo, its demo and its plugin: the copy gets its own
(cd "$COPY" && rm -f README.*.md PRIVACY.md)
APP_NAME=${APP_NAME:-$SLUG} APP_REPO=$SLUG REPO=$REPO FOLDER=$IN_APP_DIR README_REL=$README_REL ENV_REL=$ENV_REL \
  ANDROID=${ANDROID_PERSONAS//,/, } UPSTREAM=$UPSTREAM SHA7=${SHA:0:7} \
  python3 - "$KIT/TESTERS_README.md" "$COPY/README.md" "$MODE" <<'PY'
import os, sys
template, out, mode = sys.argv[1:]
keys = ("APP_NAME", "APP_REPO", "REPO", "FOLDER", "README_REL", "ENV_REL", "ANDROID", "UPSTREAM", "SHA7")
values = {key: os.environ[key] for key in keys}
values["README_LINK"] = "../" + values["README_REL"]
lines = []
for line in open(template, encoding="utf-8"):
    tag = next((tag for tag in ("[in-app]", "[separate]") if line.startswith(tag)), None)
    if tag is None:
        lines.append(line)
    elif tag == f"[{mode}]":
        lines.append(line[len(tag):])
text = "".join(lines)
for key, value in values.items():
    text = text.replace("{{" + key + "}}", value)
assert "{{" not in text, "placeholder left in the testers' README"
open(out, "w", encoding="utf-8").write(text)
PY
(cd "$COPY" && python3 -m unittest discover -s tests -q) || { echo "The copy's tests fail: see above"; exit 1; }

if [ "$MODE" = in-app ]; then
  mkdir -p "$ROOT/.github/workflows"
  mv "$COPY/.github/workflows/agent-testers.yml" "$WORKFLOW"
  rm -rf "$COPY/.github"
  mv "$COPY" "$TESTERS"
  echo
  echo "Installed in $ROOT: $IN_APP_DIR/ and .github/workflows/agent-testers.yml (not committed)."
else
  git -C "$DIR" init -q -b main
  git -C "$DIR" add -A
  git -C "$DIR" commit -qm "AI testers of $SLUG ($UPSTREAM@${SHA:0:7})"
  [ "$CREATE" = 0 ] || gh repo create "$REPO" --private --source "$DIR" --push
  echo
  echo "Ready: $DIR"
  [ "$CREATE" = 1 ] || echo "Create its GitHub repo: gh repo create $REPO --private --source $DIR --push"
fi
# the next steps are those of the copy's README, its one source
echo "Next, from $TESTERS (its README.md says how to run and read the testers afterwards):"
sed -n '/^## Set up, once/,/^## /{/^## /d;p;}' "$TESTERS/README.md"
