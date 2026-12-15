---
name: audit-skeletons
description: Audit or resize loading skeletons with Playwright when they differ from the loaded UI or cause layout shifts.
---

First measure the fully loaded UI in different states and viewport sizes with Playwright. Compare each skeleton with the corresponding content at the same width, including dimensions, spacing and alignment. For an audit only, report the differences and stop.

Size the Skeleton components to match those measurements. Use the actual row count when known. Otherwise, favor the lower end of the typical range. For example, if a list can contain 1 to 11 rows, show 3 skeleton rows by default.

Verify each fix with before and after screenshots at the same viewport size. If surrounding content moves when the skeleton disappears, use `fix-layout-shift` to investigate.
