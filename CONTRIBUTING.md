# Contributing

Thanks for helping build Agent Black Box.

- Keep the core event schema provider-independent.
- Instrument observable application events only; do not claim to expose hidden model reasoning.
- Never commit credentials, API keys, or private user data.
- Add tests for behavior changes and update documentation where needed.

## Workflow

1. Open an issue describing the change.
2. Create a focused branch from `main`.
3. Add or update tests.
4. Run the relevant test suite.
5. Open a pull request with a summary and testing notes.

Use concise commit messages such as `feat: add trace ingestion endpoint` or `fix: redact authorization headers`.
