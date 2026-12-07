# Devices and conditions

## The phones

Per platform, the foldable and a standard size; the smallest phone only when there is no foldable. The project's docs may name their own (e.g. the maquette's width).

| Slot | iOS simulator | Android emulator (avdmanager profile) |
| --- | --- | --- |
| Foldable | iPhone Duo (an iOS 27.1+ runtime) | `pixel_9_pro_fold` (else `pixel_fold`, `7.6in Foldable`) |
| Standard | iPhone 18 Pro, else the latest base iPhone (iPhone 17: same 402 x 874 pt) | `pixel_9` |
| Smallest, without a foldable | iPhone 13 mini, else iPhone 16e or SE | `small_phone` |

What each screen covers, in points: the iPhone Duo folded is 466 x 678 with its status bar down the right side, about 378 x 678 left to the app: the 13 mini's width (375 x 812) and the shortest height. Unfolded it is 669 x 951 with the UI in landscape, 951 wide. A standard iPhone is 402 x 874 with its island and home indicator. The narrow-and-tall case (a mini) stays untested next to a foldable: say so in the report.

## Finding or creating them

List what exists: `xcrun simctl list devices available`, `xcrun simctl list devicetypes`, `xcrun simctl list runtimes`; `emulator -list-avds`, `avdmanager list device -c`, `sdkmanager --list_installed`.

Each command below needs the user's yes first: it creates a device, and the downloads weigh gigabytes.

- iOS simulator: `xcrun simctl create "<name>" <devicetype-id> <runtime-id>`. A missing runtime: `xcodebuild -downloadPlatform iOS`. A device type the installed Xcode lacks (the Duo before iOS 27.1) means a newer Xcode: the slot is a skip.
- Android emulator: `sdkmanager "system-images;android-<api>;google_apis;arm64-v8a"` (x86_64 on Intel), then `avdmanager create avd -n <name> -k "system-images;android-<api>;google_apis;arm64-v8a" -d <profile>`.

A simulator build of the app installs on every simulator of the same platform: build once, install on each.

## Driving the devices

With argent installed, drive every device through its tools and read its skills first (device interaction, React Native workflow, screen recording); take tap targets from the accessibility tree, never from screenshot pixels. Without it, `xcrun simctl` and `adb`. Two devices on one dev server: address each by its own id.

A motion check (a sheet, a scroll, a zoom, a fade) needs a recording: record, act, stop, then pull frames (`ffmpeg -i rec.mp4 -vf "fps=8,scale=200:-1,tile=8x2" -frames:v 1 frames.png`) and read them.

## Spamming

With argent, a `gesture-tap` with `clickCount` (up to 10) lands its taps as one gesture, inside the double-tap window; a longer burst is a `run-sequence` of `gesture-tap` steps with `delayMs: 0`. Without argent, `adb shell input tap <x> <y>` takes a few hundred ms per tap, a slow burst only; on the iOS simulator, skip.

## Watching

| What | iOS simulator | Android emulator |
| --- | --- | --- |
| JS errors and warnings | the dev server's output; argent `debugger-log-registry` | same |
| Native crash | the newest `.ips` naming the app in `~/Library/Logs/DiagnosticReports/` | `adb logcat -b crash` |
| Requests | argent `view-network-logs`, `native-network-logs`; a fake backend: its records | same |
| Renders | argent `react-profiler-start` / `react-profiler-stop` around the burst | same |
| Frames | a recording, read frame by frame | same |
| Memory | argent `native-profiler-start` / `native-profiler-stop` | `adb shell dumpsys meminfo <pkg>`, before and after the burst |
| App storage | key-value stores through the debugger (argent `debugger-evaluate`); files in `xcrun simctl get_app_container <udid> <bundle> data` | the debugger; files: `adb shell run-as <pkg> ls -R` (debug build) |

## Setting each condition

`<udid>` is the simulator, `<pkg>` / `<bundle>` the app id.

| Condition | iOS simulator | Android emulator |
| --- | --- | --- |
| Dark / light | `xcrun simctl ui <udid> appearance dark` | `adb shell cmd uimode night yes` |
| Largest text | `xcrun simctl ui <udid> content_size accessibility-extra-extra-extra-large` | `adb shell settings put system font_scale 2.0` |
| Position | `xcrun simctl location <udid> set <lat>,<lon>` | `adb emu geo fix <lon> <lat>` |
| Moving position | `xcrun simctl location <udid> start <lat>,<lon> <lat>,<lon>` | successive `geo fix` |
| No position | `xcrun simctl location <udid> clear` | `adb shell cmd location set-location-enabled false` |
| Permission | `xcrun simctl privacy <udid> grant\|revoke\|reset location\|photos <bundle>` (argent: settings-permissions) | `adb shell pm grant\|revoke <pkg> android.permission.<NAME>` |
| Offline | the app's own offline toggle; the simulator shares the Mac's network: cutting it needs the user | `adb shell cmd connectivity airplane-mode enable` |
| Slow network | Network Link Conditioner on the Mac, if installed; else skip | `adb emu network speed edge` and `adb emu network delay gprs` |
| Kill | `xcrun simctl terminate <udid> <bundle>` (argent: restart-app) | `adb shell am force-stop <pkg>` |
| Expired session | the debugger overwrites the stored token with a junk value, then a relaunch | same |
| Process death in background | skip from the command line | background the app, then `adb shell am kill <pkg>` |
| Low memory | skip from the command line | `adb shell am send-trim-memory <pkg> RUNNING_CRITICAL` |
| Deep link | `xcrun simctl openurl <udid> <url>` | `adb shell am start -a android.intent.action.VIEW -d "<url>"` |
| Fold / unfold | argent fold tool (iPhone Duo) | argent fold tool, or `adb emu fold` / `adb emu unfold` |
| Navigation bar | none | three buttons: `adb shell cmd overlay enable com.android.internal.systemui.navbar.threebutton` (gestures: `...navbar.gestural`) |
| Incoming call | skip | `adb emu gsm call 5551234` |
| Low battery | skip | `adb shell dumpsys battery set level 5` (`dumpsys battery reset` after) |

## Restore

After the pass, put each device back: appearance, text size (`content_size large`, `font_scale 1.0`), location cleared, permissions reset, airplane mode off, network speed `full`, three-button or gesture navigation as it was, `dumpsys battery reset`, the session signed back in when the user had one. Keep the app's data unless the user asks to clear it.
