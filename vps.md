## OVH VPS environment

This is an Ubuntu 26.04 x86_64 VPS with 4 vCPUs and 7.6 GiB RAM. Choose a reachable target for each UI check and report which platform you exercised.

- Web: run Playwright headless by default. For a headed browser, use `xvfb-run -a`. Check that the Chromium revision matches the project's Playwright version.
- Apple: native builds and iOS or tvOS simulators require a Mac with Xcode. Use a configured remote Mac for those checks.
- Android: check for an adb device or a configured AVD before running native tests. Local accelerated emulation needs access to `/dev/kvm`; the ubuntu account lacked it at setup.
- Argent: use its device list when the MCP server is available. The initial VPS check found no global Argent CLI, Android SDK tools on PATH, or default AVD. Recheck when the environment changes.
