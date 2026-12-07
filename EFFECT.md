# Effect TS & Effect UI

## When to use Effect

Prefer Effect for TypeScript workflows that benefit from typed errors, structured concurrency, dependency injection, or scoped resources. Keep straightforward workflows in plain TypeScript. Get approval before migrating an existing UI framework to Effect UI.

## Before editing

1. For a new adoption, look up the latest stable Effect release at the time of the task. For an existing installation, use the target package's manifest and lockfile to identify the exact Effect and Effect UI versions. During an approved upgrade, use the target release and its migration guide.
2. Start at the [official Effect docs](https://effect.website/docs/) and select the release identified above for APIs, UI examples, and language tooling. Verify imports against the package exports. Load the relevant [official Effect skills](https://github.com/Effect-TS/skills) when available. Read the installed package's `node_modules/effect/AGENTS.md` in full and consult `node_modules/effect/src`, tests, and examples. For material missing locally, use the matching release in the [canonical Effect repository](https://github.com/Effect-TS/effect).
3. If you need more source context, follow the [official agent workflow](https://effect.website/blog/the-one-weird-git-trick-that-makes-coding-agents-more-effect-ive). Use [Effect Solutions](https://effect.solutions) for supplementary examples only when they match the installed version.

## Workflows

- Compose lazy effects and run them at application boundaries. Model expected failures as typed domain errors. Use `Context` and `Layer` for dependencies that need injection.
- Bound concurrency and resource usage. Scope child work and resource cleanup to their owner so cancellation releases what it acquired.
- Retry writes only when replay is safe. For example, retry a payment request only if the server deduplicates the same idempotency key or you have confirmed the first attempt was never applied.

## Effect UI

- Model holds state. Messages describe events. Update derives the next model and any commands. View renders the model and emits messages. Keep Update and View pure.
- Use Commands for one-off asynchronous work and Subscriptions for ongoing events. Prevent stale results from changing current state. For example, discard a search response when its request ID no longer matches the active search.

## Verification

Enable TypeScript `strict`. For Effect UI, also enable `exactOptionalPropertyTypes`. Run the compatible official language tooling, type checks, lint, relevant tests, and affected builds. Exercise failure, cancellation, and cleanup paths where they apply.
