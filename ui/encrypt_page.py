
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

from application.encryption_service import EncryptionService


class EncryptPage(QWidget):

    def __init__(
        self,
        encryption_service: EncryptionService,
        on_success=None
    ):
        super().__init__()

        self.encryption_service = encryption_service
        self.on_success = on_success

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(35, 30, 35, 30)
        main_layout.setSpacing(20)

        # Heading
        title = QLabel("Encrypt File")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Protect your files with password-based encryption."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Main form container
        panel = QFrame()
        panel.setObjectName("formPanel")

        form_layout = QVBoxLayout(panel)
        form_layout.setContentsMargins(25, 25, 25, 25)
        form_layout.setSpacing(12)

        # Input file
        file_label = QLabel("File to encrypt")
        file_label.setObjectName("fieldLabel")

        file_layout = QHBoxLayout()

        self.input_path = QLineEdit()
        self.input_path.setPlaceholderText("Select a file...")
        self.input_path.setReadOnly(True)

        browse_button = QPushButton("Browse")
        browse_button.setObjectName("secondaryButton")
        browse_button.clicked.connect(self._browse_input_file)

        file_layout.addWidget(self.input_path, 1)
        file_layout.addWidget(browse_button)

        form_layout.addWidget(file_label)
        form_layout.addLayout(file_layout)

        # Output location
        output_label = QLabel("Output location (optional)")
        output_label.setObjectName("fieldLabel")

        output_layout = QHBoxLayout()

        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText(
            "Leave empty to use the default location"
        )
        self.output_path.setReadOnly(True)

        output_button = QPushButton("Browse")
        output_button.setObjectName("secondaryButton")
        output_button.clicked.connect(self._browse_output_file)

        output_layout.addWidget(self.output_path, 1)
        output_layout.addWidget(output_button)

        form_layout.addSpacing(24)
        form_layout.addWidget(output_label)
        form_layout.addLayout(output_layout)

        # Password
        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText(
            "Enter your encryption password"
        )
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        form_layout.addSpacing(24)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_input)

        # Confirm password
        confirm_label = QLabel("Confirm password")
        confirm_label.setObjectName("fieldLabel")

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText(
            "Re-enter your password"
        )
        self.confirm_password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        form_layout.addSpacing(24)
        form_layout.addWidget(confirm_label)
        form_layout.addWidget(self.confirm_password_input)

        # Show password
        self.show_password = QCheckBox("Show passwords")
        self.show_password.setObjectName("showPasswordCheck")
        self.show_password.setCursor(Qt.CursorShape.PointingHandCursor)

        self.show_password.toggled.connect(
            self._toggle_password_visibility
        )

        form_layout.addSpacing(18)
        form_layout.addWidget(self.show_password)

        main_layout.addWidget(panel)

        # Status message
        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        self.status_label.setObjectName("statusLabel")

        main_layout.addWidget(self.status_label)

        # Encrypt button
        self.encrypt_button = QPushButton("Encrypt File")
        self.encrypt_button.setObjectName("primaryButton")
        self.encrypt_button.setMinimumHeight(48)
        self.encrypt_button.clicked.connect(self._encrypt_file)

        main_layout.addWidget(self.encrypt_button)

        main_layout.addStretch()

    def _browse_input_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select File to Encrypt",
            "",
            "All Files (*)"
        )

        if file_path:
            self.input_path.setText(file_path)

            # Clear a previously selected output location
            self.output_path.clear()

    def _browse_output_file(self):
        input_path = self.input_path.text()

        if not input_path:
            QMessageBox.warning(
                self,
                "No Input File",
                "Please select a file first."
            )
            return

        suggested_path = input_path + ".svault"

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Choose Encrypted File Location",
            suggested_path,
            "Aegis Encrypted Files (*.svault);;All Files (*)"
        )

        if file_path:
            self.output_path.setText(file_path)

    def _toggle_password_visibility(self, visible):
        mode = (
            QLineEdit.EchoMode.Normal
            if visible
            else QLineEdit.EchoMode.Password
        )

        self.password_input.setEchoMode(mode)
        self.confirm_password_input.setEchoMode(mode)

    def _encrypt_file(self):
        input_path = self.input_path.text().strip()
        output_path = self.output_path.text().strip()

        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()

        # Validate input
        if not input_path:
            self._show_error("Please select a file to encrypt.")
            return

        if not password:
            self._show_error("Please enter a password.")
            return

        if password != confirm_password:
            self._show_error("The passwords do not match.")
            return

        self.encrypt_button.setEnabled(False)
        self.encrypt_button.setText("Encrypting...")
        
        try:
            vault_file = self.encryption_service.encrypt_file(
                input_path=input_path,
                password=password,
                output_path=output_path or None
            )

            QMessageBox.information(
                self,
                "Encryption Successful",
                f"Your file was encrypted successfully.\n\n"
                f"Saved to:\n{vault_file.encrypted_path}"
            )

            self.status_label.setText(
                "File encrypted and registered in your vault."
            )
            self.status_label.setProperty("status", "success")
            self.status_label.style().unpolish(self.status_label)
            self.status_label.style().polish(self.status_label)

            # Clear password fields
            self.password_input.clear()
            self.confirm_password_input.clear()

            # Refresh dashboard data
            if self.on_success:
                self.on_success()

        except Exception as error:
            self._show_error(str(error))

        finally:
            self.encrypt_button.setEnabled(True)
            self.encrypt_button.setText("Encrypt File")

    def _show_error(self, message):
        self.status_label.setText(message)
        self.status_label.setProperty("status", "error")
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)

        QMessageBox.warning(
            self,
            "Encryption Failed",
            message
        )
