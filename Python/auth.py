"""
Модуль управления состоянием текущего пользователя.
Хранит информацию: {id, username, score}
"""

_current_user = None


def set_current_user(user):
    """Установить текущего пользователя."""
    global _current_user
    _current_user = user


def get_current_user():
    """Получить текущего пользователя."""
    return _current_user


def clear_current_user():
    """Очистить данные текущего пользователя."""
    global _current_user
    _current_user = None
