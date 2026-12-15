---
name: audit-implicit-state-machines
description: Audit implicit state machines in an app or feature and, on request, fix conflicting flags or invalid transitions.
---

Find all implicit state machines in the requested scope. By default, report findings without changing code.

Trace each workflow from its entry points through the code that reads and changes state. Look for lifecycle stages encoded across flags, nullable values, effects, request status, and persisted data. Keep independent concerns separate. For example, cached data can remain visible during a background refresh.

For each machine, name its states and map the events and conditions that move it between them. Check what happens on retries, cancellation, duplicate actions, and out-of-order responses.

Summarize every machine found, including those with no apparent issues. Number findings in order of impact. For each bug, give file and line references, the event sequence that reaches it, the broken rule, and the smallest fix. Label unproven risks separately and note any gaps in coverage.

## Fixes on request

- `fix` applies all confirmed fixes from the latest audit in scope. If there is no audit, run one first.
- `fix 1, 3` applies only findings 1 and 3 from that report. Keep the original numbering. If the report or IDs are unclear, ask before editing.

Recheck each selected finding against the current code. Fix only confirmed bugs. Make the smallest change that prevents the invalid state or transition. Follow existing project patterns and prefer discriminated unions for mutually exclusive TypeScript states. Avoid unnecessary abstractions and new dependencies.

Replay each reported failure scenario and check that valid transitions still work. Report the result by finding number, including anything skipped or unverified.
