"""
Диалог подготовки к раунду с словом и обратным отсчётом.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QSizePolicy
)
from PyQt6.QtCore import Qt


class RoundStartDialog(QDialog):
    """Диалог начала раунда."""

    def __init__(self, parent=None, round_index=1, total_rounds=5,
                 word="", duration=20):
        super().__init__(parent)
        self.setWindowTitle("Приготовьтесь!")
        self.setModal(True)
        self.resize(500, 300)

        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel(f"Рисунок {round_index}/{total_rounds}")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("QLabel{font-size:14px;color:#666}")
        layout.addWidget(header)

        title = QLabel("Нарисуйте предмет")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("QLabel{font-size:24px;font-weight:bold}")
        layout.addWidget(title)

        word_lbl = QLabel(word.upper())
        word_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        word_lbl.setWordWrap(True)
        word_lbl.setStyleSheet("QLabel{font-size:36px;font-weight:bold}")
        layout.addWidget(word_lbl, stretch=1)

        time_lbl = QLabel(f"за {duration} секунд")
        time_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_lbl.setStyleSheet("QLabel{font-size:18px}")
        layout.addWidget(time_lbl)

        btn = QPushButton("OK")
        btn.setSizePolicy(QSizePolicy.Policy.Expanding,
                          QSizePolicy.Policy.Fixed)
        btn.setStyleSheet(
            "QPushButton{background:#2ecc71;color:white;padding:10px "
            "20px;border-radius:4px;font-weight:bold}"
        )
        btn.clicked.connect(self.accept)
        layout.addWidget(btn)

        self.setLayout(layout)
