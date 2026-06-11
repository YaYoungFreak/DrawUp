"""
Окно истории игр.
"""

from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import (
    QStandardItemModel, QStandardItem, QFont, QColor, QBrush
)
from PyQt6.QtCore import Qt
import auth
from connection import Data
from PyUI.History import Ui_HistoryWindow


class HistoryWindow(QWidget, Ui_HistoryWindow):
    """Окно истории игр."""

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setup_connections()

    def setup_connections(self):
        """Настроить подключения сигналов."""
        self.back_btn.clicked.connect(self.go_back)
        self.history_tree.setHeaderHidden(True)

        self.history_model = QStandardItemModel()
        self.history_tree.setModel(self.history_model)

        try:
            self.expand_btn.clicked.connect(self.history_tree.expandAll)
            self.collapse_btn.clicked.connect(self.history_tree.collapseAll)
        except Exception:
            pass

        self.load_history()

    def load_history(self):
        """Загрузить историю игр."""
        user = auth.get_current_user()
        self.history_model.clear()

        if not user:
            return

        db = Data()
        games = db.get_user_history(user.get('id'))

        for g in games:
            top_text = f"Игра {g['id']} — {g['total']} очк. — {g['created']}"
            top = QStandardItem(top_text)
            top.setEditable(False)

            header_font = QFont()
            header_font.setPointSize(14)
            header_font.setBold(True)
            top.setFont(header_font)
            top.setForeground(QBrush(QColor("#FF8C42")))
            top.setBackground(QBrush(QColor("#fff3e6")))

            for r in g['rounds']:
                ri_text = f"Раунд {r['round_no']}: {r['word']} — {r['score']} очк."
                ri = QStandardItem(ri_text)
                ri.setEditable(False)

                rfont = QFont()
                rfont.setPointSize(12)
                ri.setFont(rfont)
                ri.setForeground(QBrush(QColor("#5c5c5c")))
                top.appendRow(ri)

            self.history_model.appendRow(top)

        self.history_tree.collapseAll()

    def go_back(self):
        """Вернуться в главное меню."""
        from main_menu import MainMenu
        self.main_menu = MainMenu()
        self.main_menu.show()
        self.close()
