"""
Окно регистрации пользователя.
"""

from PyQt6.QtWidgets import QWidget, QMessageBox
from connection import Data
from PyUI.Register import Ui_RegisterWindow


class RegisterWindow(QWidget, Ui_RegisterWindow):
    """Окно регистрации."""

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setup_connections()

    def setup_connections(self):
        """Настроить подключения сигналов."""
        self.register_btn.clicked.connect(self.handle_register)
        self.login_link.linkActivated.connect(self.open_login)
        self.back_btn.clicked.connect(self.go_back)

    def handle_register(self):
        """Обработать регистрацию."""
        username = self.username.text()
        password = self.password.text()
        confirm = self.confirm_password.text()

        if not username or not password or not confirm:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        if password != confirm:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают!")
            return

        db = Data()
        existing = db.get_user_by_username(username)
        if existing:
            QMessageBox.warning(
                self, "Ошибка",
                "Пользователь с таким логином уже существует!"
            )
            return

        db.create_user(username, password)
        QMessageBox.information(
            self, "Успешно",
            "Регистрация прошла успешно! Пожалуйста, войдите."
        )
        self.open_login()

    def open_login(self):
        """Открыть окно входа."""
        from login_window import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()

    def go_back(self):
        """Вернуться в главное меню."""
        from main_menu import MainMenu
        self.main_menu = MainMenu()
        self.main_menu.show()
        self.close()



import sys
from PyQt6.QtWidgets import QApplication
def main():
    app = QApplication(sys.argv)
    window = RegisterWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()