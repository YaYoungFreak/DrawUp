"""
UI Translations Dictionary
Автоматически сгенерированный словарь переводов для всех UI элементов
Ключ: objectName из .ui файла
Значение: словарь с RU и EN переводами
"""

UI_TRANSLATIONS = {
    # ========== Settings.ui ==========
    "settings_lbl": {"RU": "Настройки", "EN": "Settings"},
    "language_lbl": {"RU": "Язык интерфейса:", "EN": "Interface Language:"},
    "volume_lbl": {"RU": "Громкость:", "EN": "Volume:"},
    "tts_checkbox": {"RU": "Озвучивание гипотез (TTS)", "EN": "AI Hypothesis Voice (TTS)"},
    "cancel_btn": {"RU": "Отмена", "EN": "Cancel"},
    "save_btn": {"RU": "Сохранить", "EN": "Save"},

    # ========== ResultsDialog.ui ==========
    "title_lbl": {"RU": "Игра завершена!", "EN": "Game Finished!"},
    "score_lbl": {"RU": "Итоговый счёт:", "EN": "Final Score:"},
    "results_lbl": {"RU": "Результаты:", "EN": "Results:"},
    "ok_btn": {"RU": "OK", "EN": "OK"},

    # ========== Register.ui ==========
    "register_lbl": {"RU": "Регистрация", "EN": "Register"},
    "username": {"RU": "Имя пользователя", "EN": "Username"},
    "password": {"RU": "Пароль", "EN": "Password"},
    "confirm_password": {"RU": "Подтвердите пароль", "EN": "Confirm Password"},
    "register_btn": {"RU": "Регистрация", "EN": "Register"},
    "login_link": {"RU": "Уже есть аккаунт? Вход", "EN": "Already have an account? Login"},
    "back_btn": {"RU": "← Назад", "EN": "← Back"},

    # ========== Login.ui ==========
    "login_lbl": {"RU": "Вход", "EN": "Login"},
    "login_btn": {"RU": "Вход", "EN": "Login"},
    "register_link": {"RU": "Нет аккаунта? Регистрация", "EN": "Don't have an account? Register"},

    # ========== MainMenu.ui ==========
    "nick_lbl": {"RU": "Ник:", "EN": "Nick:"},
    "score_lbl": {"RU": "Счёт:", "EN": "Score:"},
    "login_btn": {"RU": "Вход", "EN": "Login"},
    "subtitle_lbl": {"RU": "Начни своё приключение", "EN": "Embark on Your Adventure"},
    "play_btn": {"RU": "▶  Играть", "EN": "▶  Play"},
    "profile_btn": {"RU": "👤  Профиль", "EN": "👤  Profile"},
    "history_btn": {"RU": "📋  История", "EN": "📋  History"},
    "settings_btn": {"RU": "⚙  Настройки", "EN": "⚙  Settings"},

    # ========== History.ui ==========
    "history_lbl": {"RU": "История игр", "EN": "Game History"},
    "expand_btn": {"RU": "Развернуть все", "EN": "Expand all"},
    "collapse_btn": {"RU": "Свернуть все", "EN": "Collapse all"},

    # ========== GameWindow.ui & GameWindsow.ui ==========
    "round_lbl": {"RU": "Раунд", "EN": "Round"},
    "word_lbl": {"RU": "Нарисуй:", "EN": "Draw:"},
    "timer_lbl": {"RU": "сек", "EN": "sec"},
    "predictions_title": {"RU": "Гипотезы ИИ:", "EN": "AI Hypotheses:"},
    "clear_btn": {"RU": "Очистить", "EN": "Clear"},
}

# Функция для получения перевода
def get_ui_translation(object_name: str, language: str = "RU"):
    """
    Получить перевод UI элемента
    
    Args:
        object_name: Имя объекта из .ui файла
        language: Язык ('RU' или 'EN')
    
    Returns:
        Перевод или исходное имя объекта если не найдено
    """
    if object_name in UI_TRANSLATIONS:
        translation = UI_TRANSLATIONS[object_name]
        if isinstance(translation, dict) and language in translation:
            return translation[language]
        elif isinstance(translation, dict):
            return translation.get("RU", object_name)
    return object_name


def get_all_ui_translations(language: str = "RU") -> dict:
    """
    Получить все переводы UI для указанного языка
    
    Args:
        language: Язык ('RU' или 'EN')
    
    Returns:
        Словарь {objectName: перевод}
    """
    result = {}
    for key, value in UI_TRANSLATIONS.items():
        if isinstance(value, dict) and language in value:
            result[key] = value[language]
        else:
            result[key] = value
    return result
