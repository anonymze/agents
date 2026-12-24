---
name: stress-test-verify
description: Verify a change by running the actual software and trying to break it. Use before shipping any behavioral change.
user-invocable: true
---

1. Build and run the project using its existing tooling.
2. Test the changed behavior as a real user would. Try to break it with relevant edge cases, unexpected input, repeated actions, and interrupted workflows.
3. Report exactly what you tested, what happened, and what you could not verify. If the project fails to build or run, report the error.

A successful build or passing tests alone is not proof that the feature works.
