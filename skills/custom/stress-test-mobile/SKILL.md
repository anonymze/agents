---
name: stress-test-mobile
description: Try to break a mobile app on iOS and Android, on several phones, spam its controls, attack its sign-in, interrupt its flows, feed it hostile input. Reports what breaks as findings.
disable-model-invocation: true
---

# Stress test a mobile app

Your job is to **break** the app. Play every bad user it will meet: impatient (five taps on a button that seems slow), clumsy (a switch flipped twenty times), unlucky (the app killed mid-save, the network gone mid-upload), hostile (a link to a screen it should not reach, someone else's data after a sign-out). Security holes count, but the main prey is the broken feature: a crash, a dead end, an action that fires twice, data lost or shown to the wrong account, a screen that slows down by the hundredth tap.

Be **relentless**: a screen that held on its happy path has not been tested yet. The run is long by design.

**Every state is reachable.** A state slow or hard to reach by hand is set, not waited for: edit the local database (rows, flags, dates, a verification pending for days, an account with 500 records), and rewrite the app's stores, cache and session through the debugger (an expired token, a corrupted cache, a half-finished flow). Write to the local database only; a shared one (staging, production) needs the user's yes.

**You break, the user fixes.** Each break becomes a finding with its repro; the fix is another task, the user's call.

## Words of the run

- **Spam**: one control or action fired as fast as the tools allow, in bursts (a double tap, 10, 50): a button, a switch, a chip, a pull to refresh, a sheet opened and closed, a tab, a gesture.
- **Double fire**: one intent landing more than once: two requests, records, screens, toasts or SMS. It weighs what the extra copies cost: a second read is cosmetic at most; a second record, message or charge, or a delete that lands on the next row, is critical.
- **Race**: two conflicting actions close together (save then back, a switch flipped while its request is in flight, a sign-out while a write waits). Once things settle, the screen and the backend agree.
- **Gate**: what keeps a signed-out user, or another account, out of a screen. Attack it through every door: a deep link, back after a sign-out, a relaunch, another account's id.
- **Residue**: what of a session survives its end: a token, a cached record, a draft, a write queued under the old account that goes out under the next.
- **Crack**: a hint that something is off (a flicker, a doubled toast, a lag, a warning in the logs). A crack is a lead: push on it until you know the worst it does (the duplicate reaches the server, the data is gone after a relaunch, the app crashes).

## The matrix

The whole run is one **matrix**: the app's screens and its multi-screen flows (sign-in, sign-out, account deletion, onboarding) as rows, by the [attacks](ATTACKS.md) that apply as columns. The attacks come in two kinds:

- **logic** attacks hit the app's code, which behaves the same on every phone of a platform: Spam, Races, Auth, Interruptions, Input, Data, Network, Location, Other permissions, Navigation, Performance, Accessibility. They run once per platform, on the standard phone.
- **display** attacks hit the layout, which changes with the screen: Display, Sheets, Maps, UI. They run on every device.

Each cell ends **held**, **broke** (with its finding) or **skip** (with its reason). A cell holds only once you watched it hold; a spam cell names each control it hammered.

It lives in `.stress-test/<YYYY-MM-DD>/matrix.md` at the repo root from the first step, updated after each cell, so a long run survives context compaction and the user can follow it. It stays uncommitted.

## Step 1: Map the attack surface

Read before you drive:

- README files and other project docs may help you understand how the app is used and spot user journeys worth testing.
- the project's agent docs (`AGENTS.md`, `CLAUDE.md` and what they point at): how to build and run, and what the app promises (offline, interrupted flows, what a sign-out clears). Each promise is a target.
- the screens: every route (router files, navigation config), how a user reaches it, whether it needs a session.
- the controls that write or cost: save, send, add, delete, download, buy, send a code. These are the spam targets that matter most.
- the auth, when there is one: the sign-in methods, where the session lives on the phone, sign-out and account deletion, what the project says survives them.
- the capabilities, each with the file that proves it present or absent: location, offline (a persisted cache, a write queue, downloads), maps, bottom sheets, camera, photo library, deep links (the URL scheme), purchases, notifications.
- the backend the build talks to (production, staging, a fake inside the app), its local database and how to edit it (the schema, a shell, a seed), and the dev tooling to reuse: an offline toggle, seeders, reset switches.

Done when the matrix lists every screen with its route and whether it needs a session, every multi-screen flow, each screen's costly controls, and every capability present or absent with its evidence. The columns are the ATTACKS.md sections that apply: a capability the app lacks drops its section (no GPS, no location column).

## Step 2: Prepare the devices and the accounts

Per platform, two phones, picked and set up as [DEVICES.md](DEVICES.md) says:

- the **foldable**: folded, it is the narrow and short screen; unfolded, the wide one; folding it with the app running changes the width live;
- a **standard** size.

No foldable on the machine: the **smallest** current phone stands in for the narrow screen, and the foldable's cells are skips.

The machine may lack any of them, on either platform: ask the user before creating a simulator or an emulator, or downloading a runtime or a system image (gigabytes). A slot the user declines stays empty: its cells are skips. Build and install the current code on each device. A dev server the user runs (Metro, Vite) is theirs: reuse it as it runs.

The run attacks with accounts and data it makes itself, and deletes only accounts it created. An attack whose copies leave the phone for the real world (an SMS, an email, a charge, a message to a real person) runs against a fake or sandbox backend; against a real one, ask the user first.

Done when each device runs the current build and has its section in the matrix, and the run has its test accounts.

## Step 3: Attack

Drive and measure with argent when it is installed: its tools for every device, and its `argent-react-native-profiler` skill for each **slow** finding (renders per tap, CPU, memory before and after a burst).

One **pass** per device, one device at a time: the standard phone takes its platform's logic and display columns, the other phones their display columns. Each screen first on its happy path (online, permissions granted, default display): it works, and how fast it answers is the **baseline** the attacks are measured against. Then each attack column. Per cell:

1. Set the condition, when the attack needs one ([DEVICES.md](DEVICES.md) has the command per platform).
2. Attack: the column's moves from [ATTACKS.md](ATTACKS.md), then push on every crack.
3. Watch everything that can betray a break (DEVICES.md, Watching): the screen (a screenshot for a state, a recording read frame by frame for motion), the logs (an error the screen hid is a break), the requests or the fake backend's records (count what a spam sent), and the next tap after the attack (it answers at the baseline).
4. Write the cell.

A **finding** carries the device, the screen and the attack, the steps from launch, what was expected and what happened, the evidence (screenshot, frames, log lines, request count), and a severity:

- **critical**: a crash, data lost, a session or another account's data where it should not be, a costly double fire;
- **blocks**: the user cannot go on, or only by killing the app;
- **wrong**: a wrong result or state;
- **slow**: the app degrades under the attack (frames drop, taps lag, memory climbs);
- **cosmetic**.

Reproduce a break once more before writing it; a flaky one says how often (3 of 5). A break seen on one device is tried on the others, and says where it holds. An attack the tools cannot carry out is a skip, written `skip: <why>`: what you did not see stays unjudged.

Done when every cell of every section holds held, broke or skip, and every break holds a complete finding pushed to the worst it does.

## Step 4: Report

In the conversation, and as `report.md` beside the matrix:

- the findings, worst first, each with its repro and the devices where it holds;
- the skips, grouped by reason: what the user must test by hand on a real phone;
- the coverage: devices, screens, attacks, time spent.

Then put each device back as it was (DEVICES.md, Restore), and tell the user what the run left behind: test accounts, records, files, each change to the local database.

Done when the report is written and the devices are restored.
