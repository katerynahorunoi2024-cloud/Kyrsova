from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTextEdit, QPushButton, QFileDialog, QMessageBox)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont, QPixmap
from api_client import ApiClient
from .style import COLORS, GLOBAL_STYLE, PRIMARY_BUTTON, SECONDARY_BUTTON


class CreatePostWindow(QWidget):
    post_created = pyqtSignal()

    def __init__(self, api_client: ApiClient, user_id: int):
        super().__init__()
        self.api_client = api_client
        self.user_id = user_id
        self.selected_image_path = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Створити новий пост")
        self.setFixedSize(700, 600)
        self.setStyleSheet(GLOBAL_STYLE)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        header_layout = QHBoxLayout()
        title = QLabel("📝 Створити новий пост")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(36, 36)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['card_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                font-weight: bold;
                font-size: 18px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['card_hover']};
                color: {COLORS['accent_pink']};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        layout.addLayout(header_layout)

        content_label = QLabel("Що у вас нового?")
        content_label.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent; font-weight: 600;")
        layout.addWidget(content_label)

        self.content_text = QTextEdit()
        self.content_text.setPlaceholderText("Поділіться своїми думками, ідеями чи моментами...")
        self.content_text.setStyleSheet(f"""
            QTextEdit {{
                background-color: {COLORS['input_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
                padding: 16px;
                font-size: 14px;
                selection-background-color: {COLORS['primary']};
            }}
            QTextEdit:focus {{
                border: 2px solid {COLORS['primary']};
                background-color: rgba(99, 102, 241, 0.05);
            }}
        """)
        self.content_text.setMinimumHeight(200)
        layout.addWidget(self.content_text)

        self.image_preview = QLabel()
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setText("Зображення не вибрано")
        self.image_preview.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['text_muted']};
                background-color: {COLORS['input_bg']};
                border: 2px dashed {COLORS['border']};
                border-radius: 10px;
                padding: 16px;
            }}
        """)
        self.image_preview.setMinimumHeight(150)
        self.image_preview.setMaximumHeight(250)
        layout.addWidget(self.image_preview)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(12)

        select_image_btn = QPushButton("🖼️ Додати зображення")
        select_image_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['card_bg']};
                color: {COLORS['primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {COLORS['card_hover']};
                border-color: {COLORS['primary']};
            }}
        """)
        select_image_btn.clicked.connect(self.select_image)
        buttons_layout.addWidget(select_image_btn)

        buttons_layout.addStretch()

        cancel_btn = QPushButton("Скасувати")
        cancel_btn.setStyleSheet(SECONDARY_BUTTON)
        cancel_btn.setFixedWidth(120)
        cancel_btn.clicked.connect(self.close)
        buttons_layout.addWidget(cancel_btn)

        publish_btn = QPushButton("✨ Опублікувати")
        publish_btn.setStyleSheet(PRIMARY_BUTTON)
        publish_btn.setFixedWidth(140)
        publish_btn.clicked.connect(self.publish_post)
        buttons_layout.addWidget(publish_btn)

        layout.addLayout(buttons_layout)
        self.setLayout(layout)

    def select_image(self):
        """Вибір файлу зображення"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Вибрати зображення",
            "",
            "Image Files (*.png *.jpg *.jpeg *.gif *.bmp)"
        )

        if file_path:
            self.selected_image_path = file_path
            pixmap = QPixmap(file_path)
            scaled_pixmap = pixmap.scaledToWidth(300, Qt.TransformationMode.SmoothTransformation)
            self.image_preview.clear()
            self.image_preview.setPixmap(scaled_pixmap)
            self.image_preview.setStyleSheet(f"""
                QLabel {{
                    background-color: {COLORS['input_bg']};
                    border: 2px solid {COLORS['primary']};
                    border-radius: 10px;
                    padding: 8px;
                }}
            """)

    def publish_post(self):
        """Опубліковує пост"""
        content = self.content_text.toPlainText().strip()

        if not content:
            QMessageBox.warning(self, "Помилка валідації", "Будь ласка, введіть якийсь вміст для вашого поста")
            return

        sender = self.sender()
        if sender:
            sender.setEnabled(False)
            sender.setText("Публікування...")

        try:
            result = self.api_client.create_post(
                self.user_id,
                content,
                self.selected_image_path
            )

            if result.get("status") == "success":
                QMessageBox.information(self, "Успіх", "Пост успішно опублікований!")
                self.post_created.emit()
                self.close()
            else:
                error_msg = result.get("message", "Не вдалося створити пост")
                QMessageBox.critical(self, "Помилка", error_msg)
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Сталася помилка: {str(e)}")
        finally:
            if sender:
                sender.setEnabled(True)
                sender.setText("✨ Опублікувати")
