from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QScrollArea, QLineEdit, 
                             QMessageBox, QFrame, QDialog, QTextEdit)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QPixmap, QColor, QFont, QIcon
from api_client import ApiClient
from .create_post import CreatePostWindow
from .messaging_window import MessagingWindow
from .style import COLORS, GLOBAL_STYLE, PRIMARY_BUTTON, SECONDARY_BUTTON, LARGE_INPUT
import requests


class CommentsDialog(QDialog):
    """Діалог для перегляду та додавання коментарів"""
    
    def __init__(self, post_id, api_client, user_id, username):
        super().__init__()
        self.post_id = post_id
        self.api_client = api_client
        self.user_id = user_id
        self.username = username
        
        self.setWindowTitle("Коментарі")
        self.setGeometry(200, 200, 600, 500)
        self.setStyleSheet(GLOBAL_STYLE)
        self.init_ui()
        self.load_comments()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Заголовок
        title = QLabel("💬 Коментарі")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(14)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {COLORS['text_primary']};")
        layout.addWidget(title)
        
        # Список коментарів
        scroll = QScrollArea()
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
        """)
        scroll.setWidgetResizable(True)
        
        self.comments_container = QWidget()
        self.comments_layout = QVBoxLayout()
        self.comments_layout.setSpacing(12)
        self.comments_layout.addStretch()
        
        self.comments_container.setLayout(self.comments_layout)
        scroll.setWidget(self.comments_container)
        layout.addWidget(scroll, 1)
        
        # Форма для додавання коментаря
        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)
        
        self.comment_input = QLineEdit()
        self.comment_input.setPlaceholderText("Напишіть коментар...")
        self.comment_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['input_bg']};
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
        input_layout.addWidget(self.comment_input)
        
        send_btn = QPushButton("Відправити")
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
        """)
        send_btn.clicked.connect(self.add_comment)
        input_layout.addWidget(send_btn)
        
        layout.addLayout(input_layout)
        self.setLayout(layout)
    
    def load_comments(self):
        """Завантажує коментарі для поста"""
        try:
            comments = self.api_client.get_comments(self.post_id)
            
            # Очищення існуючих коментарів
            while self.comments_layout.count() > 1:
                item = self.comments_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            if not comments or (isinstance(comments, list) and len(comments) == 0):
                no_comments = QLabel("Поки немає коментарів. Будьте першим!")
                no_comments.setAlignment(Qt.AlignmentFlag.AlignCenter)
                no_comments.setStyleSheet(f"color: {COLORS['text_muted']}; padding: 20px;")
                self.comments_layout.insertWidget(0, no_comments)
            else:
                for comment in comments:
                    if isinstance(comment, dict) and 'username' in comment:
                        comment_widget = self.create_comment_widget(comment)
                        self.comments_layout.insertWidget(0, comment_widget)
        except Exception as e:
            print(f"Помилка при завантаженні коментарів: {e}")
    
    def create_comment_widget(self, comment):
        """Створює widget для одного коментаря"""
        container = QFrame()
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['input_bg']};
                border-radius: 8px;
                padding: 12px;
                border: 1px solid {COLORS['border']};
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        # Ім'я користувача та дата
        header = QHBoxLayout()
        username_label = QLabel(f"👤 {comment.get('username', 'Невідомий')}")
        username_font = QFont()
        username_font.setBold(True)
        username_label.setFont(username_font)
        username_label.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")
        header.addWidget(username_label)
        
        date_label = QLabel(comment.get('created_at', '')[:10])
        date_label.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent; font-size: 11px;")
        header.addWidget(date_label)
        header.addStretch()
        layout.addLayout(header)
        
        # Текст коментаря
        text_label = QLabel(comment.get('comment_text', ''))
        text_label.setWordWrap(True)
        text_label.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")
        layout.addWidget(text_label)
        
        container.setLayout(layout)
        return container
    
    def add_comment(self):
        """Додає новий коментар"""
        try:
            comment_text = self.comment_input.text().strip()
            
            if not comment_text:
                QMessageBox.warning(self, "Помилка", "Будь ласка, напишіть коментар")
                return
            
            result = self.api_client.create_comment(self.post_id, self.user_id, comment_text)
            
            if isinstance(result, dict) and result.get("status") == "success":
                self.comment_input.clear()
                self.load_comments()
                QMessageBox.information(self, "Успіх", "Коментар успішно додано!")
            else:
                QMessageBox.critical(self, "Помилка", f"Не вдалося додати коментар: {result.get('message', 'Невідома помилка')}")
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Помилка при додаванні коментаря: {str(e)}")

