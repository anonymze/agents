# Attacks

The columns of the matrix. A section applies when the app has what it attacks; each item is a move to make on every screen or flow it touches. The e.g. lines come from real findings.

## Spam (every app)

- Every tappable control of the screen, spammed. A write (save, send, add, delete, download): one request, one record. Something that navigates: one screen opens, and one back returns.
- Switches, chips, checkboxes: an odd burst, then an even one. Once settled, the control shows the last tap, and still does after a relaunch.
- A sheet, a menu, a picker, a modal: opened and closed in a burst, the Android back button included.
- Tabs; pull to refresh; a list flung up and down while it loads; pinch, swipe, drag and long press, repeated.
- A field focused and left in a burst; its submit key in a burst.
- After each burst, the app answers the next tap at its baseline and the logs stay clean; anything slower is a **slow** finding, measured as Performance says.

## Races (the app writes)

- Save, then back or close at once; submit, then kill.
- Delete a row, then tap where the next row slides in; delete an item, then edit it from another screen.
- A switch flipped while its request is in flight; flipped offline, then back online.
- One record changed from two screens close together: the last write wins, or the app says which one lost.
- Sign out while a write waits, during an upload, during a download.

## Auth (the app has sign-in)

Walk every state: never signed in; signing in, killed at each step; signed in; session expired (DEVICES.md: expired session); signed out; account deleted; a second account after the first.

- Gate: every route that needs a session, signed out, through every door: a deep link, back right after the sign-out (button, edge swipe, Android back), a kill and relaunch, the id of another account's record. Each lands on the sign-in and shows none of the account's data, not even for a frame.
- Residue: list the app's storage (DEVICES.md, Watching) before the first sign-in, then after a sign-out and after an account deletion: each key or file left has a reason the project states (e.g. a device preference). Then sign in as a second account: nothing of the first shows (records, drafts, caches, a screen's state), and nothing the first queued goes out under the second.
- Replay: the old token put back after a sign-out or a deletion, then a relaunch: the app lands signed out once the backend refuses it (a fake backend accepts anything: skip).
- The sign-in spammed: the send-code button (count the codes sent), a wrong code (a limit that says so), the sign-in button (one session), the sign-out confirm.
- Account deletion, on a test account: the confirm spammed (one deletion), offline, with writes waiting; then a relaunch, a sign-in with the same method, its old deep links: what the project promises, and nothing of the deleted account.
- The session expiring mid-use: one trip to the sign-in, no loop, unsent writes kept or announced as lost.

## Interruptions

- The app killed at each step of each multi-step flow (a form, an onboarding, a scan): it resumes what costs to redo, restarts what is quick, and leaves nothing half-done.
- Killed mid-write, then relaunched: the write landed once or not at all, and the screen shows which.
- Background then foreground: short, after minutes, and in a burst; timers, subscriptions and state resume.
- Ten kills and relaunches in a row; a cold start on a cache saved by an older build.
- A permission revoked while the app runs (Android restarts the process): the app comes back on its feet.
- Deep links: with the app closed and open, malformed, to an id that does not exist, to a screen with nothing behind it to go back to.
- Process death in the background, low memory, an incoming call, a low battery (DEVICES.md).

## Input (the app has fields or search)

- Hostile text: 10,000 characters pasted, emoji (flags, joined families), right-to-left text, only spaces, leading and trailing spaces, markup and quotes (`<b>x</b>`, `'; --`, `{{x}}`): stored and shown back exactly as typed, as plain text.
- Numbers and dates at their edges: 0, negative, huge, far in the past or the future.
- Paste where typing is expected; each field's length limit.
- Required fields: submitting shows the error on the field itself (a shake, a scroll to it), the button stays active where a field can carry the error; no red error text.
- The keyboard hides no focused field and no submit button, and leaves with the screen or sheet that raised it.
- Native pickers (dates, times): the whole field opens them, on both platforms.
- A form left with content: it asks before discarding.
- Search: accents, several words, special characters, no result.

## Data (the app stores records)

- Each kind of record created, edited and deleted, online and offline.
- An empty account, one item, many, items waiting on a server step (a verification, a sync).
- Hundreds of records made fast (spam the create), then scrolled, searched, filtered: only rows near the screen mount, scroll stays smooth.
- Recycled rows show their own item's state (an expanded text, a carousel position), never another row's.
- The largest content the app can hold (downloads, photos): storage used, start time.

## Network

