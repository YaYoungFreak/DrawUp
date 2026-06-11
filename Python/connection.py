"""
Модуль управления базой данных SQLite для приложения DrawUp!
Обработка пользователей, игр и раундов.
"""

from PyQt6 import QtWidgets, QtSql
import hashlib
import binascii


class Data:
    """Класс для работы с базой данных приложения."""

    def __init__(self):
        super(Data, self).__init__()
        self.create_connection()

    def create_connection(self):
        """Инициализация соединения с БД и создание таблиц."""
        try:
            if QtSql.QSqlDatabase.database().isOpen():
                return True
        except Exception:
            pass

        db = QtSql.QSqlDatabase.addDatabase('QSQLITE')
        db.setDatabaseName('DrawUp_db.db')

        if not db.open():
            QtWidgets.QMessageBox.critical(
                None, "Ошибка подключения",
                "Не удалось открыть БД", QtWidgets.QMessageBox.Cancel
            )
            return False

        query = QtSql.QSqlQuery()
        # Таблица пользователей
        query.exec("CREATE TABLE IF NOT EXISTS users ("
                   "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                   "username TEXT NOT NULL UNIQUE, "
                   "password TEXT NOT NULL, "
                   "score INTEGER NOT NULL DEFAULT 0);")
        # Таблица игр
        query.exec("CREATE TABLE IF NOT EXISTS games ("
                   "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                   "user_id INTEGER NOT NULL, "
                   "total INTEGER NOT NULL, "
                   "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, "
                   "FOREIGN KEY(user_id) REFERENCES users(id));")
        # Таблица раундов
        query.exec("CREATE TABLE IF NOT EXISTS rounds ("
                   "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                   "game_id INTEGER NOT NULL, "
                   "round_no INTEGER NOT NULL, "
                   "word TEXT, "
                   "score INTEGER NOT NULL, "
                   "FOREIGN KEY(game_id) REFERENCES games(id));")
        return True

    def execute_query_with_params(self, sql_query, query_values=None):
        """Выполнить SQL запрос с параметрами."""
        query = QtSql.QSqlQuery()
        query.prepare(sql_query)

        if query_values is not None:
            for query_value in query_values:
                query.addBindValue(query_value)

        query.exec()
        return query

    def create_user(self, username, password):
        """Создать пользователя."""
        hashed = self._hash_password(password, username)
        sql_query = "INSERT INTO users (username, password) VALUES (?, ?)"
        self.execute_query_with_params(sql_query, [username, hashed])

    def get_user_by_username(self, username):
        """Получить пользователя по имени."""
        sql_query = "SELECT id, username, password, score FROM users WHERE username=?"
        q = self.execute_query_with_params(sql_query, [username])
        if q.next():
            return {
                "id": q.value(0),
                "username": q.value(1),
                "password": q.value(2),
                "score": q.value(3)
            }
        return None

    def check_user_credentials(self, username, password):
        """Проверить учётные данные пользователя."""
        user = self.get_user_by_username(username)
        if not user:
            return None
        if self._verify_password(password, username, user["password"]):
            return user
        return None

    def update_user_score(self, score, user_id):
        """Установить счёт пользователя."""
        sql_query = "UPDATE users SET score=? WHERE id=?"
        self.execute_query_with_params(sql_query, [score, user_id])

    def add_user_score(self, user_id, delta):
        """Добавить баллы к счёту пользователя."""
        sql_query = "UPDATE users SET score = score + ? WHERE id = ?"
        self.execute_query_with_params(sql_query, [delta, user_id])

    def _hash_password(self, password, salt):
        """Хешировать пароль с солью."""
        salt_bytes = salt.encode('utf-8')
        dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt_bytes, 100000)
        return binascii.hexlify(dk).decode('ascii')

    def _verify_password(self, password, salt, hashed):
        """Проверить пароль."""
        return self._hash_password(password, salt) == hashed

    def create_game(self, user_id, total, rounds):
        """Создать запись об игре."""
        query = self.execute_query_with_params(
            "INSERT INTO games (user_id, total) VALUES (?, ?)", [user_id, total]
        )
        game_id = int(query.lastInsertId())

        for r in rounds:
            self.execute_query_with_params(
                "INSERT INTO rounds (game_id, round_no, word, score) VALUES (?, ?, ?, ?)",
                [game_id, r.get('round_no'), r.get('word'), r.get('score')]
            )

    def get_user_history(self, user_id):
        """Получить историю игр пользователя."""
        q = self.execute_query_with_params(
            "SELECT id, total, created_at FROM games WHERE user_id=? ORDER BY id DESC",
            [user_id]
        )
        games = []
        while q.next():
            game_id = q.value(0)
            total = q.value(1)
            created = q.value(2)
            r_q = self.execute_query_with_params(
                "SELECT round_no, word, score FROM rounds WHERE game_id=? ORDER BY round_no",
                [game_id]
            )
            rounds = []
            while r_q.next():
                rounds.append({
                    'round_no': r_q.value(0),
                    'word': r_q.value(1),
                    'score': r_q.value(2)
                })
            games.append({
                'id': game_id,
                'total': total,
                'created': created,
                'rounds': rounds
            })
        return games

    def delete_user(self, user_id):
        """Удалить пользователя."""
        sql_query = "DELETE FROM users WHERE ID=?"
        self.execute_query_with_params(sql_query, [user_id])
