"""
Главное меню приложения DrawUp!
"""

from PyQt6.QtWidgets import QWidget
import auth
from PyUI.MainMenu import Ui_MainMenu


class MainMenu(QWidget, Ui_MainMenu):
    """Главное меню."""

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setup_connections()

    def setup_connections(self):
        """Настроить подключения сигналов."""
        self.play_btn.clicked.connect(self.open_game)
        self.history_btn.clicked.connect(self.open_history)
        self.login_btn.clicked.connect(self.handle_login_btn)
        self.update_user_state()

    def handle_login_btn(self):
        """Обработать кнопку входа/выхода."""
        user = auth.get_current_user()
        if user:
            auth.clear_current_user()
            self.update_user_state()
        else:
            self.open_login()

    def open_game(self):
        """Открыть окно игры."""
        from game_window import GameWindow
        self.game_window = GameWindow()
        self.game_window.show()
        self.close()

    def open_history(self):
        """Открыть историю игр."""
        from history_window import HistoryWindow
        self.history_window = HistoryWindow()
        self.history_window.show()
        self.close()

    def open_login(self):
        """Открыть окно входа."""
        from login_window import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()

    def update_user_state(self):
        """Обновить отображение состояния пользователя."""
        user = auth.get_current_user()
        if user:
            self.nick_lbl.setText(user.get('username'))
            self.score_lbl.setText(f"Счёт: {user.get('score', 0)}")
            self.score_lbl.show()
            self.login_btn.setText("Выход")
        else:
            self.nick_lbl.setText("Гость")
            self.score_lbl.setText("")
            self.score_lbl.hide()
            self.login_btn.setText("Вход")
