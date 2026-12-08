import sqlite3
from typing import Optional, List, Dict

MAX_NAME_LEN = 256
MAX_MESSAGE_LEN = 8096


class DatabaseRepository:
    # класс-репозиторий для таблицы comments
    def __init__(self, db_path: str = ":memory:"):
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row  # доступ по имени колонки
        self._create_table()

    def _create_table(self) -> None:
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id      INTEGER PRIMARY KEY,
                name    TEXT NOT NULL CHECK(length(name) <= 256),
                message TEXT NOT NULL CHECK(length(message) <= 8096)
            )
            """
        )
        self.connection.commit()

    # валидация
    @staticmethod
    def _validate_types(comment_id: int, username: str, message: str) -> None:
        if not isinstance(comment_id, int):
            raise TypeError("comment_id должен быть int")
        if not isinstance(username, str):
            raise TypeError("username должен быть str")
        if not isinstance(message, str):
            raise TypeError("message должен быть str")

    @staticmethod
    def _validate_lengths(username: str, message: str) -> None:
        if len(username) > MAX_NAME_LEN:
            raise ValueError(f"Имя длиннее {MAX_NAME_LEN} символов")
        if len(message) > MAX_MESSAGE_LEN:
            raise ValueError(f"Сообщение длиннее {MAX_MESSAGE_LEN} символов")

    # crud (create-read-update-delete)
    def get_by_id(self, comment_id: int) -> Optional[Dict]:
        cur = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?", (comment_id,)
        )
        row = cur.fetchone()
        return dict(row) if row else None

    def get_by_name(self, username: str) -> List[Dict]:
        cur = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        )
        return [dict(r) for r in cur.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        self._validate_types(comment_id, username, message)
        self._validate_lengths(username, message)
        try:
            self.connection.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, username, message),
            )
            self.connection.commit()
            return True
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Запись с id={comment_id} уже существует"
            ) from exc

    def update(self, comment_id: int, new_message: str) -> bool:
        if not isinstance(new_message, str):
            raise TypeError("new_message должен быть str")
        if len(new_message) > MAX_MESSAGE_LEN:
            raise ValueError(f"Сообщение длиннее {MAX_MESSAGE_LEN} символов")

        cur = self.connection.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id),
        )
        self.connection.commit()
        if cur.rowcount == 0:
            raise ValueError(f"Запись с id={comment_id} не найдена")
        return True

    def delete(self, comment_id: int) -> bool:
        cur = self.connection.execute(
            "DELETE FROM comments WHERE id = ?", (comment_id,)
        )
        self.connection.commit()
        if cur.rowcount == 0:
            return False
        return True

    def close(self) -> None:
        self.connection.close()