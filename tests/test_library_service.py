"""
Tests for the library rules using fake repositories.

The service does not know if the data is from PostgreSQL or from a
Python dictionary, so we can test it without running a database.

Run:  docker compose exec web python -m unittest -v
"""
import unittest
from datetime import date, timedelta

from repositories.base_repository import BaseRepository
from services.library_service import LibraryError, LibraryService


class FakeRepository(BaseRepository):
    """Same methods as the real repository, but it only saves in a dictionary."""

    def __init__(self):
        self.rows = {}

    def get_all(self):
        return list(self.rows.values())

    def get_by_id(self, id):
        return self.rows.get(id)

    def get_by_isbn(self, isbn):
        return next((r for r in self.rows.values() if r["isbn"] == isbn), None)

    def find_active(self, book_id, member_id):
        for r in self.rows.values():
            if r["book_id"] == book_id and r["member_id"] == member_id and not r["return_date"]:
                return r

    def add(self, data):
        id = len(self.rows) + 1
        self.rows[id] = {"id": id, "borrowed": 0, "return_date": None, "fine": 0, **data}

    def update(self, id, data):
        self.rows[id].update(data)

    def delete(self, id):
        del self.rows[id]


class LibraryServiceTest(unittest.TestCase):
    def setUp(self):
        self.books = FakeRepository()
        self.members = FakeRepository()
        self.loans = FakeRepository()
        self.service = LibraryService(self.books, self.members, self.loans)
        self.books.add({"isbn": "111", "title": "Sample Book", "author": "Author", "copies": 1})
        self.members.add({"student_no": "S-1", "name": "Student", "course": "BSIT"})

    def test_borrow_sets_due_date(self):
        self.service.borrow(1, 1)
        self.assertEqual(self.loans.get_by_id(1)["due_date"], date.today() + timedelta(days=7))

    def test_cannot_borrow_without_available_copy(self):
        self.books.update(1, {"borrowed": 1})
        with self.assertRaises(LibraryError):
            self.service.borrow(1, 1)

    def test_cannot_borrow_more_than_the_limit(self):
        self.members.update(1, {"borrowed": 3})
        with self.assertRaises(LibraryError):
            self.service.borrow(1, 1)

    def test_cannot_borrow_same_book_twice(self):
        self.books.update(1, {"copies": 5})
        self.service.borrow(1, 1)
        with self.assertRaises(LibraryError):
            self.service.borrow(1, 1)

    def test_late_return_has_fine(self):
        self.service.borrow(1, 1)
        self.loans.update(1, {"due_date": date.today() - timedelta(days=4)})
        self.assertEqual(self.service.return_book(1), 20)

    def test_cannot_delete_borrowed_book(self):
        self.books.update(1, {"borrowed": 1})
        with self.assertRaises(LibraryError):
            self.service.delete_book(1)

    def test_duplicate_isbn_is_not_allowed(self):
        with self.assertRaises(LibraryError):
            self.service.save_book(
                {"isbn": "111", "title": "Other", "author": "Other", "copies": "2"}
            )


if __name__ == "__main__":
    unittest.main()
