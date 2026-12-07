# Implementation

- Before writing new code, grep the repo for existing env vars, helpers, conventions, and patterns. Reuse instead of duplicating.
- Comments are a last resort, only for genuinely hard code to understand or instructions for a next LLM task that it should know.
- Keep standing guidance version-neutral. Link to official documentation entry points and look up the applicable release when doing the work.
- When designing a module boundary or public interface, use `codebase-design`.
- Read [Effect TS & Effect UI](./EFFECT.md) when evaluating Effect for a TypeScript workflow or changing Effect or Effect UI code.
