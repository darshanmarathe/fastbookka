from typing import List, Optional
from models.chapters import Chapter, ContentType, ChapterStatus
from db.db_connector import DBConnector


class ChapterRepository:
    def __init__(self):
        self.db_connector = DBConnector()

    def add_chapter(self, chapter: Chapter) -> Chapter:
        query = """
            INSERT INTO chapters (
                book_id, chapter_title, content, content_type, chapter_price, publishDate, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        values = (
            chapter.book_id,
            chapter.chapter_title,
            chapter.content,
            chapter.content_type.value,
            chapter.chapter_price,
            chapter.publishDate.isoformat() if chapter.publishDate else None,
            chapter.status.value,
        )
        with self.db_connector as cursor:
            cursor.execute(query, values)
            chapter.id = cursor.lastrowid
        return chapter

    def get_chapter(self, chapter_id: int) -> Optional[Chapter]:
        query = "SELECT * FROM chapters WHERE id = ?"
        values = (chapter_id,)
        row = self.db_connector.fetch_one(query, values)
        if row:
            return Chapter(
                id=row[0],
                book_id=row[1],
                chapter_title=row[2],
                content=row[3],
                content_type=ContentType(row[4]),
                chapter_price=row[5],
                publishDate=row[6],
                status=ChapterStatus(row[7]),
            )
        return None

    def get_chapters_by_book(self, book_id: int) -> List[Chapter]:
        query = "SELECT * FROM chapters WHERE book_id = ?"
        values = (book_id,)
        rows = self.db_connector.fetch_all(query, values)
        return [
            Chapter(
                id=row[0],
                book_id=row[1],
                chapter_title=row[2],
                content=row[3],
                content_type=ContentType(row[4]),
                chapter_price=row[5],
                publishDate=row[6],
                status=ChapterStatus(row[7]),
            )
            for row in rows
        ]

    def get_chapters_by_book_published(self, book_id: int) -> List[Chapter]:
        query = "SELECT * FROM chapters WHERE book_id = ? AND status = ?"
        values = (book_id, ChapterStatus.Published.value)
        rows = self.db_connector.fetch_all(query, values)
        return [
            Chapter(
                id=row[0],
                book_id=row[1],
                chapter_title=row[2],
                content=row[3],
                content_type=ContentType(row[4]),
                chapter_price=row[5],
                publishDate=row[6],
                status=ChapterStatus(row[7]),
            )
            for row in rows
        ]

    def update_chapter(self, chapter_id: int, chapter: Chapter) -> bool:
        query = """
            UPDATE chapters SET
                book_id = ?,
                chapter_title = ?,
                content = ?,
                content_type = ?,
                chapter_price = ?,
                publishDate = ?,
                status = ?
            WHERE id = ?
        """
        values = (
            chapter.book_id,
            chapter.chapter_title,
            chapter.content,
            chapter.content_type.value,
            chapter.chapter_price,
            chapter.publishDate.isoformat() if chapter.publishDate else None,
            chapter.status.value,
            chapter_id,
        )
        with self.db_connector as cursor:
            cursor.execute(query, values)
            return cursor.rowcount > 0

    def delete_chapter(self, chapter_id: int) -> bool:
        query = "DELETE FROM chapters WHERE id = ?"
        values = (chapter_id,)
        with self.db_connector as cursor:
            cursor.execute(query, values)
            return cursor.rowcount > 0
