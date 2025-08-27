from db.db_connector import DBConnector
from models.book_authors import BookAuthor


class BookAuthorRepository:
    def __init__(self):
        self.db_connector = DBConnector()

    def add_book_author(self, book_author: BookAuthor) -> BookAuthor:
        query = "INSERT INTO book_authors (book_id, user_id) VALUES (?, ?)"
        values = (book_author.book_id, book_author.user_id)
        self.db_connector.execute_query(query, values)
        return book_author

    def get_authors_of_book(self, book_id: int) -> list[int]:
        query = "SELECT user_id FROM book_authors WHERE book_id = ?"
        values = (book_id,)
        result = self.db_connector.fetch_all(query, values)
        return [row[0] for row in result]

    def get_books_of_author(self, user_id: int) -> list[int]:
        query = "SELECT book_id FROM book_authors WHERE user_id = ?"
        values = (user_id,)
        result = self.db_connector.fetch_all(query, values)
        return [row[0] for row in result]

    def remove_book_author(self, book_id: int, user_id: int):
        query = "DELETE FROM book_authors WHERE book_id = ? AND user_id = ?"
        values = (book_id, user_id)
        self.db_connector.execute_query(query, values)