class PostCard(QFrame):
    """Modern post card widget"""
    
    def __init__(self, post_data, api_client, user_id, refresh_callback):
        super().__init__()
        self.post_data = post_data
        self.api_client = api_client
        self.user_id = user_id
        self.refresh_callback = refresh_callback
        self.likes_count = 0
        self.user_liked = False
        self.init_ui()
        self.load_likes()

    def init_ui(self):
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 12px;
                padding: 0px;
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        # Header with avatar and user info
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        # Avatar
        avatar_label = QLabel("👤")
        avatar_label.setStyleSheet(f"""
            QLabel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {COLORS['primary']}, 
                    stop:1 {COLORS['accent_purple']});
                color: white;
                font-size: 24px;
                border-radius: 22px;
                padding: 8px;
                min-width: 44px;
                max-width: 44px;
                min-height: 44px;
                max-height: 44px;
            }}
        """)
        avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(avatar_label)
        
        # User info
        user_info_layout = QVBoxLayout()
        user_info_layout.setSpacing(2)
        
        username = QLabel(self.post_data['username'])
        username_font = QFont()
        username_font.setBold(True)
        username_font.setPointSize(11)
        username.setFont(username_font)
        username.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")
        user_info_layout.addWidget(username)
        
        date_label = QLabel(self.post_data['created_at'][:10])
        date_label.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent; font-size: 12px;")
        user_info_layout.addWidget(date_label)
        
        header_layout.addLayout(user_info_layout)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Вміст
        content = QLabel(self.post_data['content_text'])
        content.setWordWrap(True)
        content.setStyleSheet(f"""
            font-size: 14px; 
            color: {COLORS['text_primary']}; 
            line-height: 1.6; 
            padding: 4px;
            background: transparent;
        """)
        layout.addWidget(content)

        # Зображення якщо доступне
        if self.post_data.get('image_path'):
            try:
                image_url = self.api_client.get_image_url(self.post_data['image_path'])
                response = requests.get(image_url)
                
                if response.status_code == 200:
                    pixmap = QPixmap()
                    pixmap.loadFromData(response.content)
                    
                    if not pixmap.isNull():
                        scaled_pixmap = pixmap.scaledToWidth(520, Qt.TransformationMode.SmoothTransformation)
                        image_container = QFrame()
                        image_container.setStyleSheet(f"""
                            QFrame {{
                                background-color: {COLORS['input_bg']};
                                border-radius: 8px;
                                padding: 0px;
                                margin: 8px 0px;
                            }}
                        """)
                        image_layout = QVBoxLayout()
                        image_layout.setContentsMargins(0, 0, 0, 0)
                        
                        image_label = QLabel()
                        image_label.setPixmap(scaled_pixmap)
                        image_label.setStyleSheet("border-radius: 8px; background: transparent;")
                        image_layout.addWidget(image_label)
                        
                        image_container.setLayout(image_layout)
                        layout.addWidget(image_container)
            except Exception as e:
                print(f"Помилка при завантаженні зображення: {e}")

        # Розділювач
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet(f"background-color: {COLORS['border']}; max-height: 1px;")
        layout.addWidget(separator)

        # Дії
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)
        
        self.like_button = QPushButton("❤️ Лайк")
        self.like_button.clicked.connect(self.toggle_like)
        self.like_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.like_button.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                color: {COLORS['text_secondary']};
            }}
            QPushButton:hover {{
                background-color: {COLORS['card_hover']};
                border-color: {COLORS['accent_pink']};
                color: {COLORS['accent_pink']};
            }}
        """)
        actions_layout.addWidget(self.like_button)
        
        self.likes_label = QLabel("0 лайків")
        self.likes_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;")
        actions_layout.addWidget(self.likes_label)
        
        # Кнопка коментарів
        self.comments_button = QPushButton("💬 Коментарі")
        self.comments_button.clicked.connect(self.open_comments)
        self.comments_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.comments_button.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                color: {COLORS['text_secondary']};
            }}
            QPushButton:hover {{
                background-color: {COLORS['card_hover']};
                border-color: {COLORS['accent_blue']};
                color: {COLORS['accent_blue']};
            }}
        """)
        actions_layout.addWidget(self.comments_button)
        
        actions_layout.addStretch()
        
        layout.addLayout(actions_layout)

        self.setLayout(layout)

    def load_likes(self):
        """Завантажує кількість лайків"""
        try:
            # Використовується поле 'id' з відповіді сервера, резервний варіант 'post_id' для сумісності
            post_id = self.post_data.get('id', self.post_data.get('post_id'))
            if not post_id:
                return
            
            result = self.api_client.get_likes(post_id)
            if isinstance(result, dict) and result.get("status") == "success":
                self.likes_count = result.get("likes_count", 0)
                user_likes = result.get("user_likes", [])
                self.user_liked = self.user_id in user_likes
                self.update_like_button()
        except Exception as e:
            print(f"Помилка при завантаженні лайків: {e}")

    def toggle_like(self):
        """Перемикає статус лайку"""
        try:
            # Використовується поле 'id' з відповіді сервера, резервний варіант 'post_id' для сумісності
            post_id = self.post_data.get('id', self.post_data.get('post_id'))
            if not post_id:
                return
            
            if self.user_liked:
                result = self.api_client.unlike_post(post_id, self.user_id)
                if isinstance(result, dict) and result.get("status") == "success":
                    # Перезавантажуємо інформацію про лайки
                    self.load_likes()
                else:
                    print(f"Помилка при видаленні лайку: {result}")
            else:
                result = self.api_client.like_post(post_id, self.user_id)
                if isinstance(result, dict) and result.get("status") == "success":
                    # Перезавантажуємо інформацію про лайки
                    self.load_likes()
                else:
                    print(f"Помилка при додаванні лайку: {result}")
        except Exception as e:
            print(f"Помилка при перемиканні лайку: {e}")

    def update_like_button(self):
        """Оновлює зовнішній вигляд кнопки лайку"""
        if self.user_liked:
            self.like_button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {COLORS['accent_pink']};
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-size: 13px;
                    font-weight: 600;
                    color: white;
                }}
                QPushButton:hover {{
                    background-color: #DB1D73;
                }}
            """)
        else:
            self.like_button.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    border: 1px solid {COLORS['border']};
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-size: 13px;
                    font-weight: 600;
                    color: {COLORS['text_secondary']};
                }}
                QPushButton:hover {{
                    background-color: {COLORS['card_hover']};
                    border-color: {COLORS['accent_pink']};
                    color: {COLORS['accent_pink']};
                }}
            """)
        
        self.likes_label.setText(f"{self.likes_count} {'лайків' if self.likes_count != 1 else 'лайк'}")

    def open_comments(self):
        """Відкриває діалог з коментарями"""
        try:
            post_id = self.post_data.get('id', self.post_data.get('post_id'))
            if not post_id:
                return
            
            dialog = CommentsDialog(post_id, self.api_client, self.user_id, 
                                   self.post_data.get('username', 'Невідомий'))
            dialog.exec()
        except Exception as e:
            print(f"Помилка при відкриванні коментарів: {e}")


