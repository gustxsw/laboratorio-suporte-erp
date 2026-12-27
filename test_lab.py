import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from lab import diagnose, initialize

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "demo.sqlite"
        initialize(self.path)

    def test_expected_findings(self):
        self.assertEqual(
            {(r["pedido"], r["codigo"]) for r in diagnose(self.path)},
            {("DEMO-002", "STATUS_DESATUALIZADO"), ("DEMO-002", "EVENTO_REENTREGUE"),
             ("DEMO-003", "PAGO_SEM_CONFIRMACAO"), ("DEMO-004", "VALOR_DIVERGENTE"),
             ("DEMO-007", "VALOR_DIVERGENTE")})
    
    def test_retry_is_not_double_counted(self):
        row = next(r for r in diagnose(self.path) if r["codigo"] == "STATUS_DESATUALIZADO")
        self.assertIn("confirmado=9900 centavos", row["evidencia"])

    def test_partial_and_overpaid_detected(self):
        values = [r["evidencia"] for r in diagnose(self.path) if r["codigo"] == "VALOR_DIVERGENTE"]
        self.assertTrue(any("confirmado=3000" in v for v in values))
        self.assertTrue(any("confirmado=4500" in v for v in values))

    def test_read_only_preserves_database(self):
        def checksum():
            return hashlib.sha256(self.path.read_bytes()).hexdigest()
        before = checksum()
        diagnose(self.path)
        self.assertEqual(before, checksum())

    def test_initialize_never_overwrites(self):
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            initialize(self.path)
        self.assertEqual(before, self.path.read_bytes())

    def test_missing_database_not_created(self):
        missing = self.path.with_name("missing.sqlite")
        with self.assertRaises(sqlite3.Error):
            diagnose(missing)
        self.assertFalse(missing.exists())

    def test_cli_json(self):
        exe = Path(__file__).with_name("lab.py")
        result = subprocess.run(
            [sys.executable, str(exe), "--db", str(self.path), "diagnose", "--json"],
            text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout), diagnose(self.path))

if __name__ == "__main__":
    unittest.main()
