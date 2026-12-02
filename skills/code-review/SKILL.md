---
name: code-review
description: Review code changes for correctness, security, maintainability, tests, and regressions.
---

# Code review skill

1. Read the changed code and its callers before judging a patch.
2. Prioritize exploitable security issues, data loss, broken behavior, and backwards incompatibility.
3. Check input validation, authentication, authorization, secret handling, concurrency, retries, and error paths.
4. Verify that tests exercise behavior and failure cases; do not treat compilation as proof of correctness.
5. Report findings by severity with file/line references and concrete reproduction conditions.
6. Distinguish confirmed defects from questions and suggestions.
7. Never claim tests passed unless their actual results were observed.

This skill does not authorize modifying files, running commands, merging, or deploying.
