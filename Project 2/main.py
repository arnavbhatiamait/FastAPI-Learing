from fastapi import FastAPI,Path, Query, HTTPException, Body
from typing import Optional
from pydantic import BaseModel, Field
from starlette import status

app = FastAPI()


class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int

    def __init__(self, id, title, author, description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date




class BookRequest(BaseModel):
    id: Optional[int] = Field(description='ID is not needed on create', default=None)
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    rating: int = Field(gt=0, lt=6)
    published_date: int = Field(gt=1999, lt=2031)
    model_config={
        "json_schema_extra": {
            "example": {
                "title": "A new book",
                "author": "codingwithroby",
                "description": "A new description of a book",
                "rating": 5,
                'published_date': 2029
            }
        }
    }

BOOKS=[
    Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book!', 5, 2030),
    Book(2, 'Be Fast with FastAPI', 'codingwithroby', 'A great book!', 5, 2029),
    Book(3, 'Master Endpoints', 'codingwithroby', 'A awesome    book!', 5, 2028),
    Book(4, 'HP1', 'Author 1', 'Book Description', 2, 2027),
    Book(5, 'HP2', 'Author 2', 'Book Description', 3, 2026),
    Book(6, 'HP3', 'Author 3', 'Book Description', 1, 2025)

]

@app.get("/books",status_code=status.HTTP_200_OK)
async def read_all_books():
    return {"books": BOOKS}

@app.get("/books/{book_id}", status_code=status.HTTP_200_OK)
async def read_book(book_id:int = Path(gt=0)):
    for book in BOOKS:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

@app.get("/books/", status_code=status.HTTP_200_OK)
async def read_book_by_rating(book_rating:int = Query(gt=0, lt=6)):
    books_with_rating = []
    for book in BOOKS:
        if book.rating == book_rating:
            books_with_rating.append(book)
    return {"books": books_with_rating}

@app.get("/books/publish/",status_code=status.HTTP_200_OK)
async def read_book_by_publish_date(published_date:int = Query(gt=1999, lt=2031)):
    books_with_publish_date = []
    for book in BOOKS:
        if book.published_date == published_date:
            books_with_publish_date.append(book)
    return {"books": books_with_publish_date}

@app.post("/create-book", status_code=status.HTTP_201_CREATED)
async def create_book(book_request: BookRequest ):
    new_book = Book(
        **book_request.model_dump()    )
    BOOKS.append(new_book)
    return {"message": "Book created successfully", "book": new_book, "books": BOOKS}

@app.put("/update-book/",status_code=status.HTTP_204_NO_CONTENT)
async def update_book(book:BookRequest):
    book_changed=False
    for i in range(len(BOOKS)):     
         if BOOKS[i].id == book.id:
            BOOKS[i] = Book(**book.model_dump())
            book_changed = True
            return {"message": "Book updated successfully", "book": book, "books": BOOKS}

    if not book_changed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    
@app.delete("/delete-book", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int = Query(gt=0)):
    book_deleted = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            del BOOKS[i]
            book_deleted = True
            return {"message": "Book deleted successfully", "books": BOOKS}
    if not book_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")


@app.patch("/update-book-partially/", status_code=status.HTTP_204_NO_CONTENT)
async def update_book_partially(book_id: int = Query(gt=0), title: Optional[str] = None, author: Optional[str] = None, description: Optional[str] = None, rating: Optional[int] = Query(None, gt=0, lt=6), published_date: Optional[int] = Query(None, gt=1999, lt=2031)):
    book_updated = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            if title is not None:
                BOOKS[i].title = title
            if author is not None:
                BOOKS[i].author = author
            if description is not None:
                BOOKS[i].description = description
            if rating is not None:
                BOOKS[i].rating = rating
            if published_date is not None:
                BOOKS[i].published_date = published_date
            book_updated = True
            return {"message": "Book updated successfully", "book": BOOKS[i], "books": BOOKS}
    if not book_updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")