class MainWindow(QMainWindow):
    """Головне вікно додатку"""
    
    def __init__(self, api_client: ApiClient, user_id: int, username: str):
        super().__init__()
        self.api_client = api_client
        self.user_id = user_id
        self.username = username
        self.create_post_window = None
        self.messaging_window = None
        
        self.setWindowTitle(f"SocialVibe - {username}")
        self.setGeometry(100, 100, 1000, 800)
        self.setStyleSheet(GLOBAL_STYLE)
        
        self.init_ui()
        self.load_posts()
        
        # Автоматичне оновлення постів кожні 5 секунд
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.load_posts)
        self.refresh_timer.start(5000)

    def init_ui(self):
        """Ініціалізує головний інтерфейс"""
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        header = self.create_header()
        main_layout.addWidget(header)

        # Main content
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)

        # Sidebar
        sidebar = self.create_sidebar()
        content_layout.addWidget(sidebar, 0)

        # Feed
        feed = self.create_feed()
        content_layout.addWidget(feed, 1)

        content_widget = QWidget()
        content_widget.setLayout(content_layout)
        main_layout.addWidget(content_widget, 1)

        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    def create_header(self):
        """Створює заголовок з логотипом та навігацією"""
        header = QFrame()
        header.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border-bottom: 1px solid {COLORS['border']};
            }}
        """)
        header.setFixedHeight(70)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 0, 20, 0)
        header_layout.setSpacing(20)

        # Logo
        logo = QLabel("✨ SocialVibe")
        logo_font = QFont()
        logo_font.setPointSize(18)
        logo_font.setBold(True)
        logo.setFont(logo_font)
        logo.setStyleSheet(f"""
            color: {COLORS['primary']};
            background: transparent;
        """)
        header_layout.addWidget(logo)

        header_layout.addStretch()

        # Інформація користувача
        user_label = QLabel(f"👤 {self.username}")
        user_label.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent; font-weight: 600;")
        header_layout.addWidget(user_label)

        # Кнопка виходу
        logout_btn = QPushButton("Вихід")
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['error']};
                border: 1px solid {COLORS['error']};
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: rgba(239, 68, 68, 0.1);
            }}
        """)
        logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(logout_btn)

        header.setLayout(header_layout)
        return header

    def create_sidebar(self):
        """Створює бічну панель навігації"""
        sidebar = QFrame()
        sidebar.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border-radius: 12px;
                border: 1px solid {COLORS['border']};
            }}
        """)
        sidebar.setFixedWidth(200)

        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(16, 16, 16, 16)
        sidebar_layout.setSpacing(12)

        # Пункти навігації
        nav_items = [
            ("🏠 Домівка", self.load_posts),
            ("📝 Створити пост", self.open_create_post),
            ("💬 Повідомлення", self.open_messaging),
        ]

        for label, callback in nav_items:
            btn = QPushButton(label)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: {COLORS['text_primary']};
                    border: none;
                    border-radius: 6px;
                    padding: 12px;
                    text-align: left;
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background-color: {COLORS['card_hover']};
                    color: {COLORS['primary']};
                }}
            """)
            btn.clicked.connect(callback)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        sidebar.setLayout(sidebar_layout)
        return sidebar

    def create_feed(self):
        """Створює головну область стрічки"""
        feed_container = QFrame()
        feed_container.setStyleSheet("border: none; background: transparent;")

        feed_layout = QVBoxLayout()
        feed_layout.setContentsMargins(0, 0, 0, 0)
        feed_layout.setSpacing(16)

        # Кнопка створення поста
        create_btn = QPushButton("📝 Що у вас нового?")
        create_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['card_bg']};
                color: {COLORS['text_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 12px;
                padding: 16px;
                font-weight: 600;
                text-align: left;
            }}
            QPushButton:hover {{
                background-color: {COLORS['card_hover']};
                color: {COLORS['primary']};
            }}
        """)
        create_btn.clicked.connect(self.open_create_post)
        feed_layout.addWidget(create_btn)

        # Область прокрутки для постів
        scroll = QScrollArea()
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
        """)
        scroll.setWidgetResizable(True)

        self.posts_container = QWidget()
        self.posts_layout = QVBoxLayout()
        self.posts_layout.setSpacing(16)
        self.posts_layout.addStretch()

        self.posts_container.setLayout(self.posts_layout)
        scroll.setWidget(self.posts_container)

        feed_layout.addWidget(scroll, 1)

        feed_container.setLayout(feed_layout)
        return feed_container

    def load_posts(self):
        """Завантажує та відображає пости"""
        try:
            result = self.api_client.get_posts()
            
            # Очищення існуючих постів
            while self.posts_layout.count() > 1:
                item = self.posts_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

            # Обробка відповідей у вигляді списку та словника
            posts = []
            if isinstance(result, list):
                # Пряма відповідь списку від сервера
                posts = result
            elif isinstance(result, dict):
                # Відповідь словника з перевіркою статусу
                if result.get("status") == "error":
                    # Показ повідомлення про помилку
                    error_label = QLabel(f"Помилка: {result.get('message', 'Невідома помилка')}")
                    error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    error_label.setStyleSheet(f"color: {COLORS['error']}; padding: 40px;")
                    self.posts_layout.insertWidget(0, error_label)
                    return
                posts = result.get("posts", [])
            
            if not posts:
                no_posts = QLabel("Поки немає постів. Будьте першим, хто поділиться!")
                no_posts.setAlignment(Qt.AlignmentFlag.AlignCenter)
                no_posts.setStyleSheet(f"color: {COLORS['text_muted']}; padding: 40px;")
                self.posts_layout.insertWidget(0, no_posts)
            else:
                for post in posts:
                    post_card = PostCard(post, self.api_client, self.user_id, self.load_posts)
                    self.posts_layout.insertWidget(0, post_card)
        except Exception as e:
            print(f"Помилка при завантаженні постів: {e}")

    def open_create_post(self):
        """Відкриває вікно створення поста"""
        self.create_post_window = CreatePostWindow(self.api_client, self.user_id)
        self.create_post_window.post_created.connect(self.load_posts)
        self.create_post_window.show()


    def open_messaging(self):
        """Відкриває вікно переписки"""
        self.messaging_window = MessagingWindow(self.api_client, self.user_id, self.username)
        self.messaging_window.show()

    def logout(self):
        """Вихід користувача"""
        reply = QMessageBox.question(self, "Вихід", "Ви впевнені, що хочете вийти?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.refresh_timer.stop()
            self.close()
