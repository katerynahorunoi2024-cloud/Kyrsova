import sys
from PyQt6.QtWidgets import QApplication
from api_client import ApiClient
from ui.login_window import LoginWindow
from ui.main_window import MainWindow

class SocialMediaApp:
    def __init__(self):
        self.api_client = ApiClient()
        self.login_window = None
        self.main_window = None

    def start(self):
        self.login_window = LoginWindow(self.api_client)
        self.login_window.login_success.connect(self.on_login_success)
        self.login_window.show()

    def on_login_success(self, user_id: int, username: str):
        """Обробка успішного входу"""
        self.main_window = MainWindow(self.api_client, user_id, username)
        self.main_window.show()


def main():
    app = QApplication(sys.argv)
    
    social_app = SocialMediaApp()
    social_app.start()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
