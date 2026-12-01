from pathlib import Path

from core.crypto_engine import decrypt_bytes
from models.vault_file import VaultFile


class IntegrityService:

    def verify_file(
        self,
        vault_file: VaultFile,
        password: str
    ) -> bool:
        """Verify the integrity and authenticity of an encrypted file."""

        if not password:
            raise ValueError("Password cannot be empty.")

        encrypted_path = Path(vault_file.encrypted_path)

        if not encrypted_path.exists():
            raise FileNotFoundError(
                "The encrypted file does not exist."
            )

        if not encrypted_path.is_file():
            raise ValueError(
                "The selected path is not a file."
            )

        encrypted_data = encrypted_path.read_bytes()

        try:
            decrypt_bytes(encrypted_data, password)
            return True

        except ValueError:
            return False