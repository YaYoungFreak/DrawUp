"""
Главный файл запуска приложения DrawUp!
"""
import sys
from PyQt6.QtWidgets import QApplication
from main_menu import MainMenu

def main():
    app = QApplication(sys.argv)
    window = MainMenu()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()