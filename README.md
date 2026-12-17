# csv-schema-lint

[![CI](https://github.com/rahmatanik/csv-schema-lint/actions/workflows/ci.yml/badge.svg)](https://github.com/rahmatanik/csv-schema-lint/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white) ![Stdlib only](https://img.shields.io/badge/dependencies-stdlib%20only-brightgreen) ![License](https://img.shields.io/badge/license-MIT-blue)

Bad rows are cheaper to catch before an import than after. Describe your columns once in JSON and
lint any CSV — before it goes into GoHighLevel, Systeme.io, WooCommerce, Mailchimp or a database.

```bash
pip install .
csv-lint examples/contacts.csv --spec examples/contacts.spec.json
```
```
row 2, name: value is required
row 2, age: 200 is above 120
row 2, plan: must be one of ['free', 'pro', 'team']
row 3, email: duplicate of row 1
...
```

Exit code is `1` when anything is wrong (use it in CI or a pre-import script); `--json` gives
machine-readable output.

## Spec

```json
{ "columns": {
    "email": { "type": "email", "required": true, "unique": true },
    "age":   { "type": "int", "min": 0, "max": 120 },
    "plan":  { "enum": ["free", "pro", "team"] },
    "zip":   { "regex": "^[0-9]{4,5}$" } },
  "allow_extra_columns": false }
```

Types: `str` (default), `int`, `float`, `email`, `date` (ISO), `bool`. Rules: `required`, `unique`
(case-insensitive), `regex`, `enum`, `min`, `max`.

```python
from csv_lint import validate
issues = validate(open("contacts.csv").read(), spec)   # [Issue(row, column, code, message)]
```

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
```

## License

MIT © Rahmat Ullah
