"""Regression tests for the report, file contract, empty input and CLI."""
import csv
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from report import ROOT, main, report


class PortfolioReportTest(unittest.TestCase):
    def setUp(self) -> None:
        self.source = ROOT / "data/observations.csv"
        with self.source.open(newline="") as stream:
            self.fixture = list(csv.reader(stream))

    def test_reference_results(self) -> None:
        _, rows, metrics = report(self.source)
        expected = json.loads((ROOT / "tests/reference.json").read_text())
        self.assertEqual(metrics, expected["metrics"])
        self.assertEqual(rows, expected["rows"])

    def test_csv_export_matches_evaluated_rows(self) -> None:
        stream = io.StringIO()
        with patch.object(sys, "argv", ["report.py", "--csv"]), redirect_stdout(stream):
            main()
        exported = list(csv.DictReader(io.StringIO(stream.getvalue())))
        fields, rows, _ = report(self.source)
        self.assertEqual(list(exported[0]), fields)
        self.assertEqual(len(exported), len(rows))

    def test_empty_input_preserves_output_schema(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty.csv"
            path.write_text(",".join(self.fixture[0]) + "\n")
            fields, rows, _ = report(path)
            self.assertGreater(len(fields), 1)
            self.assertEqual(rows, [])

    def test_invalid_files(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            for content in ["wrong\n", ",".join(self.fixture[0]) + "\nshort\n"]:
                path.write_text(content)
                with self.assertRaises(ValueError):
                    report(path)
            with patch.object(sys, "argv", ["report.py", "--input", str(path)]):
                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                    main()
                self.assertEqual(exc.exception.code, 2)

    def test_json_cli(self) -> None:
        stream = io.StringIO()
        with patch.object(sys, "argv", ["report.py"]), redirect_stdout(stream):
            main()
        self.assertEqual(len(json.loads(stream.getvalue())["metrics"]), 3)
