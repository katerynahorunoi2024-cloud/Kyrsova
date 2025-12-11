from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QStackedWidget)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont
from api_client import ApiClient
from .style import COLORS, GLOBAL_STYLE, PRIMARY_BUTTON, SECONDARY_BUTTON, LARGE_INPUT


class LoginWindow(QWidget):
    login_success = pyqtSignal(int, str)

    def __init__(self, api_client: ApiClient):
        super().__init__()
        self.api_client = api_client
        self.current_mode = "login"
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Соціальна платформа - Автентифікація")
        self.setFixedSize(950, 700)
        self.setStyleSheet(GLOBAL_STYLE)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Ліва сторона - Брендинг
        left_widget = QWidget()
        left_widget.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {COLORS['primary']}, 
                    stop:0.5 {COLORS['accent_purple']},
                    stop:1 {COLORS['accent_pink']});
            }}
        """)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(50, 50, 50, 50)
        left_layout.setSpacing(20)
        left_layout.addStretch()
        
        logo_label = QLabel("✨")
        logo_font = QFont()
        logo_font.setPointSize(72)
        logo_label.setFont(logo_font)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet("background: transparent; color: white;")
        left_layout.addWidget(logo_label)
        
        brand = QLabel("SocialVibe")
        brand_font = QFont()
        brand_font.setPointSize(36)
        brand_font.setBold(True)
        brand.setFont(brand_font)
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand.setStyleSheet("background: transparent; color: white;")
        left_layout.addWidget(brand)
        
        tagline = QLabel("Зв'язуйтесь, Поділіться та Надихайте")
        tagline_font = QFont()
        tagline_font.setPointSize(14)
        tagline.setFont(tagline_font)
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setStyleSheet(f"background: transparent; color: rgba(255, 255, 255, 0.8);")
        left_layout.addWidget(tagline)
        
        features_text = QLabel("🚀 Швидко й Безпечно\n💬 Обмін повідомленнями в реальному часі\n🌍 Глобальна спільнота")
        features_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        features_font = QFont()
        features_text.setFont(features_font)
        features_text.setStyleSheet(f"background: transparent; color: rgba(255, 255, 255, 0.7); line-height: 1.8;")
        left_layout.addWidget(features_text)
        
        left_layout.addStretch()
        main_layout.addWidget(left_widget, 1)
        
        # Права сторона - Форми автентифікації
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(50, 50, 50, 50)
        right_layout.setSpacing(0)
        
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("border: none; background: transparent;")
        
        login_page = self.create_login_page()
        self.stacked_widget.addWidget(login_page)
        
        register_page = self.create_register_page()
        self.stacked_widget.addWidget(register_page)
        
        right_layout.addWidget(self.stacked_widget)
        main_layout.addWidget(right_widget, 1)
        
        self.setLayout(main_layout)
    
    def create_login_page(self):
        """Створює форму входу"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(20)
        layout.setContentsMargins(0, 40, 0, 40)
        
        title = QLabel("Ласкаво просимо назад")
        title_font = QFont()
        title_font.setPointSize(28)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")
        layout.addWidget(title)
        
        subtitle = QLabel("Увійдіть, щоб продовжити до свого облікового запису")
        subtitle.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent; font-size: 13px;")
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        username_label = QLabel("Ім'я користувача")
        username_label.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent; font-weight: 600;")
        layout.addWidget(username_label)
        
        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText("Введіть ваше ім'я користувача")
        self.login_username.setMinimumHeight(48)
        self.login_username.setStyleSheet(LARGE_INPUT)
        layout.addWidget(self.login_username)
        
        password_label = QLabel("Пароль")
        password_label.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent; font-weight: 600;")
        layout.addWidget(password_label)
        
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Введіть ваш пароль")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_password.setMinimumHeight(48)
        self.login_password.setStyleSheet(LARGE_INPUT)
        layout.addWidget(self.login_password)
        
        layout.addSpacing(10)
        
        login_btn = QPushButton("Увійти")
        login_btn.setStyleSheet(PRIMARY_BUTTON)
        login_btn.setFixedHeight(44)
        login_btn.clicked.connect(self.on_login_clicked)
        layout.addWidget(login_btn)
        
        toggle_layout = QHBoxLayout()
        toggle_layout.addStretch()
        
        toggle_text = QLabel("Немаєте облікового запису? ")
        toggle_text.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent;")
        toggle_layout.addWidget(toggle_text)
        
        toggle_btn = QPushButton("Зареєструватися")
        toggle_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS['primary']};
                border: none;
                padding: 0;
                font-weight: 600;
                text-decoration: underline;
            }}
            QPushButton:hover {{
                color: {COLORS['primary_light']};
            }}
        """)
        toggle_btn.clicked.connect(lambda: self.switch_mode("register"))
        toggle_layout.addWidget(toggle_btn)
        
        toggle_layout.addStretch()
        layout.addLayout(toggle_layout)
        
        layout.addStretch()
        
        return page
    
    def create_register_page(self):
        """Створює форму реєстрації"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        layout.setContentsMargins(0, 30, 0, 40)
        
        title = QLabel("Створити обліковий запис")
        title_font = QFont()
        title_font.setPointSize(28)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")
        layout.addWidget(title)
        
        subtitle = QLabel("Приєднайтесь до нашої спільноти та почніть ділитися")
        subtitle.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent; font-size: 13px;")
        layout.addWidget(subtitle)
        
        layout.addSpacing(15)
        
        username_label = QLabel("Ім'я користувача")
        username_label.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent; font-weight: 600;")
        layout.addWidget(username_label)
        
        self.register_username = QLineEdit()
        self.register_username.setPlaceholderText("Виберіть ім'я користувача")
        self.register_username.setMinimumHeight(48)
        self.register_username.setStyleSheet(LARGE_INPUT)
        layout.addWidget(self.register_username)
        
        password_label = QLabel("Пароль")
        password_label.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent; font-weight: 600;")
        layout.addWidget(password_label)
        
        self.register_password = QLineEdit()
        self.register_password.setPlaceholderText("Створіть надійний пароль")
        self.register_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.register_password.setMinimumHeight(48)
        self.register_password.setStyleSheet(LARGE_INPUT)
        layout.addWidget(self.register_password)
        
        confirm_label = QLabel("Підтвердіть пароль")
        confirm_label.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent; font-weight: 600;")
        layout.addWidget(confirm_label)
        
        self.register_confirm = QLineEdit()
        self.register_confirm.setPlaceholderText("Підтвердіть ваш пароль")
        self.register_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.register_confirm.setMinimumHeight(48)
        self.register_confirm.setStyleSheet(LARGE_INPUT)
        layout.addWidget(self.register_confirm)
        
        layout.addSpacing(5)
        
        register_btn = QPushButton("Створити обліковий запис")
        register_btn.setStyleSheet(PRIMARY_BUTTON)
        register_btn.setFixedHeight(44)
        register_btn.clicked.connect(self.on_register_clicked)
        layout.addWidget(register_btn)
        
        toggle_layout = QHBoxLayout()
        toggle_layout.addStretch()
        
        toggle_text = QLabel("Вже маєте обліковий запис? ")
        toggle_text.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent;")
        toggle_layout.addWidget(toggle_text)
        
        toggle_btn = QPushButton("Увійти")
        toggle_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS['primary']};
                border: none;
                padding: 0;
                font-weight: 600;
                text-decoration: underline;
            }}
            QPushButton:hover {{
                color: {COLORS['primary_light']};
            }}
        """)
        toggle_btn.clicked.connect(lambda: self.switch_mode("login"))
        toggle_layout.addWidget(toggle_btn)
        
        toggle_layout.addStretch()
        layout.addLayout(toggle_layout)
        
        layout.addStretch()
        
        return page
    
    def switch_mode(self, mode):
        """Переключає між режимами входу та реєстрації"""
        if mode == "login":
            self.stacked_widget.setCurrentIndex(0)
            self.current_mode = "login"
        else:
            self.stacked_widget.setCurrentIndex(1)
            self.current_mode = "register"
    
    def on_login_clicked(self):
        """Обробляє натиснення кнопки входу"""
        username = self.login_username.text().strip()
        password = self.login_password.text().strip()
        
        if not username:
            QMessageBox.warning(self, "Помилка валідації", "Будь ласка, введіть ваше ім'я користувача")
            return
        
        if not password:
            QMessageBox.warning(self, "Помилка валідації", "Будь ласка, введіть ваш пароль")
            return
        
        result = self.api_client.login(username, password)
        
        if result.get("status") == "success":
            user_id = result.get("user_id")
            self.login_success.emit(user_id, username)
            self.close()
        else:
            error_msg = result.get("message", "Помилка входу")
            QMessageBox.critical(self, "Помилка входу", error_msg)
    
    def on_register_clicked(self):
        """Обробляє натиснення кнопки реєстрації"""
        username = self.register_username.text().strip()
        password = self.register_password.text().strip()
        confirm = self.register_confirm.text().strip()
        
        if not username:
            QMessageBox.warning(self, "Помилка валідації", "Будь ласка, введіть ім'я користувача")
            return
        
        if len(username) < 3:
            QMessageBox.warning(self, "Помилка валідації", "Ім'я користувача повинно містити щонайменше 3 символи")
            return
        
        if not password:
            QMessageBox.warning(self, "Помилка валідації", "Будь ласка, введіть пароль")
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, "Помилка валідації", "Пароль повинен містити щонайменше 6 символів")
            return
        
        if password != confirm:
            QMessageBox.warning(self, "Помилка валідації", "Паролі не збігаються")
            return
        
        result = self.api_client.register(username, password)
        
        if result.get("status") == "success":
            QMessageBox.information(self, "Успіх", "Обліковий запис створений! Тепер, будь ласка, увійдіть.")
            self.switch_mode("login")
            self.login_username.setText(username)
            self.login_password.clear()
        else:
            error_msg = result.get("message", "Помилка реєстрації")
            QMessageBox.critical(self, "Помилка реєстрації", error_msg)
