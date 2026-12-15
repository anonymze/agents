# Security

- When changing access to data or actions, verify authorization where the operation runs. Check both an allowed caller and a caller who should be denied.
- When handling credentials, use the project's secret store and redact values from logs, examples and reports.
- An env file git does not track (`.env`, `.env.local`, `.env.production`...) may hold production secrets, whatever its name: read only its variable names and whether each is set (`cut -d= -f1`). A check that needs a value goes through the process that loads it, e.g. a request to the running server.
- For a cryptography inventory or a post-quantum migration review, use skill `post-quantum-audit`.
