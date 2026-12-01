from application.file_service import decrypt_file
from models.vault_file import VaultFile


class DecryptionService:

    def decrypt_file(
        self,
        vault_file: VaultFile,
        password: str,
        output_path: str | None = None
    ) -> str:
        """Decrypt a vault file and return the recovered file path."""

        return decrypt_file(
            input_path=vault_file.encrypted_path,
            password=password,
            output_path=output_path
        )