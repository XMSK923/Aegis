import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from storage.database import Database
from storage.vault_repository import VaultRepository
from application.vault_service import VaultService
from application.encryption_service import EncryptionService


class TestEncryptionService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

        database = Database(self.temp_path / "test.db")
        database.initialize()

        repository = VaultRepository(database)
        vault_service = VaultService(repository)

        self.vault_service = vault_service
        self.service = EncryptionService(vault_service)

        self.original_file = self.temp_path / "report.pdf"
        self.original_content = b"This is a test document."

        self.original_file.write_bytes(self.original_content)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_encrypt_file_registers_it_in_vault(self):
        vault_file = self.service.encrypt_file(
            str(self.original_file),
            "StrongPassword123"
        )

        encrypted_path = Path(vault_file.encrypted_path)

        self.assertTrue(encrypted_path.exists())
        self.assertEqual(vault_file.original_name, "report.pdf")
        self.assertIsNotNone(vault_file.id)

        registered_files = self.vault_service.list_files()

        self.assertEqual(len(registered_files), 1)

    def test_original_file_is_preserved(self):
        self.service.encrypt_file(
            str(self.original_file),
            "StrongPassword123"
        )

        self.assertTrue(self.original_file.exists())
        self.assertEqual(
            self.original_file.read_bytes(),
            self.original_content
        )

    def test_empty_password_does_not_register_file(self):
        with self.assertRaises(ValueError):
            self.service.encrypt_file(
                str(self.original_file),
                ""
            )

        self.assertEqual(self.vault_service.list_files(), [])

        encrypted_file = self.temp_path / "report.pdf.svault"
        self.assertFalse(encrypted_file.exists())

    def test_registration_failure_removes_encrypted_output(self):
        with patch.object(
            self.vault_service,
            "register_file",
            side_effect=RuntimeError("Database error")
        ):
            with self.assertRaises(RuntimeError):
                self.service.encrypt_file(
                    str(self.original_file),
                    "StrongPassword123"
                )

        encrypted_file = self.temp_path / "report.pdf.svault"

        self.assertFalse(encrypted_file.exists())


if __name__ == "__main__":
    unittest.main()