- Offline from launch (cold cache too), offline mid-session, back online: what needs the network says so, nothing spins forever, queued changes go out on return.
- The network cut and restored in a burst: queued changes go out once.
- Online-only actions while offline: the entry stays visible and says why.
- The network lost during a long action (an upload, a download): it ends, says what happened, and can be done again.
- A slow network: loaders end, timeouts fire with a way forward.
- A change made offline, the app killed, relaunched, back online: the change shows after the relaunch and reaches the server once. e.g. a note with a photo made offline then edited lost its photo on sync.
- Downloaded content offline (guides, offline maps) against content not downloaded.

## Location (the app uses GPS)

- Permission never asked, denied, granted once, granted, approximate only (iOS Precise off, Android coarse): each screen still works and says what it needs.
- Location services off system-wide.
- A position far from the app's content, a moving position, no fix yet at launch: where the map opens, what "near me" shows.
- The locate-me control with no permission or no fix, and in a burst.

## Other permissions

- Camera, photo library (iOS limited selection included), notifications, contacts...: denied, then granted from the system settings (iOS never asks twice). Each denial leaves a way forward.

## Maps (the app has maps)

- Zoom to both ends: pinch, double tap, the zoom buttons, each in a burst. Clustered and unclustered levels both look right.
- Pan, fling, recenter, locate me, in bursts; a whole-world view when the app has one.
- Offline maps: inside and outside the downloaded zoom range and area (missing tiles say so or stay acceptable).
- Map ornaments (logo, attribution, buttons): each stays in place or follows what covers the map, as the screen's map buttons do. e.g. a map logo that lagged behind a moving sheet.
- Taps on map features (pins, areas), one and in a burst: they are often missing from the accessibility tree; tap by map coordinates.
- Smoothness of pan and zoom with the app's real data volume.

## Sheets (the app has bottom sheets)

- Each detent (e.g. peek, about half, full), and fully closed.
- Moved by drag and by tap, slowly, flung, and between detents in a burst; closed by swipe, backdrop tap, close button, and the Android back button.
- Reopened after a close: it starts clean.
- What rides the sheet (map buttons, a logo, a floating button) follows it frame by frame, and fades where the screen fades it.
- A sheet over a sheet; the keyboard open inside a sheet; a scrolling list inside a sheet against the sheet's own drag.

## Navigation

- Back by button, iOS edge swipe, Android back button and back gesture, on every screen; a screen that blocks back on purpose.
- Tabs: each keeps its state and scroll position when left and reopened; a list keeps its scroll position when you come back to it.
- Every flow left at every step, every way (close, back, kill): it lands on a state the app can go on from.

## Display

- Each device size, the content laid out for it: nothing cut, overflowing or overlapping. e.g. a date pill whose month names ran out of the pill on the smallest phone.
- The foldable folded, unfolded, and folded or unfolded while a screen is open, once and in a burst: the layout follows the new width live, a side status bar or rail takes its strip. Rotation the same, where the app rotates.
- Safe areas on every edge a screen touches: the notch or island, the home indicator, the Android navigation bar (gestures and three buttons).
- The largest system text size: labels wrap instead of cutting, fixed-height boxes still hold their text.
- Dark mode and light mode: contrast, images, a map style that follows the theme.
- The day changing (midnight) and another time zone, where the app shows dates or "today".

## UI

- Skeleton to content with no jump; counters and labels that change keep their box.
- Text cut where it should be (lines, ellipsis), and whole everywhere else.
- Animations smooth and finishing, even when restarted in a burst; press feedback on everything tappable; no flash when a sheet or screen mounts.
- Images: loading, cached, offline, missing.
- Toasts: readable, above sheets, gone on their own; a burst of them stays readable.

## Performance

- Cold start time; scroll, map and sheet smoothness with real data volume.
- Under spam and volume: renders per tap, dropped frames, memory before and after (DEVICES.md, Watching). A cost that grows with each repetition (memory that never comes back, a render count that climbs) is a **slow** finding even when one tap looks fine.
- Emulators run on desktop hardware: a slow phone's performance is approximate at best; report it as approximate.

## Accessibility

- A screen reader (VoiceOver, TalkBack): labels, reading order, every action reachable.
- Touch targets of 44 pt at least; reduced motion honored.

## Skips: what the tools cannot reproduce

Write these cells `skip: <reason>` and list them in the report for a test by hand on a real phone:

- The camera on the iOS simulator (no camera): scans, photo capture. The photo library works.
- Haptics: felt on a physical phone only.
- Real GPS signal quality (drift, accuracy, indoor loss).
- In-app purchases against the stores' sandboxes.
- Phone calls, SMS and other system interruptions on iOS (Android: `adb emu gsm call`).
- Low battery and thermal states on iOS (Android: `dumpsys battery`).
- Bluetooth, NFC, cellular handover.
- Manufacturer skins (a Samsung's system UI).
- Low memory on iOS from the command line.
