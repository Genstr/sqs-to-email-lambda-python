# Copilot Project Guidelines: SQS to Email Lambda (Python)

This document provides authoritative guidance for AI assistants (and human contributors) working on this repository. Follow these instructions to avoid redundant analysis and ensure consistency.

## 1. Project Overview
AWS Lambda (Python) processes SQS event batches. Each SQS record body contains an email instruction. Valid messages (type == "email") are rendered into an HTML email using a simple Velocity-like template and sent via Amazon SES. Invalid or malformed messages are logged and skipped without failing the entire batch.

## 2. Architecture Summary
Components (located in `sqs_to_email_lambda/`):
- `lambda_handler.py`: AWS Lambda entry point (function: `lambda_handler`).
- `processor.py`: Orchestrates per-record parsing, validation, rendering, and sending.
- `models.py`: Dataclasses (`EmailMessage`, `EmailTarget`) modeling the payload.
- `template_renderer.py`: `SimpleVelocityRenderer` (minimal Velocity subset: `$subject`, `#foreach( $item in $properties )`).
- `email_service.py`: `EmailService` wraps SES `send_email`.
- `config.py`: Loads environment-based configuration and default template.
- `logging_utils.py`: Provides a consistently configured logger.
- `exceptions.py`: Domain exception `InvalidMessageFormat`.

## 3. Expected Message Schema (SQS Body JSON)
```
{
  "type": "email",
  "target": {
    "recipients": ["user@example.com"],
    "copy": ["cc@example.com"],
    "subject": "Subject"
  },
  "properties": [ {"Key": "Value"}, {"Other": 123} ],
  "body": "Optional free text (currently not injected unless template uses it)",
  "template": "Optional override template string"
}
```
Notes:
- `type` must be `email` (case-sensitive) or message is treated as invalid.
- `recipients` may be empty: send is skipped with a warning.
- `copy` optional (may be empty list).
- `properties` is a list of dicts. Each dict can have multiple key/value pairs; they appear as comma-separated `key: value` segments per `<li>`.
- `template` optional; falls back to default.

## 4. Template Rendering Rules
Supported features only:
- `$subject` → replaced with target subject.
- `#foreach( $item in $properties ) ... #end` → Iterates each dict in `properties`.
- Inside loop: occurrences of `$item` replaced with formatted string: `k1: v1, k2: v2, ...`.
Unsupported (intentionally): nested loops, conditionals, complex Velocity syntax, escaping, expressions.

## 5. Logging Conventions
- Use logger from `logging_utils.get_logger()`.
- Key events logged at INFO: lambda invocation, per-record processing start, completion summary, SES success.
- Errors at ERROR: invalid JSON, invalid type, unexpected exceptions, SES failures.
- Warnings at WARNING: missing recipients (skipped send).
- Avoid logging full sensitive content; minimal context only.

