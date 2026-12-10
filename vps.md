## OVH VPS environment

This is an Ubuntu 26.04 x86_64 VPS with 4 vCPUs and 7.6 GiB RAM. Choose a reachable target for each UI check and report which platform you exercised.

- Web: run Playwright headless by default. For a headed browser, use `xvfb-run -a`. Check that the Chromium revision matches the project's Playwright version.
- Mobile: skip iOS and tvOS simulator runs and Android emulator runs on this VPS. Run the project's applicable checks on Linux. If a change needs native UI verification, report which flow still needs testing on a device or another machine.
- Argent: for Chromium checks, use its device list if the MCP server is available.
- Git: `git add` and `git commit` need no confirmation. Before `git push`, say in one sentence what will go (branch, commits) and wait for the user's explicit yes, written or spoken. The hook lets push through here; commands that destroy work stay blocked.
