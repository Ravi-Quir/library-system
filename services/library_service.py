from datetime import date, timedelta


class LibraryError(Exception):
    """Raised when a library rule is broken. The message is shown to the user."""


class LibraryService:
    """Rules of the library. There is no SQL here, it only uses the repositories."""

    def __init__(self, books, members, loans, loan_days=7, max_books=3, fine_per_day=5):
        self.books = books
        self.members = members
        self.loans = loans
        self.loan_days = loan_days
        self.max_books = max_books
        self.fine_per_day = fine_per_day

    # ---------- books ----------

    def save_book(self, form, id=None):
        data = self._clean(form, ["isbn", "title", "author"])
        try:
            data["copies"] = int(form.get("copies", ""))
        except ValueError:
            raise LibraryError("Copies must be a number.")
        if not 1 <= data["copies"] <= 1000:
            raise LibraryError("Copies must be from 1 to 1000.")

        same = self.books.get_by_isbn(data["isbn"])
        if same and same["id"] != id:
            raise LibraryError("That ISBN is already used by another book.")

        if id is None:
            self.books.add(data)
        else:
            if data["copies"] < self.books.get_by_id(id)["borrowed"]:
                raise LibraryError("Copies cannot be lower than the number borrowed.")
            self.books.update(id, data)

    def delete_book(self, id):
        if self.books.get_by_id(id)["borrowed"] > 0:
            raise LibraryError("This book is still borrowed, so it cannot be deleted.")
        self.books.delete(id)

    # ---------- members ----------

    def save_member(self, form, id=None):
        data = self._clean(form, ["student_no", "name", "course"])
        same = self.members.get_by_student_no(data["student_no"])
        if same and same["id"] != id:
            raise LibraryError("That student number is already registered.")
        if id is None:
            self.members.add(data)
        else:
            self.members.update(id, data)

    def delete_member(self, id):
        if self.members.get_by_id(id)["borrowed"] > 0:
            raise LibraryError("This member still has borrowed books.")
        self.members.delete(id)

    # ---------- borrowing and returning ----------

    def borrow(self, book_id, member_id):
        book = self.books.get_by_id(book_id)
        member = self.members.get_by_id(member_id)
        if not book or not member:
            raise LibraryError("Please select a book and a member.")
        if book["borrowed"] >= book["copies"]:
            raise LibraryError("No available copy of this book.")
        if member["borrowed"] >= self.max_books:
            raise LibraryError(f"A member can only borrow {self.max_books} books at a time.")
        if self.loans.find_active(book_id, member_id):
            raise LibraryError("This member already borrowed this book.")

        today = date.today()
        self.loans.add({
            "book_id": book_id,
            "member_id": member_id,
            "borrow_date": today,
            "due_date": today + timedelta(days=self.loan_days),
        })

    def return_book(self, loan_id):
        loan = self.loans.get_by_id(loan_id)
        if not loan or loan["return_date"]:
            raise LibraryError("This loan was already returned.")
        fine = self.compute_fine(loan)
        self.loans.update(loan_id, {"return_date": date.today(), "fine": fine})
        return fine

    def compute_fine(self, loan):
        if loan["return_date"]:
            return loan["fine"]
        days_late = (date.today() - loan["due_date"]).days
        return max(days_late, 0) * self.fine_per_day

    def _clean(self, form, fields):
        data = {}
        for field in fields:
            data[field] = form.get(field, "").strip()
            if not data[field]:
                raise LibraryError("Please fill in all the fields.")
        return data
