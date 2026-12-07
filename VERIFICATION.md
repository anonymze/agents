# Verification

- Exercise the changed behavior through its normal entry point. For UI changes, check the affected screens and interactions in each supported theme and at the project's applicable mobile, tablet and desktop breakpoints. Remove temporary artifacts you created for verification.
- If the project has no tests, verify manually, even if a test runner is installed. Adding the first test, new test tooling, coverage configuration or a permanent flow recording requires an explicit request.
- In an existing suite, cover behavior callers rely on through a public interface. For a reproducible bug, confirm the regression test fails before the fix and passes afterward. Use the `tdd` skill for test-first work.
- When a rule must hold across many inputs or action sequences, check it against an independently defined expectation using the project's existing tools.
