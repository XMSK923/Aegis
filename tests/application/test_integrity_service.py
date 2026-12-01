import tempfile
import unittest

from pathlib import Path

from core.crypto_engine import encrypt_bytes
from models.vault_file import VaultFile
from application.integrity_service import IntegrityService


class TestIntegrityService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

        self.password = "StrongPassword123"
        self.original_content = b"This is a test document."

        self.encrypted_path = self.temp_path / "report.pdf.svault"

        encrypted_data = encrypt_bytes(
            self.original_content,
            self.password
        )

        self.encrypted_path.write_bytes(encrypted_data)

        self.vault_file = VaultFile(
            original_name="report.pdf",
            encrypted_path=str(self.encrypted_path),
            file_size=self.encrypted_path.stat().st_size,
            created_at="2026-12-01"
        )

        self.service = IntegrityService()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_valid_file(self):
        result = self.service.verify_file(
            self.vault_file,
            self.password
        )

        self.assertTrue(result)

    def test_wrong_password(self):
        result = self.service.verify_file(
            self.vault_file,
            "WrongPassword"
        )

        self.assertFalse(result)

    def test_tampered_file(self):
        encrypted_data = bytearray(
            self.encrypted_path.read_bytes()
        )

        encrypted_data[-1] ^= 1

        self.encrypted_path.write_bytes(encrypted_data)

        result = self.service.verify_file(
            self.vault_file,
            self.password
        )

        self.assertFalse(result)

    def test_empty_password(self):
        with self.assertRaises(ValueError):
            self.service.verify_file(
                self.vault_file,
                ""
            )

    def test_missing_file(self):
        missing_file = self.temp_path / "missing.svault"

        missing_vault_file = VaultFile(
            original_name="missing.pdf",
            encrypted_path=str(missing_file),
            file_size=0,
            created_at="2026-12-01"
        )

        with self.assertRaises(FileNotFoundError):
            self.service.verify_file(
                missing_vault_file,
                self.password
            )


if __name__ == "__main__":
    unittest.main()