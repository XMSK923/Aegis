
from pathlib import Path
from datetime import datetime, timezone

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QMessageBox,
    QCheckBox,
    QFrame,
)

from application.decryption_service import DecryptionService
from models.vault_file import VaultFile


class DecryptPage(QWidget):

    def __init__(
        self,
        decryption_service: DecryptionService,
        vault_service=None,
        on_success=None
    ):
        super().__init__()

        self.decryption_service = decryption_service
        self.vault_service = vault_service
        self.on_success = on_success

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(36, 28, 36, 28)
        main_layout.setSpacing(20)

        # Page heading
        title = QLabel("Decrypt File")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Restore an encrypted file using its password."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Form panel
        form_panel = QFrame()
        form_panel.setObjectName("formPanel")

        form_layout = QVBoxLayout(form_panel)
        form_layout.setContentsMargins(24, 24, 24, 24)
        form_layout.setSpacing(12)

        # Encrypted file
        file_label = QLabel("Encrypted File")
        file_label.setObjectName("fieldLabel")

        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("Select a .svault file")
        self.file_input.setReadOnly(True)

        browse_file_button = QPushButton("Browse")
        browse_file_button.setObjectName("secondaryButton")
        browse_file_button.clicked.connect(self._browse_file)

        file_layout = QHBoxLayout()
        file_layout.addWidget(self.file_input)
        file_layout.addWidget(browse_file_button)

        form_layout.addWidget(file_label)
        form_layout.addSpacing(5)
        form_layout.addLayout(file_layout)

        # Password
        form_layout.addSpacing(12)

        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter the file password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        form_layout.addWidget(password_label)
        form_layout.addSpacing(5)
        form_layout.addWidget(self.password_input)

        # Output location
        form_layout.addSpacing(12)

        output_label = QLabel("Output Location (Optional)")
        output_label.setObjectName("fieldLabel")

        self.output_input = QLineEdit()
        self.output_input.setPlaceholderText(
            "Default location will be used if left empty"
        )
        self.output_input.setReadOnly(True)

        browse_output_button = QPushButton("Browse")
        browse_output_button.setObjectName("secondaryButton")
        browse_output_button.clicked.connect(self._browse_output)

        output_layout = QHBoxLayout()
        output_layout.addWidget(self.output_input)
        output_layout.addWidget(browse_output_button)

        form_layout.addWidget(output_label)
        form_layout.addSpacing(5)
        form_layout.addLayout(output_layout)

        # Show password
        form_layout.addSpacing(18)

        self.show_password_checkbox = QCheckBox("Show password")
        self.show_password_checkbox.setObjectName("showPasswordCheck")
        self.show_password_checkbox.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.show_password_checkbox.toggled.connect(
            self._toggle_password_visibility
        )

        form_layout.addWidget(self.show_password_checkbox)

        main_layout.addWidget(form_panel)

        # Status
        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        main_layout.addWidget(self.status_label)

        # Decrypt button
        self.decrypt_button = QPushButton("Decrypt File")
        self.decrypt_button.setObjectName("primaryButton")
        self.decrypt_button.clicked.connect(self._decrypt_file)

        main_layout.addWidget(self.decrypt_button)
        main_layout.addStretch()

    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Encrypted File",
            "",
            "Aegis Encrypted Files (*.svault);;All Files (*)"
        )

        if file_path:
            self.file_input.setText(file_path)
            self.status_label.clear()

    def _browse_output(self):
        encrypted_path = self.file_input.text()

        if encrypted_path:
            original_name = Path(encrypted_path).name
            if original_name.endswith(".svault"):
                original_name = original_name[:-7]
            else:
                original_name += ".decrypted"
        else:
            original_name = "decrypted_file"

        output_path, _ = QFileDialog.getSaveFileName(
            self,
            "Choose Decrypted File Location",
            original_name,
            "All Files (*)"
        )

        if output_path:
            self.output_input.setText(output_path)

    def _toggle_password_visibility(self, checked):
        if checked:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

    def _decrypt_file(self):
        encrypted_path = self.file_input.text().strip()
        password = self.password_input.text()
        output_path = self.output_input.text().strip() or None

        if not encrypted_path:
            QMessageBox.warning(
                self,
                "Missing File",
                "Please select an encrypted file."
            )
            return

        if not password:
            QMessageBox.warning(
                self,
                "Missing Password",
                "Please enter the file password."
            )
            return

        try:
            path = Path(encrypted_path)

            if not path.is_file():
                raise FileNotFoundError("The selected file does not exist.")

            file_info = path.stat()

            vault_file = VaultFile(
                original_name=path.name.removesuffix(".svault"),
                encrypted_path=str(path.resolve()),
                file_size=file_info.st_size,
                created_at=datetime.now(timezone.utc).isoformat()
            )

            self.decrypt_button.setEnabled(False)
            self.status_label.setText("Decrypting file...")

            recovered_path = self.decryption_service.decrypt_file(
                vault_file=vault_file,
                password=password,
                output_path=output_path
            )

            self.status_label.setText("File decrypted successfully.")

            QMessageBox.information(
                self,
                "Decryption Successful",
                f"Your file has been decrypted successfully.\n\n"
                f"Saved to:\n{recovered_path}"
            )

            self.password_input.clear()

            if self.on_success:
                self.on_success()

        except Exception as error:
            self.status_label.setText("Decryption failed.")

            QMessageBox.critical(
                self,
                "Decryption Failed",
                str(error)
            )

        finally:
            self.decrypt_button.setEnabled(True)
