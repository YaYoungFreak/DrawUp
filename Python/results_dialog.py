"""
Диалоговое окно результатов игры.
"""

from PyQt6.QtWidgets import QDialog
from PyUI.ResultsDialog import Ui_ResultsDialog


class ResultsDialog(QDialog, Ui_ResultsDialog):
    """Диалог результатов."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.setup_connections()

    def setup_connections(self):
        """Настроить подключения сигналов."""
        self.ok_btn.clicked.connect(self.accept)

    def set_results(self, score, results_list):
        """Установить результаты."""
        self.score_lbl.setText(f"Итоговый счёт: {score} очков")
        self.results_list.clear()
        self.results_list.addItems(results_list)
