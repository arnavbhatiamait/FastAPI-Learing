from fastapi import FastAPI,Body

app=FastAPI()

BOOKS=[
    {"id":1,"title":"The Great Gatsby", "category":"Fiction", "author":"F. Scott Fitzgerald"},
    {"id":2,"title":"To Kill a Mockingbird","category":"Fiction", "author":"Harper Lee"},
    {"id":3,"title":"1984","category":"Dystopian", "author":"George Orwell"}
]


@app.get("/first_api")
async def world():
    return {"Hello":"World"}

@app.get("/books")
async def get_books():
    return BOOKS

@app.get("/books/{book_id}")
async def get_book(book_id: int):
    for book in BOOKS:
        if book["id"] == book_id:
            return book
    return {"error": "Book not found"}

@app.get("/books_by_category/")
async def read_category_by_query(category: str):
    books_to_return = []
    for book in BOOKS:
        if book.get('category').casefold() == category.casefold():
            books_to_return.append(book)
    return books_to_return

@app.get("/books/byauthor/")
async def read_author_category_by_query(book_author: str, category: str):
    books_to_return = []
    for book in BOOKS:
        if book.get('author').casefold() == book_author.casefold() and \
                book.get('category').casefold() == category.casefold():
            books_to_return.append(book)
    return books_to_return

@app.post("/books/create_book/")
async def create_book(new_book=Body()):
    BOOKS.append(new_book)
    print(BOOKS)
    return {"message": "Book created successfully", "book": new_book}


@app.put("/books/update_book/{book_id}")
async def update_book(book_id: int, updated_book=Body()):
    for i in range(len(BOOKS)):
        if BOOKS[i].get('id') == book_id:
            BOOKS[i] = updated_book
            return {"message": "Book updated successfully", "book": updated_book}
    print(BOOKS)
    return {"error": "Book not found"}

@app.delete("/books/delete_book/{book_id}")
async def delete_book(book_id: int):
    for i in range(len(BOOKS)):
        if BOOKS[i].get('id') == book_id:
            deleted_book = BOOKS.pop(i)
            return {"message": "Book deleted successfully", "book": deleted_book}
    print(BOOKS)
    return {"error": "Book not found"}


@app.get("/get_all_books_by_author/{author_name}")
async def get_all_books_by_author(author_name: str):
    books_to_return = []
    for book in BOOKS:
        if book.get('author').casefold() == author_name.casefold():
            books_to_return.append(book)
    return books_to_return

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=8000)