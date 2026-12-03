
from pathlib import Path
from datetime import datetime, timezone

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
from PySide6.QtCore import Qt

from application.integrity_service import IntegrityService
from models.vault_file import VaultFile


class VerifyPage(QWidget):

    def __init__(self, integrity_service: IntegrityService):
        super().__init__()
        self.integrity_service = integrity_service
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(36, 28, 36, 28)
        main_layout.setSpacing(20)

        title = QLabel("Verify File")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Check whether an encrypted file is authentic and intact."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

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
        self.password_input.setPlaceholderText(
            "Enter the file password"
        )
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        form_layout.addWidget(password_label)
        form_layout.addSpacing(5)
        form_layout.addWidget(self.password_input)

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

        # Verify button
        self.verify_button = QPushButton("Verify File")
        self.verify_button.setObjectName("primaryButton")
        self.verify_button.clicked.connect(self._verify_file)

        main_layout.addWidget(self.verify_button)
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

    def _toggle_password_visibility(self, checked):
        if checked:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Normal
            )
        else:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Password
            )

    def _verify_file(self):
        encrypted_path = self.file_input.text().strip()
        password = self.password_input.text()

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
                raise FileNotFoundError(
                    "The selected file does not exist."
                )

            file_info = path.stat()

            vault_file = VaultFile(
                original_name=path.name.removesuffix(".svault"),
                encrypted_path=str(path.resolve()),
                file_size=file_info.st_size,
                created_at=datetime.now(timezone.utc).isoformat()
            )

            self.verify_button.setEnabled(False)
            self.status_label.setText("Verifying file...")

            is_valid = self.integrity_service.verify_file(
                vault_file=vault_file,
                password=password
            )

            if is_valid:
                self.status_label.setText(
                    "Verification successful. File is authentic and intact."
                )

                QMessageBox.information(
                    self,
                    "Verification Successful",
                    "The encrypted file passed integrity verification."
                )
            else:
                self.status_label.setText(
                    "Verification failed. File could not be authenticated."
                )

                QMessageBox.warning(
                    self,
                    "Verification Failed",
                    "The file could not be authenticated. "
                    "The password may be incorrect, or the file "
                    "may have been modified or corrupted."
                )

            self.password_input.clear()

        except Exception as error:
            self.status_label.setText("Verification failed.")

            QMessageBox.critical(
                self,
                "Verification Error",
                str(error)
            )

        finally:
            self.verify_button.setEnabled(True)
