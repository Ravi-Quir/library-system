from .base_repository import BaseRepository

# borrowed = copies that are not yet returned
SELECT_BOOKS = """
    SELECT b.*,
           (SELECT COUNT(*) FROM loans l
            WHERE l.book_id = b.id AND l.return_date IS NULL) AS borrowed
    FROM books b
"""


class BookRepository(BaseRepository):
    """All SQL for the books table is here."""

    def get_all(self):
        return self.conn.execute(SELECT_BOOKS + " ORDER BY b.title").fetchall()

    def search(self, keyword):
        sql = SELECT_BOOKS + """
            WHERE b.title ILIKE %(k)s OR b.author ILIKE %(k)s OR b.isbn ILIKE %(k)s
            ORDER BY b.title
        """
        return self.conn.execute(sql, {"k": f"%{keyword}%"}).fetchall()

    def get_by_id(self, id):
        return self.conn.execute(SELECT_BOOKS + " WHERE b.id = %s", (id,)).fetchone()

    def get_by_isbn(self, isbn):
        return self.conn.execute(SELECT_BOOKS + " WHERE b.isbn = %s", (isbn,)).fetchone()

    def add(self, data):
        self.conn.execute(
            "INSERT INTO books (isbn, title, author, copies) VALUES (%s, %s, %s, %s)",
            (data["isbn"], data["title"], data["author"], data["copies"]),
        )

    def update(self, id, data):
        self.conn.execute(
            "UPDATE books SET isbn = %s, title = %s, author = %s, copies = %s WHERE id = %s",
            (data["isbn"], data["title"], data["author"], data["copies"], id),
        )

    def delete(self, id):
        self.conn.execute("DELETE FROM books WHERE id = %s", (id,))
