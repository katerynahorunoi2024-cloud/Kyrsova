from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QScrollArea, QLineEdit, 
                             QMessageBox, QFrame, QListWidget, QListWidgetItem, QTextEdit)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from api_client import ApiClient
from .style import COLORS, GLOBAL_STYLE


class MessagingWindow(QMainWindow):
    """Вікно для переписки між користувачами"""
    
    def __init__(self, api_client: ApiClient, user_id: int, username: str):
        super().__init__()
        self.api_client = api_client
        self.user_id = user_id
        self.username = username
        self.current_chat_user_id = None
        self.current_chat_username = None
        
        self.setWindowTitle("💬 Повідомлення")
        self.setGeometry(150, 150, 900, 600)
        self.setStyleSheet(GLOBAL_STYLE)
        
        self.init_ui()
        self.load_users()
        
        # Автоматичне оновлення повідомлень кожні 2 секунди
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_messages)
        self.refresh_timer.start(2000)
    
    def init_ui(self):
        """Ініціалізує інтерфейс"""
        main_widget = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Ліва панель - список користувачів
        left_panel = self.create_users_panel()
        main_layout.addWidget(left_panel, 0)
        
        # Права панель - чат
        right_panel = self.create_chat_panel()
        main_layout.addWidget(right_panel, 1)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)
    
    def create_users_panel(self):
        """Створює панель зі списком користувачів"""
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border-right: 1px solid {COLORS['border']};
            }}
        """)
        panel.setFixedWidth(250)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Заголовок
        title = QLabel("👥 Користувачі")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {COLORS['text_primary']};")
        layout.addWidget(title)
        
        # Список користувачів
        scroll = QScrollArea()
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
        """)
        scroll.setWidgetResizable(True)
        
        self.users_list = QListWidget()
        self.users_list.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
            }}
            QListWidget::item {{
                padding: 8px;
                border-radius: 6px;
            }}
            QListWidget::item:selected {{
                background-color: {COLORS['primary']};
                color: white;
            }}
            QListWidget::item:hover {{
                background-color: {COLORS['card_hover']};
            }}
        """)
        self.users_list.itemClicked.connect(self.on_user_selected)
        
        scroll.setWidget(self.users_list)
        layout.addWidget(scroll, 1)
        
        panel.setLayout(layout)
        return panel
    
    def create_chat_panel(self):
        """Створює панель чату"""
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['dark_bg']};
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)
        
        # Заголовок чату
        self.chat_header = QLabel("Виберіть користувача для початку переписки")
        chat_header_font = QFont()
        chat_header_font.setBold(True)
        chat_header_font.setPointSize(12)
        self.chat_header.setFont(chat_header_font)
        self.chat_header.setStyleSheet(f"color: {COLORS['text_primary']};")
        layout.addWidget(self.chat_header)
        
        # Розділювач
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet(f"background-color: {COLORS['border']}; max-height: 1px;")
        layout.addWidget(separator)
        
        # Область повідомлень
        scroll = QScrollArea()
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
        """)
        scroll.setWidgetResizable(True)
        
        self.messages_container = QWidget()
        self.messages_layout = QVBoxLayout()
        self.messages_layout.setSpacing(8)
        self.messages_layout.addStretch()
        
        self.messages_container.setLayout(self.messages_layout)
        scroll.setWidget(self.messages_container)
        layout.addWidget(scroll, 1)
        
        # Форма для надсилання повідомлення
        input_layout = QHBoxLayout()
        input_layout.setSpacing(8)
        
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Напишіть повідомлення...")
        self.message_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['card_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 1px solid {COLORS['primary']};
            }}
        """)
        self.message_input.returnPressed.connect(self.send_message)
        self.message_input.setEnabled(False)
        input_layout.addWidget(self.message_input)
        
        send_btn = QPushButton("📤 Відправити")
        send_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['primary']};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: #2563eb;
            }}
            QPushButton:pressed {{
                background-color: #1d4ed8;
            }}
        """)
        send_btn.clicked.connect(self.send_message)
        send_btn.setEnabled(False)
        self.send_button = send_btn
        input_layout.addWidget(send_btn)
        
        layout.addLayout(input_layout)
        
        panel.setLayout(layout)
        return panel
    
    def load_users(self):
        """Завантажує список користувачів"""
        try:
            users = self.api_client.get_users()
            self.users_list.clear()
            
            for user in users:
                if user.get('id') != self.user_id:  # Не показуємо самого себе
                    username = user.get('username', f"User {user.get('id')}")
                    item = QListWidgetItem(f"👤 {username}")
                    item.setData(Qt.ItemDataRole.UserRole, user.get('id'))
                    self.users_list.addItem(item)
        except Exception as e:
            print(f"Помилка при завантаженні користувачів: {e}")
    
    def on_user_selected(self, item):
        """Обробляє вибір користувача"""
        try:
            self.current_chat_user_id = item.data(Qt.ItemDataRole.UserRole)
            self.current_chat_username = item.text().replace("👤 ", "")
            
            self.chat_header.setText(f"💬 Чат з {self.current_chat_username}")
            self.message_input.setEnabled(True)
            self.send_button.setEnabled(True)
            
            self.load_messages()
        except Exception as e:
            print(f"Помилка при виборі користувача: {e}")
    
    def load_messages(self):
        """Завантажує повідомлення з поточним користувачем"""
        try:
            if not self.current_chat_user_id:
                return
            
            messages = self.api_client.get_messages(self.user_id, self.current_chat_user_id)
            
            # Очищення існуючих повідомлень
            while self.messages_layout.count() > 1:
                item = self.messages_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            if not messages:
                no_messages = QLabel("Немає повідомлень. Будьте першим, хто напише!")
                no_messages.setAlignment(Qt.AlignmentFlag.AlignCenter)
                no_messages.setStyleSheet(f"color: {COLORS['text_muted']}; padding: 20px;")
                self.messages_layout.insertWidget(0, no_messages)
            else:
                for message in messages:
                    if isinstance(message, dict) and 'message_text' in message:
                        message_widget = self.create_message_widget(message)
                        self.messages_layout.insertWidget(
                            self.messages_layout.count() - 1, 
                            message_widget
                        )
        except Exception as e:
            print(f"Помилка при завантаженні повідомлень: {e}")
    
    def create_message_widget(self, message):
        """Створює widget для одного повідомлення"""
        container = QFrame()
        is_own_message = message.get('sender_id') == self.user_id
        
        if is_own_message:
            container.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['primary']};
                    border-radius: 12px;
                    padding: 10px;
                    margin: 0px 40px 0px 0px;
                }}
            """)
        else:
            container.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['card_bg']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 12px;
                    padding: 10px;
                    margin: 0px 0px 0px 40px;
                }}
            """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)
        
        # Текст повідомлення
        text_label = QLabel(message.get('message_text', ''))
        text_label.setWordWrap(True)
        text_color = "white" if is_own_message else COLORS['text_primary']
        text_label.setStyleSheet(f"color: {text_color}; background: transparent;")
        layout.addWidget(text_label)
        
        # Час повідомлення
        time_label = QLabel(message.get('created_at', '')[:16])
        time_color = "rgba(255, 255, 255, 0.7)" if is_own_message else COLORS['text_muted']
        time_label.setStyleSheet(f"color: {time_color}; background: transparent; font-size: 11px;")
        layout.addWidget(time_label)
        
        container.setLayout(layout)
        return container
    
    def send_message(self):
        """Надсилає повідомлення"""
        try:
            if not self.current_chat_user_id:
                QMessageBox.warning(self, "Помилка", "Виберіть користувача для переписки")
                return
            
            message_text = self.message_input.text().strip()
            
            if not message_text:
                return
            
            result = self.api_client.send_message(
                self.user_id,
                self.current_chat_user_id,
                message_text
            )
            
            if isinstance(result, dict) and result.get("status") == "success":
                self.message_input.clear()
                self.load_messages()
            else:
                QMessageBox.critical(self, "Помилка", f"Не вдалося надіслати повідомлення")
        except Exception as e:
            print(f"Помилка при надсиланні повідомлення: {e}")
    
    def refresh_messages(self):
        """Оновлює повідомлення"""
        if self.current_chat_user_id:
            self.load_messages()
    
    def closeEvent(self, event):
        """Обробляє закриття вікна"""
        self.refresh_timer.stop()
        super().closeEvent(event)
