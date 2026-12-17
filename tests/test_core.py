import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from csv_lint import validate, validate_file
from csv_lint.cli import main

SPEC = {
    "columns": {
        "email": {"type": "email", "required": True, "unique": True},
        "age": {"type": "int", "min": 0, "max": 120},
        "plan": {"enum": ["free", "pro"]},
        "zip": {"regex": "^[0-9]{4}$"},
        "joined": {"type": "date"},
        "active": {"type": "bool"},
    }
}


def codes(issues):
    return sorted((i.row, i.column, i.code) for i in issues)


class LintTests(unittest.TestCase):
    def test_clean_file_has_no_issues(self):
        csv_text = "email,age,plan,zip,joined,active\na@x.io,30,pro,1207,2026-01-02,yes\n"
        self.assertEqual(validate(csv_text, SPEC), [])

    def test_reports_each_problem_with_row_and_column(self):
        csv_text = "email,age,plan,zip,joined,active\nbad,200,gold,12,2026-13-40,maybe\n,x,,,,\n"
        self.assertEqual(codes(validate(csv_text, SPEC)), [
            (1, "active", "type"), (1, "age", "max"), (1, "email", "type"), (1, "joined", "type"),
            (1, "plan", "enum"), (1, "zip", "regex"), (2, "age", "type"), (2, "email", "required"),
        ])

    def test_unique_is_case_insensitive_and_names_the_first_row(self):
        issues = validate("email\nA@x.io\nb@x.io\na@X.io\n", {"columns": {"email": {"type": "email", "unique": True}}})
        self.assertEqual([(i.row, i.code) for i in issues], [(3, "unique")])
        self.assertIn("row 1", issues[0].message)

    def test_missing_and_extra_columns(self):
        issues = validate("email,junk\na@x.io,1\n", {"columns": {"email": {}, "name": {"required": True}}, "allow_extra_columns": False})
        self.assertEqual(codes(issues), [(0, "junk", "extra_column"), (0, "name", "missing_column")])

    def test_bundled_example_fails_and_cli_exit_code(self):
        root = Path(__file__).resolve().parents[1]
        csv_p, spec_p = root / "examples/contacts.csv", root / "examples/contacts.spec.json"
        self.assertGreater(len(validate_file(csv_p, spec_p)), 5)
        self.assertEqual(main([str(csv_p), "--spec", str(spec_p)]), 1)


if __name__ == "__main__":
    unittest.main()
