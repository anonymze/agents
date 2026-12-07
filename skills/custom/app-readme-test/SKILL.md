---
name: app-readme-test
description: "Write an app's README for agents, web or mobile: what the app is, how its repo fits together (monorepo, API, database or fake data), how to run it, how to test it. Use when an app's README is missing or stale, before AI testers or a stress test, or when asked to present an app to agents."
---

# App README

Rewrite the README of one app so an agent that has never seen the repo knows, in one read, what the app is, how the pieces around it work, how to run it and how a **tester** gets through it. A tester is a newcomer on the build users get (release on mobile, production on web), with no access to the code and no dev tools.

Every line of the README is a **fact** with **evidence**: a file that proves it. A fact you cannot prove is written "Unknown", never guessed.

Ignore `x/` folders, do not read anything inside.

Read only: open files and search them, run nothing (no install, build, app or simulator). The README is the one file written.

## 1. Pick the app

The target is the folder of one user-facing app: the one given, else the only app of the repo (the folder with `app.json` for Expo, the web framework's config for web). Several apps and none given: ask which. Its README is `<that folder>/README.md`; in a single-app repo, the root one.

Done when you hold one folder and one README path.

## 2. Map the repo

Read the agent docs first (`AGENTS.md`, `CLAUDE.md`, at the root and in the app's folder, and the files they point to), then the evidence itself. Map, for the whole repo:

- **Layout**: one app or a monorepo (workspaces in `pnpm-workspace.yaml` or `package.json`, `apps/`, `packages/`, sibling folders such as `server/`), and what each folder is.
- **The app**: its kind (Expo for iOS and Android, a web framework), its package manager (the lockfile), its main scripts, the stack its `package.json` reveals (navigation, data fetching, state, styling, maps, analytics).
- **Backend**: where the API lives (a folder of this repo, another repo, a hosted service) and what the app talks to today. Trace one real data call from a screen to its end: a request to a URL, a generated client, or a fake layer answering inside the app. Mixed is common (some routes real, others fake): say which. List the callers of the real client (the generated hooks, the fetch wrapper): none means no screen talks to the API yet.
- **Data**: a database in the repo (engine, schema, migrations, seeds) or fake data (where it lives, whether it persists on the device, what a fresh install starts with).
- **Sign-in**: the methods (phone code, e-mail, OAuth) and what the backend of today accepts.
- **External services**: maps, analytics, payments, notifications, each one a screen reaches (code no screen calls is not a service), from the code or the `.env.example`, named by its variables, never their values.
- **Dev stack**: what runs locally (Docker, tmux scripts, Metro, a dev server) and the variables the app needs to start.

Done when every folder of the repo is accounted for and every claim about the backend and the data rests on a file you opened.

## 3. Find what a tester meets

**Sweep** the code first: search `(test)`, `fake`, `FAKE_`, `__DEV__`, `NODE_ENV` and the feature flags; each hit is a candidate shortcut, often deep in a flow (a sheet after a scan). Then walk the app's code as a tester would meet it, from the root layout (what shows at first launch, before any screen: a consent sheet, a permission prompt) through onboarding, sign-in and the main feature. Testers often run a simulator or an emulator: no camera, a fixed position. Record:

- **Test shortcuts**: buttons that skip a check, inputs any value passes, test accounts, a fake backend's rules. Keep only those present in the tester's build: open the condition that shows each one (`__DEV__`, `NODE_ENV`, a feature flag) and drop what dev builds alone show.
- **Simulated or real**: what is safe to tap (a simulated purchase) and what reaches the real world (a payment, an SMS, an e-mail to someone).
- **Blockers**: what can stop a newcomer (a permission screen, a required scan, a wait, a step that needs the camera on a simulator) and the way past it.
- **Fresh start**: how a tester gets back to zero (reinstall, a reset in the app), and what a sign-out clears or keeps.

Done when every hit of the sweep is kept or dropped with its condition, and each item above holds a fact with its evidence, or "Unknown".

## 4. Write the README

Replace the whole file with this, under 100 lines, each line a fact from steps 2 and 3:

```markdown
# <app name>

<two or three sentences: what it does, for whom, on which platforms>

## Architecture

- Repo: <app alone, or monorepo: each folder and its role>
- App: <Expo iOS/Android or web framework, package manager, main building blocks>
- Backend: <where the API lives; what the app calls today: real API, built-in fake API (files), or both>
- Data: <database (engine, schema) or fake data (where, persistence)>
- Sign-in: <methods>
- External services: <service: variables>

## Running the project

<install and launch commands, the dev stack, the variables to provide>

## Testing the app

- Backend during tests: <real server, test server or fake API; what a fresh install shows>
- Sign-in: <how a tester gets in>
- Test shortcuts: <those of the testers' build only>
- Simulated or to avoid: <safe to tap / never do>
- What can block: <blocker and the way past it>
- Fresh start: <how>
```

Write only this README. Done when every section holds facts or "Unknown", and re-reading the code behind each test shortcut confirms the tester's build shows it.