## 6. Error Handling Strategy
- Invalid or malformed messages: appended to results with status `invalid`; processing continues.
- Unexpected exceptions: status `error`; processing continues.
- Function always returns 200-style success (Lambda's success path) with a result summary: `{ "results": [ {index, status, ...}, ... ] }`.

## 7. Configuration & Environment Variables
| Variable | Purpose | Default |
|----------|---------|---------|
| `AWS_REGION` / `AWS_DEFAULT_REGION` | Region for SES | `us-east-1` |
| `SOURCE_EMAIL` | Verified SES sender | `no-reply@example.com` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |

## 8. Dependencies
Runtime (packaged): in `requirements-runtime.txt`.
Development + Test: `requirements.txt` (includes moto, pytest, coverage).
AWS Lambda Python runtimes already include `boto3`/`botocore`; bundling is optional but supported via build scripts.

## 9. Build & Packaging
Artifacts:
- Use `python build.py` OR platform scripts: `scripts/build.sh` (Linux) / `scripts/build.cmd` (Windows) to produce: `dist/sqs_to_email_lambda.zip`.
Packaging steps:
1. Copy source package.
2. Install runtime deps into temp build dir.
3. Remove `__pycache__`.
4. Zip directory as deployment artifact.

## 10. Testing & Coverage
- Primary test command:
  `pytest --cov=sqs_to_email_lambda --cov-report=term-missing`
- Coverage target: ≥ 80% lines & branches.
- Test types:
  - Unit: renderer, processor logic, edge cases.
  - Integration: SES via `moto` verifying no exceptions and send path.
- Add new tests for each new feature; ensure deterministic behavior.

## 11. Branching & Commit Conventions
- Feature branches: `feature/<short-description>`
- Fix branches: `fix/<issue-or-topic>`
- Enhancement: `enhancement/<topic>`
- Commit style: Conventional-like; e.g., `feat: add retry logic for SES throttling`.
- Avoid massive unrelated changes in one commit.

## 12. Pull Request Checklist
Before opening / updating a PR:
- [ ] All tests pass locally.
- [ ] Coverage ≥ 80% (attach report snippet or summary).
- [ ] No new flake8/mypy issues if static tools are added later.
- [ ] Artifact builds (`python build.py`).
- [ ] Docs / README updated if behavior or config changes.
- [ ] No secrets or hard-coded credentials.
- [ ] Minimal logging of sensitive payloads.

## 13. Extending the Processor
To add new message `type`:
1. Introduce new dataclass fields if needed in `models.py`.
2. Update `processor.py` with a dispatch branch (keep existing email path intact).
3. Add dedicated tests for new type.
4. Document in README & guidelines.

## 14. Template System Enhancements (If Needed)
Rules for safe extension of `SimpleVelocityRenderer`:
- Maintain pure function-like behavior (no side effects).
- Add new syntax under explicit tests.
- Reject or sanitize unsafe constructs (no direct Python execution).
- Provide fallback for unknown tokens (ignore rather than crash).

## 15. Performance Considerations
- Typical SQS batch size small (<=10 by default). Complexity adequate: O(N * P) where P = properties.
- Avoid heavy imports or network calls inside loops; clients created once (e.g., SES client is cached in `EmailService`).

## 16. Security & Compliance
- Do not log full personal data or email bodies unless essential.
- Ensure SES sender and recipients verified in sandbox.
- Future: consider rate limiting or DLQ for persistent failures.
- No dynamic code evaluation or template execution beyond whitelisted pattern.

## 17. Logging Format Consistency
The logger uses format: `timestamp | LEVEL | logger_name | message`.
When adding logs—prefer structured context via `extra={...}` rather than string concatenation.

## 18. Adding Dependencies
- Add runtime deps to `requirements-runtime.txt` and dev/test deps to `requirements.txt`.
- Rebuild artifact after dependency changes.
- Keep versions pinned for reproducibility.

## 19. Local Development Quick Start
```
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest --cov=sqs_to_email_lambda
python build.py
```

## 20. Common Task Recipes
| Task | Steps |
|------|-------|
| Add property to email payload | Update `models.py`, adjust renderer if display changes, test coverage. |
| Change default template | Modify `config.py:default_template`, update README & tests referencing output. |
| Improve error classification | Add new exception subclass in `exceptions.py`, catch in `processor.py`. |
| Add plain-text alternative | Modify `email_service.send` to include `Text` body section. |
| Add structured JSON logging | Replace formatter in `logging_utils.py` (ensure tests updated if they rely on log text). |

## 21. AI Assistant (Copilot) Operational Rules
When responding to future modification requests:
1. SEARCH FIRST: Inspect existing symbols before suggesting or editing.
2. MINIMIZE DIFFS: Only change what is required; preserve formatting.
3. UPDATE TESTS: Any functional change must include/adjust tests.
4. VALIDATE BUILD: Re-run tests & rebuild artifact after changes.
5. MAINTAIN COVERAGE: Refuse to merge changes that reduce coverage below threshold without justification.
6. DO NOT introduce new templating engines or heavy frameworks without explicit instruction.
7. KEEP OOP boundaries: Rendering logic stays in renderer; sending logic in service; orchestration in processor.
8. AVOID duplication—prefer refactor if similar logic added.
9. DOCUMENT non-trivial design changes in both README and this guidelines file if structural.
10. CHECK ENV references before adding new environment variables.

## 22. Return Structure of Lambda
```
{
  "results": [
    {"index": 0, "status": "sent", "message_id": "..."},
    {"index": 1, "status": "invalid"},
    {"index": 2, "status": "error"}
  ]
}
```
Statuses allowed: `sent`, `invalid`, `error`.

## 23. Handling SES Failures
Current behavior: log error, return `message_id: None`. Future extension: implement retries with exponential backoff (respecting Lambda timeout) or use EventBridge DLQ.

## 24. Future Enhancements (Backlog Ideas)
- Add plain-text alternative email part.
- Add configurable property formatting (e.g., bullet order or key sorting).
- Support `reply-to` addresses.
- Add structured JSON logging option (toggle by env var `JSON_LOGS=true`).
- Schema validation via `pydantic` (optional) for stricter payload checking.
- Dead-letter queue integration metrics.

## 25. Glossary
| Term | Meaning |
|------|---------|
| SQS Event | Lambda trigger input containing `Records` array. |
| SES | Amazon Simple Email Service. |
| Properties | List of key-value dicts displayed as `<li>` entries in email. |
| Renderer | Converts template + context into HTML. |
| Processor | Coordinates parsing, rendering, SES sending for each record. |

## 26. Support / Ownership
Primary code paths are intentionally small; modifications should remain lightweight. If complexity increases, consider introducing separate modules (e.g., `validation.py`, `formatters.py`).

---
Maintainers & AI assistants: Adhere strictly to these guidelines to ensure reliability, predictability, and low cognitive overhead for future updates.
