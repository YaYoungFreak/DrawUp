"""
Окно игры DrawUp!
"""

from PyQt6.QtWidgets import QWidget, QListWidgetItem
from PyQt6.QtGui import QPixmap, QPainter, QPen
from PyQt6.QtCore import Qt, QPoint, QTime, QEvent, QTimer
from game_session import GameSession
import requests
import json
import re
from PyUI.GameWindow import Ui_GameWindow

# URL API Google QuickDraw
QUICKDRAW_API_URL = ("https://inputtools.google.com/request?"
                     "ime=handwriting&app=quickdraw&dbg=1&cs=1&oe=UTF-8")

class GameWindow(QWidget, Ui_GameWindow):
    """Окно игры."""

    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.drawing = False
        self.last_point = QPoint()
        self.stroke_start_time = None
        self.strokes = []
        self.current_stroke = None
        self.canvas_pixmap = None
        self.painter = None

        self.canvas_lbl.installEventFilter(self)
        self.setup_connections()

    def setup_connections(self):
        """Настроить подключения сигналов."""
        self.clear_btn.clicked.connect(self.clear_canvas)
        self.back_btn.clicked.connect(self.go_back)
        
    def showEvent(self, event):
        """Инициализация холста после показа окна"""
        super().showEvent(event)
        if self.canvas_pixmap is None:
            self.init_canvas()
        # Начинаем игровую сессию (выбор слов, запуск таймера)
        if not hasattr(self, 'session_started') or not self.session_started:
            self.session = GameSession(self)
            # Delay start slightly so the main window is shown before the round dialog
            QTimer.singleShot(150, self.session.start)
            self.session_started = True
        
    def init_canvas(self):
        """Инициализирует холст (QPixmap) для рисования."""
        width = self.canvas_lbl.width()
        height = self.canvas_lbl.height()
        
        if width <= 0 or height <= 0:
            width = 500
            height = 500
            
        self.canvas_pixmap = QPixmap(width, height)
        self.canvas_pixmap.fill(Qt.GlobalColor.white)
        self.canvas_lbl.setPixmap(self.canvas_pixmap)
        # запомним текущий базовый размер холста для последующего масштабирования
        self.canvas_size = (width, height)

    def clear_canvas(self):
        """Очищает холст, сбрасывает данные о рисунке и список предсказаний."""
        self.strokes = []
        self.current_stroke = None
        if self.canvas_pixmap:
            self.canvas_pixmap.fill(Qt.GlobalColor.white)
            self.canvas_lbl.setPixmap(self.canvas_pixmap)
        self.predictions_list.clear()

    def eventFilter(self, source, event):
        """Отлавливает события мыши, происходящие на self.canvas_lbl."""
        if source is self.canvas_lbl:
            if event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.LeftButton:
                    self.start_draw(event.pos())
                    return True
            elif event.type() == QEvent.Type.MouseMove:
                if self.drawing:
                    self.draw_move(event.pos())
                    return True
            elif event.type() == QEvent.Type.MouseButtonRelease:
                if event.button() == Qt.MouseButton.LeftButton and self.drawing:
                    self.end_draw(event.pos())
                    return True
        return super().eventFilter(source, event)

    def start_draw(self, pos):
        """Начинает новый штрих (мазок) рисования."""
        if self.canvas_pixmap is None:
            self.init_canvas()
            
        if not self.strokes:
            self.predictions_list.clear()

        self.drawing = True
        self.last_point = pos
        self.stroke_start_time = QTime.currentTime()
        self.current_stroke = [[], [], []]
        self.add_point_to_stroke(pos, 0)
        
        self.painter = QPainter(self.canvas_pixmap)
        pen = QPen(Qt.GlobalColor.black, 7, Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        self.painter.setPen(pen)
        self.painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.painter.drawPoint(pos)
        self.painter.end()
        
        self.canvas_lbl.setPixmap(self.canvas_pixmap)
        self.canvas_lbl.update()

    def draw_move(self, pos):
        """Обрабатывает движение мыши во время рисования."""
        if not self.drawing or self.canvas_pixmap is None:
            return
            
        elapsed_ms = self.stroke_start_time.msecsTo(QTime.currentTime())
        self.add_point_to_stroke(pos, elapsed_ms)
        
        self.painter = QPainter(self.canvas_pixmap)
        pen = QPen(Qt.GlobalColor.black, 7, Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        self.painter.setPen(pen)
        self.painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.painter.drawLine(self.last_point, pos)
        self.painter.end()
        
        self.last_point = pos
        
        self.canvas_lbl.setPixmap(self.canvas_pixmap)
        self.canvas_lbl.update()

    def end_draw(self, pos):
        """
        Завершает текущий штрих (мазок) и отправляет данные в Google API.
        """
        if not self.drawing or self.canvas_pixmap is None:
            return

        elapsed_ms = self.stroke_start_time.msecsTo(QTime.currentTime())
        self.add_point_to_stroke(pos, elapsed_ms)
        
        if self.last_point != pos:
            self.painter = QPainter(self.canvas_pixmap)
            pen = QPen(Qt.GlobalColor.black, 7, Qt.PenStyle.SolidLine,
                       Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            self.painter.setPen(pen)
            self.painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            self.painter.drawLine(self.last_point, pos)
            self.painter.end()
        
        self.drawing = False
        self.last_point = QPoint()
        
        self.strokes.append(self.current_stroke)
        self.current_stroke = None
        
        self.canvas_lbl.setPixmap(self.canvas_pixmap)
        self.canvas_lbl.update()
        
        self.send_drawing_to_google()

    def add_point_to_stroke(self, pos, elapsed_ms):
        """Добавляет X, Y и time в текущий список штриха."""
        if self.current_stroke:
            self.current_stroke[0].append(pos.x())
            self.current_stroke[1].append(pos.y())
            self.current_stroke[2].append(elapsed_ms)

    def get_formatted_drawing_data(self):
        """
        Собирает все данные о рисунке в JSON-совместимый словарь
        для отправки в API Google.
        """
        guide_width = self.canvas_lbl.width()
        guide_height = self.canvas_lbl.height()
        
        data_to_send = {
            "input_type": 0,
            "requests": [
                {
                    "language": "quickdraw",
                    "writing_guide": {
                        "width": guide_width,
                        "height": guide_height
                    },
                    "ink": self.strokes
                }
            ]
        }
        return data_to_send

    def send_drawing_to_google(self):
        """Отправляет текущий рисунок в API Google и обновляет список предсказаний."""
        data = self.get_formatted_drawing_data()
        self.predictions_list.clear()
        
        try:
            response = requests.post(
                QUICKDRAW_API_URL, 
                data=json.dumps(data), 
                headers={'Content-Type': 'application/json'}
            )
            response.raise_for_status()
            
            result = response.json()
            
            if result[0] != "SUCCESS":
                print("Ошибка API: " + str(result))
                return

            debug_info_str = result[1][0][3]['debug_info']
            
            match = re.search(r'SCORESINKS: (.+?) Combiner:', debug_info_str)
            if not match:
                print("Ошибка парсинга: SCORESINKS не найдены.")
                return

            scores_str = match.group(1).replace('\\"', '"')
            scores_data = json.loads(scores_str)[:5]
            scores_sum = sum(score if score >= 0.5 else 0.5 for _, score in scores_data)
            scores = [score for _, score in scores_data][::-1]

            for i, (word, _) in enumerate(scores_data):
                score = scores[i]
                if score < 0.5:
                    score = 0.5
                score = (100 * score / scores_sum)
                item_text = f"{i + 1}. {word} - {score:.0f}%"

                list_item = QListWidgetItem(item_text)
                
                if i == 0:
                    list_item.setForeground(Qt.GlobalColor.darkRed)
                    list_item.setText(f"🔥 ЛУЧШЕЕ: {word} - {score:.0f}%")
                
                self.predictions_list.addItem(list_item)
            # Проверим предсказания на совпадение с загаданным словом
            predicted_words = [w for w, _ in scores_data]
            if hasattr(self, 'session'):
                # передаём список слов в нижнем регистре
                self.session.check_predictions(predicted_words[0])
                
        except requests.exceptions.RequestException as e:
            print(f"Ошибка сети: {e}")
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            print(f"Ошибка обработки данных: {e}")
        
    def setup_connections(self):
        """Настройка подключений кнопок"""
        self.back_btn.clicked.connect(self.go_back)
        self.clear_btn.clicked.connect(self.clear_canvas)
        
    def go_back(self):
        """Вернуться в главное меню"""
        from main_menu import MainMenu
        self.main_menu = MainMenu()
        self.main_menu.show()
        self.close()
        
    def show_results(self):
        """Показать результаты игры"""
        from results_dialog import ResultsDialog
        dialog = ResultsDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.go_back()