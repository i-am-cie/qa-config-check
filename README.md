# qa-config-check

Offline, deterministic configuration validation for QA work. Pure Python
standard library — no database, no API keys, no third-party runtime dependency.

Part of the QA helper toolkit:

- [qa-data-factory](https://github.com/i-am-cie/qa-data-factory) — test data, validators, boundary values, masking
- [qa-coverage-matrix](https://github.com/i-am-cie/qa-coverage-matrix) — requirement-to-case coverage
- [qa-bug-tracker](https://github.com/i-am-cie/qa-bug-tracker) — defect ledger, state machine, duplicates, aggregation
- [qa-assertions](https://github.com/i-am-cie/qa-assertions) — reusable numeric/text/collection/mapping checks
- [qa-report-parser](https://github.com/i-am-cie/qa-report-parser) — JUnit/pytest report parsing
- **qa-config-check** — schema-based config validation, environment parsing, issue report

## Features

- **Field schema** — declare required/optional, expected type, enum choices, numeric or length bounds, non-empty rule and default per field.
- **Whole-config validation** — collect every problem at once (`missing` / `type` / `enum` / `range` / `empty`) instead of failing on the first one.
- **Environment parsing** — coerce env vars to `str` / `int` / `float` / `bool`; unparseable values are recorded as type issues.
- **Defaults** — fill configured defaults for optional missing fields.
- **Markdown report** — issue totals, per-code breakdown and a per-field problem list.

## Install

No install required for use: add `src/` to `PYTHONPATH`, or install in editable mode.

```bash
pip install -r requirements-dev.txt   # pytest only, for tests
```

## Quick start

```python
from qa_config_check.schema import FieldSpec
from qa_config_check.validator import validate, is_valid
from qa_config_check.report import render_markdown

specs = [
    FieldSpec("host", type_=str, nonempty=True),
    FieldSpec("port", type_=int, min=1, max=65535),
    FieldSpec("env", choices=["dev", "staging", "prod"]),
    FieldSpec("retries", required=False, type_=int, default=3),
]

issues = validate({"host": "localhost", "port": 8080, "env": "dev"}, specs)
print(is_valid(issues))          # True
print(render_markdown(issues))
```

From environment variables:

```python
from qa_config_check.env import from_environment

config, issues = from_environment(specs)
```

## Layout

```
src/qa_config_check/
  schema.py    # FieldSpec declaration
  validator.py # Issue, validate, is_valid, apply_defaults
  env.py       # env var coercion and from_environment
  report.py    # summarize and Markdown renderer
tests/
  test_validator.py
  test_env.py
  test_report.py
```

## Tests

```bash
pytest tests/ -q
```

CI runs the same suite on push and pull request to `main` (Ubuntu, Python 3.12).

## License

MIT © 2026 cie
