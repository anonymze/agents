---
name: mega-crackhead-boost-with-tests
description: Use for an ambitious performance and simplification pass that turns past bugs into property tests and checks implicit invariants.
---

- Make this 100x faster.
- Delete half the codebase without breaking anything.
- Turn every bug we've ever fixed into a property test.
- Find all implicit invariants, formally prove them or find counterexamples.

Start with a reproducible benchmark and the existing checks. Review the available bug-fix history in scope. For each distinct bug, identify the property it violated, generate varied inputs, and verify the test catches the original failure where feasible.

State each invariant and its assumptions. Give a proof, a reproducible counterexample, or mark it unresolved. Passing property tests alone cannot establish a formal proof.

Profile the workload, eliminate unnecessary work and simplify in small, verifiable steps. Preserve observable behavior, public contracts and test coverage. Rerun the same benchmark and checks. Report measured speedup, production code removed versus added, and any gaps in history, tests or proofs.
