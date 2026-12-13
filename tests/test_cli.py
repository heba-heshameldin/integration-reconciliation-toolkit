import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import reconcheck as r


class Reconciliation(unittest.TestCase):
    def test_fixture(self):
        result = subprocess.run([sys.executable, "reconcheck.py", "examples/pos.csv", "examples/erp.csv",
                                 "--key", "store", "--key", "id:ref", "--amount", "total:gross",
                                 "--amount", "tax", "--tolerance", "0.01"], capture_output=True)
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report, json.loads(Path("examples/report.json").read_text()))
        self.assertEqual(report["matched"], 1)
        self.assertEqual(report["issues"][0]["changes"][0]["delta"], "-2")

    def test_precision(self):
        a = {("01",): [[r.number("1.10")]]}
        b = {("01",): [[r.number("1.11")]]}
        self.assertEqual(r.compare(a, b, ["cost"], r.number(".01"))["matched"], 1)
        self.assertEqual(r.compare(a, b, ["cost"], 0)["matched"], 0)

    def test_duplicate_missing(self):
        issues = r.compare({("1",): [[1], [1]]}, {}, ["cost"], 0)["issues"]
        self.assertEqual(issues[0]["problems"], ["duplicate_source", "missing_target"])

    def test_invalid(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            for row in ["id,id", "id,n\n,2", "id,n\n1,NaN", "id,n\n1", "id,n\n2,1,3"]:
                path.write_text(row)
                with self.assertRaises(ValueError):
                    r.read(path, ["id"], ["n"])

    def test_negative(self):
        with self.assertRaises(ValueError):
            r.compare({}, {}, [], -1)

    def test_self(self):
        path = "examples/erp.csv"
        result = subprocess.run([sys.executable, "reconcheck.py", path, path,
                                 "--key", "store", "--key", "ref", "--amount", "gross"], capture_output=True)
        self.assertEqual(result.returncode, 0)
