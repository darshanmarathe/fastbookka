from pydantic import BaseModel


class BookAuthor(BaseModel):
    book_id: int
    user_id: int
