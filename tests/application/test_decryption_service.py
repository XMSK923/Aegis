import tempfile
import unittest

from pathlib import Path

from application.file_service import encrypt_file
from application.decryption_service import DecryptionService
from models.vault_file import VaultFile


class TestDecryptionService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

        self.original_file = self.temp_path / "report.pdf"
        self.original_content = b"This is a test document."

        self.original_file.write_bytes(self.original_content)

        self.password = "StrongPassword123"

        encrypted_path = encrypt_file(
            str(self.original_file),
            self.password
        )

        self.vault_file = VaultFile(
            original_name="report.pdf",
            encrypted_path=encrypted_path,
            file_size=Path(encrypted_path).stat().st_size,
            created_at="2026-12-01"
        )
        self.original_file.unlink()

        self.service = DecryptionService()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_decrypt_file(self):
        output_path = self.service.decrypt_file(
            self.vault_file,
            self.password
        )

        output_file = Path(output_path)

        self.assertTrue(output_file.exists())
        self.assertEqual(
            output_file.read_bytes(),
            self.original_content
        )

    def test_encrypted_file_is_preserved(self):
        encrypted_path = Path(self.vault_file.encrypted_path)

        self.service.decrypt_file(
            self.vault_file,
            self.password
        )

        self.assertTrue(encrypted_path.exists())

    def test_wrong_password_creates_no_output(self):
        with self.assertRaises(ValueError):
            self.service.decrypt_file(
                self.vault_file,
                "WrongPassword"
            )

        expected_output = self.temp_path / "report.pdf"

        self.assertFalse(expected_output.exists())

    def test_custom_output_path(self):
        custom_output = self.temp_path / "recovered_report.pdf"

        result = self.service.decrypt_file(
            self.vault_file,
            self.password,
            str(custom_output)
        )

        self.assertEqual(result, str(custom_output))
        self.assertTrue(custom_output.exists())
        self.assertEqual(
            custom_output.read_bytes(),
            self.original_content
        )


if __name__ == "__main__":
    unittest.main()