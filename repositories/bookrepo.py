from typing import List, Optional
from models.books import Book
from db.db_connector import DBConnector


class BookRepository:
    def __init__(self):
        self.db_connector = DBConnector()

    def add_book(self, book: Book) -> Book:
        query = """
            INSERT INTO books (title, imdb_id, description, finalPrice, prev_book_id, auther_id, status, published_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        values = (
            book.title,
            book.imdb_id,
            book.description,
            book.finalPrice,
            book.prev_book_id,
            book.auther_id,
            book.status,
            book.published_date.isoformat() if book.published_date else None,
        )
        with self.db_connector as cursor:
            cursor.execute(query, values)
            book.id = cursor.lastrowid
        return book

    def get_book(self, book_id: int) -> Optional[Book]:
        query = "SELECT * FROM books WHERE id = ?"
        values = (book_id,)
        row = self.db_connector.fetch_one(query, values)
        if row:
            return Book(
                id=row[0],
                title=row[1],
                imdb_id=row[2],
                description=row[3],
                finalPrice=row[4],
                prev_book_id=row[5],
                auther_id=row[6],
                status=row[7],
                published_date=row[8],
            )
        return None

    def get_all_books(self) -> List[Book]:
        query = "SELECT * FROM books"
        rows = self.db_connector.fetch_all(query)
        return [
            Book(
                id=row[0],
                title=row[1],
                imdb_id=row[2],
                description=row[3],
                finalPrice=row[4],
                prev_book_id=row[5],
                auther_id=row[6],
                status=row[7],
                published_date=row[8],
            )
            for row in rows
        ]

    def update_book(self, book_id: int, book: Book) -> bool:
        query = """
            UPDATE books SET
                title = ?,
                imdb_id = ?,
                description = ?,
                finalPrice = ?,
                prev_book_id = ?,
                auther_id = ?,
                status = ?,
                published_date = ?
            WHERE id = ?
        """
        values = (
            book.title,
            book.imdb_id,
            book.description,
            book.finalPrice,
            book.prev_book_id,
            book.auther_id,
            book.status,
            book.published_date.isoformat() if book.published_date else None,
            book_id,
        )
        with self.db_connector as cursor:
            cursor.execute(query, values)
            return cursor.rowcount > 0

    def delete_book(self, book_id: int) -> bool:
        query = "DELETE FROM books WHERE id = ?"
        values = (book_id,)
        with self.db_connector as cursor:
            cursor.execute(query, values)
            return cursor.rowcount > 0
