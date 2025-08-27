from typing import List, Optional
from models.user import User
from db.db_connector import DBConnector


class UserRepository:
    def __init__(self):
        self.db_connector = DBConnector()

    def add_user(self, user: User) -> User:
        query = """
            INSERT INTO users (
                username, email, dob, password, createdAt, lastLoggedin
            ) VALUES (?, ?, ?, ?, ?, ?)
        """
        values = (
            user.username,
            user.email,
            user.dob.isoformat() if user.dob else None,
            user.password,
            user.createdAt.isoformat() if user.createdAt else None,
            user.lastLoggedin.isoformat() if user.lastLoggedin else None,
        )
        with self.db_connector as cursor:
            cursor.execute(query, values)
            user.id = cursor.lastrowid
        return user

    def get_user(self, user_id: int) -> Optional[User]:
        query = "SELECT * FROM users WHERE id = ?"
        values = (user_id,)
        row = self.db_connector.fetch_one(query, values)
        if row:
            return User(
                id=row[0],
                username=row[1],
                email=row[2],
                dob=row[3],
                password=row[4],
                createdAt=row[5],
                lastLoggedin=row[6],
            )
        return None

    def get_user_by_username(self, username: str) -> Optional[User]:
        query = "SELECT * FROM users WHERE username = ?"
        values = (username,)
        row = self.db_connector.fetch_one(query, values)
        if row:
            return User(
                id=row[0],
                username=row[1],
                email=row[2],
                dob=row[3],
                password=row[4],
                createdAt=row[5],
                lastLoggedin=row[6],
            )
        return None

    def check_user_exists(self, username: str) -> bool:
        query = "SELECT 1 FROM users WHERE username = ?"
        values = (username,)
        return self.db_connector.fetch_one(query, values) is not None

    def check_user_or_email_exists(self, name: str, email: str) -> bool:
        query = "SELECT 1 FROM users WHERE username = ? OR email = ?"
        values = (name, email)
        return self.db_connector.fetch_one(query, values) is not None

    def get_all_users(self) -> List[User]:
        query = "SELECT * FROM users"
        rows = self.db_connector.fetch_all(query)
        return [
            User(
                id=row[0],
                username=row[1],
                email=row[2],
                dob=row[3],
                password=row[4],
                createdAt=row[5],
                lastLoggedin=row[6],
            )
            for row in rows
        ]

    def update_user(self, user_id: int, user: User) -> bool:
        query = """
            UPDATE users SET
                username = ?,
                email = ?,
                dob = ?,
                password = ?,
                createdAt = ?,
                lastLoggedin = ?
            WHERE id = ?
        """
        values = (
            user.username,
            user.email,
            user.dob.isoformat() if user.dob else None,
            user.password,
            user.createdAt.isoformat(),
            user.lastLoggedin.isoformat(),
            user_id,
        )
        with self.db_connector as cursor:
            cursor.execute(query, values)
            return cursor.rowcount > 0

    def delete_user(self, user_id: int) -> bool:
        query = "DELETE FROM users WHERE id = ?"
        values = (user_id,)
        with self.db_connector as cursor:
            cursor.execute(query, values)
            return cursor.rowcount > 0
