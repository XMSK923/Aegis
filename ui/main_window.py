
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QStackedWidget,
)

from PySide6.QtCore import Qt

from ui.dashboard import Dashboard
from ui.encrypt_page import EncryptPage
from application.encryption_service import EncryptionService
from ui.decrypt_page import DecryptPage
from application.decryption_service import DecryptionService
from application.integrity_service import IntegrityService
from ui.verify_page import VerifyPage

from storage.database import Database
from storage.vault_repository import VaultRepository
from application.vault_service import VaultService


class MainWindow(QMainWindow):

    
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Aegis - Secure File Vault")
        self.setMinimumSize(1000, 650)

        # Initialize database and backend services
        self.database = Database()
        self.database.initialize()

        self.repository = VaultRepository(self.database)
        self.vault_service = VaultService(self.repository)

        # Initialize encryption service
        self.encryption_service = EncryptionService(self.vault_service)
        self.decryption_service = DecryptionService()
        self.integrity_service = IntegrityService()

        self._setup_ui()
        self._apply_styles()


    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 20)
        sidebar_layout.setSpacing(12)

        # Application title
        title = QLabel("AEGIS")
        title.setObjectName("appTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        sidebar_layout.addWidget(title)

        subtitle = QLabel("SECURE FILE VAULT")
        subtitle.setObjectName("appSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(25)

        # Page container
        self.pages = QStackedWidget()

        # Create dashboard
        self.dashboard = Dashboard(
            vault_service=self.vault_service,
            on_encrypt=self.show_encrypt_page,
            on_decrypt=self.show_decrypt_page,
            on_verify=self.show_verify_page
        )

        self.pages.addWidget(self.dashboard)


        self.encrypt_page = EncryptPage(
            encryption_service=self.encryption_service,
            on_success=self.dashboard.refresh_data
        )

        self.pages.addWidget(self.encrypt_page)

        # Decrypt page
        self.decrypt_page = DecryptPage(
            decryption_service=self.decryption_service,
            vault_service=self.vault_service,
            on_success=self.dashboard.refresh_data
        )

        self.pages.addWidget(self.decrypt_page)

        self.verify_page = VerifyPage(
            integrity_service=self.integrity_service
        )

        self.pages.addWidget(self.verify_page)
        # Navigation buttons
        navigation = [
            ("Dashboard", 0),
            ("Encrypt File", 1),
            ("Decrypt File", 2),
            ("Verify File", 3),
        ]

        self.navigation_buttons = []

        for name, index in navigation:
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setMinimumHeight(44)
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, i=index: self.navigate(i)
            )

            sidebar_layout.addWidget(button)
            self.navigation_buttons.append(button)

        sidebar_layout.addStretch()

        # Add widgets to main layout
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, 1)

        self.navigate(0)

    def navigate(self, index):
        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.navigation_buttons):
            button.setChecked(i == index)

        if index == 0:
            self.dashboard.refresh_data()

    def show_encrypt_page(self):
        self.navigate(1)

    def show_decrypt_page(self):
        self.navigate(2)

    def show_verify_page(self):
        self.navigate(3)

    def _create_placeholder(self, page_name):
        page = QWidget()

        layout = QVBoxLayout(page)

        label = QLabel(f"{page_name} Page")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setObjectName("placeholderTitle")

        layout.addWidget(label)

        return page

    def _apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #101722;
            }

            QWidget {
                font-family: "Segoe UI";
                font-size: 14px;
                color: #F0F4FA;
            }

            QWidget#sidebar {
                background-color: #141E2C;
                border-right: 1px solid #2B394C;
            }

            QLabel#appTitle {
                font-size: 27px;
                font-weight: bold;
                color: #69A9FF;
            }

            QLabel#appSubtitle {
                font-size: 10px;
                letter-spacing: 2px;
                color: #91A2B8;
            }

            QLabel#pageTitle {
                font-size: 27px;
                font-weight: bold;
                color: #F0F4FA;
            }

            QLabel#pageSubtitle {
                color: #A6B3C5;
                font-size: 13px;
            }

            QLabel#sectionTitle {
                font-size: 18px;
                font-weight: bold;
                color: #F0F4FA;
                padding-top: 5px;
            }

            QLabel#statTitle {
                color: #A6B3C5;
                font-size: 13px;
            }

            QLabel#statValue {
                color: #69A9FF;
                font-size: 27px;
                font-weight: bold;
            }

            QFrame#statCard {
                background-color: #1B2737;
                border: 1px solid #2B394C;
                border-radius: 10px;
            }

            QPushButton#navButton {
                background-color: transparent;
                color: #A6B3C5;
                border: none;
                border-radius: 7px;
                padding: 12px;
                text-align: left;
            }

            QPushButton#navButton:hover {
                background-color: #24364D;
                color: #F0F4FA;
            }

            QPushButton#navButton:checked {
                background-color: #24364D;
                color: #69A9FF;
                font-weight: bold;
                border-left: 3px solid #69A9FF;
            }

            QPushButton#actionButton {
                background-color: #24364D;
                color: #69A9FF;
                border: 1px solid #344C6A;
                border-radius: 7px;
                padding: 8px 12px;
                min-height: 32px;
                font-weight: bold;
            }

            QPushButton#actionButton:hover {
                background-color: #304967;
            }

            QTableWidget {
                background-color: #1B2737;
                alternate-background-color: #202E40;
                color: #F0F4FA;
                border: 1px solid #2B394C;
                border-radius: 8px;
                gridline-color: #2B394C;
                selection-background-color: #304967;
                selection-color: #FFFFFF;
            }

            QHeaderView::section {
                background-color: #24364D;
                color: #A6B3C5;
                border: none;
                padding: 10px;
                font-weight: bold;
            }

            QTableWidget::item {
                padding: 8px;
            }

            QLabel#placeholderTitle {
                font-size: 26px;
                font-weight: bold;
                color: #91A2B8;
            }

            QScrollBar:vertical {
                background-color: #141E2C;
                width: 10px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background-color: #344C6A;
                border-radius: 4px;
                min-height: 25px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }

            QFrame#formPanel {
                background-color: #1B2737;
                border: 1px solid #2B394C;
                border-radius: 10px;
            }

            QLabel#fieldLabel {
                color: #A6B3C5;
                font-weight: bold;
            }

            QLineEdit {
                background-color: #141E2C;
                color: #F0F4FA;
                border: 1px solid #344C6A;
                border-radius: 7px;
                padding: 7px 11px;
                min-height: 28px;
                selection-background-color: #304967;
            }

            QLineEdit:focus {
                border: 1px solid #69A9FF;
            }

            QCheckBox {
                color: #A6B3C5;
                spacing: 10px;
                font-size: 13px;
                padding: 4px 2px;
            }

            QCheckBox#showPasswordCheck:hover {
                color: #F0F4FA;
            }

            QCheckBox::indicator {
                width: 17px;
                height: 17px;
                border-radius: 5px;
                border: 1px solid #49617E;
                background-color: #141E2C;
            }

            QCheckBox::indicator:hover {
                border: 1px solid #69A9FF;
                background-color: #1B2A3D;
            }

            QCheckBox::indicator:checked {
                background-color: #397FCB;
                border: 1px solid #69A9FF;
            }

            QPushButton#primaryButton {
                background-color: #397FCB;
                color: #FFFFFF;
                border: none;
                border-radius: 7px;
                font-weight: bold;
                padding: 12px;
            }

            QPushButton#primaryButton:hover {
                background-color: #4D91DC;
            }

            QPushButton#primaryButton:disabled {
                background-color: #344C6A;
                color: #91A2B8;
            }

            QPushButton#secondaryButton {
                background-color: #24364D;
                color: #F0F4FA;
                border: 1px solid #344C6A;
                border-radius: 7px;
                padding: 8px 16px;
                min-height: 28px;
            }

            QPushButton#secondaryButton:hover {
                background-color: #304967;
            }

            QLabel#statusLabel[status="success"] {
                color: #55C99A;
            }

            QLabel#statusLabel[status="error"] {
                color: #F08080;
            }


            QMessageBox {
                background-color: #F0F0F0;
                color: #000000;
            }

            QMessageBox QLabel {
                color: #000000;
                background-color: transparent;
                font-size: 14px;
                padding: 10px;
            }

            QMessageBox QPushButton {
                background-color: #E5E5E5;
                color: #000000;
                border: 1px solid #999999;
                border-radius: 4px;
                min-width: 60px;
                min-height: 24px;
                padding: 5px 12px;
                font_size: 12px;
            }

            QMessageBox QPushButton:hover {
                background-color: #D5D5D5;
            }


        """)
