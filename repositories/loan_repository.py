from .base_repository import BaseRepository

SELECT_LOANS = """
    SELECT l.*, b.title, m.name
    FROM loans l
    JOIN books b ON b.id = l.book_id
    JOIN members m ON m.id = l.member_id
"""


class LoanRepository(BaseRepository):
    """All SQL for the loans table (borrowing and returning) is here."""

    def get_all(self):
        return self.conn.execute(
            SELECT_LOANS + " ORDER BY l.return_date IS NOT NULL, l.due_date, l.id"
        ).fetchall()

    def get_active(self):
        return self.conn.execute(
            SELECT_LOANS + " WHERE l.return_date IS NULL ORDER BY l.due_date, l.id"
        ).fetchall()

    def get_by_id(self, id):
        return self.conn.execute(SELECT_LOANS + " WHERE l.id = %s", (id,)).fetchone()

    def find_active(self, book_id, member_id):
        return self.conn.execute(
            SELECT_LOANS
            + " WHERE l.book_id = %s AND l.member_id = %s AND l.return_date IS NULL",
            (book_id, member_id),
        ).fetchone()

    def add(self, data):
        self.conn.execute(
            """INSERT INTO loans (book_id, member_id, borrow_date, due_date)
               VALUES (%s, %s, %s, %s)""",
            (data["book_id"], data["member_id"], data["borrow_date"], data["due_date"]),
        )

    def update(self, id, data):
        self.conn.execute(
            "UPDATE loans SET return_date = %s, fine = %s WHERE id = %s",
            (data["return_date"], data["fine"], id),
        )

    def delete(self, id):
        self.conn.execute("DELETE FROM loans WHERE id = %s", (id,))
