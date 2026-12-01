from pathlib import Path

from application.file_service import encrypt_file
from application.vault_service import VaultService
from models.vault_file import VaultFile


class EncryptionService:

    def __init__(self, vault_service: VaultService):
        self.vault_service = vault_service

    def encrypt_file(
        self,
        input_path: str,
        password: str,
        output_path: str | None = None
    ) -> VaultFile:
        """Encrypt a file and automatically register it in the vault."""

        source = Path(input_path)

        encrypted_path = encrypt_file(
            input_path=input_path,
            password=password,
            output_path=output_path
        )

        try:
            vault_file = self.vault_service.register_file(
                encrypted_path=encrypted_path,
                original_name=source.name
            )

        except Exception:
            Path(encrypted_path).unlink(missing_ok=True)
            raise

        return vault_file