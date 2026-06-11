"""
Модуль управления игровой сессией.
- Выбор уникальных слов из words.txt (без повторений)
- Запуск 5 раундов по 20 секунд
- Учет очков (оставшееся время) при отгадывании
- Сохранение промежуточных результатов
- Показ финального диалога с результатами
"""

import os
import json
import random
from PyQt6.QtCore import QTimer
from round_start_dialog import RoundStartDialog


class GameSession:
    """Класс управления игровой сессией."""

    def __init__(self, game_window, words_file=None, rounds=5, round_time=20):
        self.parent = game_window
        self.rounds = rounds
        self.round_time = round_time
        self.current_round = 0
        self.remaining = 0
        self.timer = QTimer(self.parent)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)
        self.selected_words = []
        self.results = []
        self.round_active = False
        self._dialog_open = False

        if words_file is None:
            words_file = os.path.join(os.path.dirname(__file__), "words.txt")
        self.words_file = words_file
        self.load_words()

    def load_words(self):
        """Загрузить слова из файла."""
        if not os.path.exists(self.words_file):
            self.words = []
            return
        with open(self.words_file, "r", encoding="utf-8") as f:
            words = [ln.strip() for ln in f if ln.strip()]
        self.words = words

    def start(self):
        """Начать игровую сессию."""
        if len(self.words) < self.rounds:
            self.selected_words = self.words[:]
        else:
            self.selected_words = random.sample(self.words, k=self.rounds)
        self.results = []
        self.current_round = 0
        self.start_next_round()

    def start_next_round(self):
        """Начать следующий раунд."""
        if self.current_round >= self.rounds:
            self.finish()
            return

        self.target_word = self.selected_words[self.current_round]

        if self._dialog_open:
            return
        self._dialog_open = True

        dlg = RoundStartDialog(
            self.parent,
            round_index=self.current_round + 1,
            total_rounds=self.rounds,
            word=self.target_word,
            duration=self.round_time
        )
        dlg.exec()

        self.parent.round_lbl.setText(f"Раунд {self.current_round + 1}/{self.rounds}")
        self.parent.word_lbl.setText(self.target_word.upper())
        self._dialog_open = False

        self.parent.clear_canvas()
        self.parent.predictions_list.clear()

        self.round_active = True
        self.remaining = self.round_time
        self.parent.timer_lbl.setText(str(self.remaining))
        self.timer.start()

    def tick(self):
        """Тик таймера."""
        self.remaining -= 1
        if self.remaining < 0:
            self.remaining = 0
        self.parent.timer_lbl.setText(str(self.remaining))
        if self.remaining <= 0:
            self.record(0)

    def check_predictions(self, predicted_word):
        """Проверить предсказание ИИ."""
        if self.current_round >= self.rounds:
            return

        target = self.target_word.lower().strip()
        predicted_word = str(predicted_word).lower().strip()

        if target == predicted_word and self.round_active:
            self.record(self.remaining)

    def record(self, points):
        """Записать результат раунда."""
        if not self.round_active:
            return

        if self.timer.isActive():
            self.timer.stop()

        self.results.append({
            "word": self.target_word,
            "score": int(points)
        })

        self.round_active = False
        self.save_temp()
        self.current_round += 1

        QTimer.singleShot(1000, self.start_next_round)

    def save_temp(self):
        """Сохранить временные результаты."""
        summary = {
            "rounds": self.results,
            "total": sum(r["score"] for r in self.results)
        }
        tmp_path = os.path.join(os.path.dirname(__file__), "temp_results.json")
        try:
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(summary, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def finish(self):
        """Завершить сессию и показать результаты."""
        from results_dialog import ResultsDialog

        rounds_list = []
        total = sum(r["score"] for r in self.results)
        for i, r in enumerate(self.results, start=1):
            rounds_list.append(f"{i}. {r['word']} - {r['score']} очк.")

        dlg = ResultsDialog(self.parent)
        dlg.set_results(total, rounds_list)
        dlg.exec()

        try:
            import auth
            from connection import Data

            user = auth.get_current_user()
            if user:
                db = Data()
                rounds_to_save = []
                for i, r in enumerate(self.results, start=1):
                    rounds_to_save.append({
                        'round_no': i,
                        'word': r['word'],
                        'score': r['score']
                    })
                db.create_game(user.get('id'), total, rounds_to_save)
                db.add_user_score(user.get('id'), total)
                user['score'] = user.get('score', 0) + total
        except Exception:
            pass

        self.parent.go_back()
