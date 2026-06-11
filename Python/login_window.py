"""
Окно входа пользователя.
"""

from PyQt6.QtWidgets import QWidget, QMessageBox
from connection import Data
import auth
from PyUI.Login import Ui_LoginWindow


class LoginWindow(QWidget, Ui_LoginWindow):
    """Окно входа."""

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setup_connections()

    def setup_connections(self):
        """Настроить подключения сигналов."""
        self.login_btn.clicked.connect(self.handle_login)
        self.register_link.linkActivated.connect(self.open_register)
        self.back_btn.clicked.connect(self.go_back)

    def handle_login(self):
        """Обработать вход."""
        username = self.username.text()
        password = self.password.text()

        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        db = Data()
        user = db.check_user_credentials(username, password)
        if not user:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            return

        auth.set_current_user(user)
        QMessageBox.information(self, "Успешно", f"Вход выполнен как {username}")
        self.go_back()

    def open_register(self):
        """Открыть окно регистрации."""
        from register_window import RegisterWindow
        self.register_window = RegisterWindow()
        self.register_window.show()
        self.close()

    def go_back(self):
        """Вернуться в главное меню."""
        from main_menu import MainMenu
        self.main_menu = MainMenu()
        self.main_menu.show()
        self.close()
