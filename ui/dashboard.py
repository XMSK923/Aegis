
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
)
from PySide6.QtCore import Qt


class Dashboard(QWidget):

    def __init__(
        self,
        vault_service,
        on_encrypt,
        on_decrypt,
        on_verify
    ):
        super().__init__()

        self.vault_service = vault_service
        self.on_encrypt = on_encrypt
        self.on_decrypt = on_decrypt
        self.on_verify = on_verify

        self._setup_ui()
        self.refresh_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(24)

        # Page heading
        heading = QLabel("Dashboard")
        heading.setObjectName("pageTitle")

        subtitle = QLabel(
            "Overview of your encrypted files and vault activity."
        )
        subtitle.setObjectName("pageSubtitle")

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        # Statistics
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)

        self.total_files_value = self._create_stat_card(
            stats_layout,
            "Total Files"
        )

        self.total_storage_value = self._create_stat_card(
            stats_layout,
            "Storage Used"
        )

        layout.addLayout(stats_layout)

        # Quick actions
        actions_title = QLabel("Quick Actions")
        actions_title.setObjectName("sectionTitle")

        layout.addWidget(actions_title)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)

        encrypt_button = QPushButton("Encrypt File")
        decrypt_button = QPushButton("Decrypt File")
        verify_button = QPushButton("Verify File")

        for button in (
            encrypt_button,
            decrypt_button,
            verify_button
        ):
            button.setMinimumHeight(45)
            button.setObjectName("actionButton")
            actions_layout.addWidget(button)

        encrypt_button.clicked.connect(
            lambda checked=False: self.on_encrypt()
        )

        decrypt_button.clicked.connect(
            lambda checked=False: self.on_decrypt()
        )

        verify_button.clicked.connect(
            lambda checked=False: self.on_verify()
        )

        layout.addLayout(actions_layout)

        # Recent files
        recent_title = QLabel("Recent Files")
        recent_title.setObjectName("sectionTitle")

        layout.addWidget(recent_title)

        self.files_table = QTableWidget()
        self.files_table.setColumnCount(4)
        self.files_table.setHorizontalHeaderLabels([
            "File Name",
            "Size",
            "Encryption",
            "Date Added"
        ])

        self.files_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.files_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.files_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.files_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.files_table.verticalHeader().setVisible(False)
        self.files_table.setAlternatingRowColors(True)

        layout.addWidget(self.files_table)

        history_actions = QHBoxLayout()
        history_actions.addStretch()

        remove_button = QPushButton("Remove from History")
        remove_button.setObjectName("secondaryButton")
        remove_button.clicked.connect(self._remove_from_history)

        history_actions.addWidget(remove_button)

        layout.addLayout(history_actions)

    def _create_stat_card(self, parent_layout, title):
        card = QFrame()
        card.setObjectName("statCard")
        card.setMinimumHeight(120)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 15, 20, 15)

        title_label = QLabel(title)
        title_label.setObjectName("statTitle")

        value_label = QLabel("0")
        value_label.setObjectName("statValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addStretch()

        parent_layout.addWidget(card)

        return value_label

    @staticmethod
    def _format_size(size):
        units = ["B", "KB", "MB", "GB", "TB"]

        size = float(size)

        for unit in units:
            if size < 1024 or unit == "TB":
                return f"{size:.2f} {unit}"

            size /= 1024

        return f"{size:.2f} TB"

    def refresh_data(self):
        files = self.vault_service.list_files()

        self.displayed_files = []

        # Update statistics
        total_files = len(files)

        total_size = sum(
            file.file_size for file in files
        )

        self.total_files_value.setText(str(total_files))

        self.total_storage_value.setText(
            self._format_size(total_size)
        )

        # Show the five most recently registered files
        recent_files = sorted(
            files,
            key=lambda file: file.created_at,
            reverse=True
        )[:5]

        self.displayed_files = recent_files

        self.files_table.setRowCount(len(recent_files))

        for row, file in enumerate(recent_files):
            values = [
                file.original_name,
                self._format_size(file.file_size),
                file.algorithm,
                file.created_at.replace("T", " ")[:19]
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | Qt.AlignmentFlag.AlignLeft
                )

                self.files_table.setItem(row, column, item)


    def _remove_from_history(self):
        row = self.files_table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self,
                "No File Selected",
                "Please select a file from the history first."
            )
            return

        file = self.displayed_files[row]

        dialog = QMessageBox(self)
        dialog.setWindowTitle("Remove from History")
        dialog.setText(
            f"Remove '{file.original_name}' from your vault history?\n\n"
            "The encrypted file itself will NOT be deleted."
        )

        dialog.setIcon(QMessageBox.Icon.Question)

        dialog.setStandardButtons(
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        dialog.setDefaultButton(QMessageBox.StandardButton.No)

        dialog.setStyleSheet("""
            QMessageBox {
                background-color: #F0F0F0;
            }

            QMessageBox QLabel {
                color: #000000;
                background-color: transparent;
                padding: 8px;
            }

            QMessageBox QPushButton {
                background-color: #E5E5E5;
                color: #000000;
                border: 1px solid #999999;
                border-radius: 4px;
                min-width: 65px;
                min-height: 26px;
                padding: 3px 8px;
            }
        """)

        if dialog.exec() != QMessageBox.StandardButton.Yes:
            return

        self.vault_service.remove_file(file.id)
        self.refresh_data()
