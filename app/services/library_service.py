"""
SERVICE LAYER: the library's business rules.

The service RECEIVES its repositories through the constructor
(dependency injection). It works with ANY object that follows the
repository contract, so it never knows whether it is talking to
PostgreSQL or to the in-memory repositories used in the tests.
"""
from datetime import date, timedelta


class LibraryError(Exception):
    """A business rule was broken (shown to the user as a flash message)."""


class LibraryService:
    def __init__(self, book_repo, member_repo, loan_repo, loan_days=14, max_active_loans=3):
        self.books = book_repo
        self.members = member_repo
        self.loans = loan_repo
        self.loan_days = loan_days
        self.max_active_loans = max_active_loans

    # ---------- Borrowing ----------
    def borrow_book(self, book_id: int, member_id: int, today: date = None):
        from app.models import Loan

        today = today or date.today()
        book = self.books.get_by_id(book_id)
        member = self.members.get_by_id(member_id)

        if book is None:
            raise LibraryError("Book not found.")
        if member is None:
            raise LibraryError("Member not found.")
        if book.available_copies < 1:
            raise LibraryError(f'No copies of "{book.title}" are available right now.')
        if self.loans.count_active_for_member(member_id) >= self.max_active_loans:
            raise LibraryError(
                f"{member.full_name} already has {self.max_active_loans} borrowed books "
                f"(the maximum). Return a book first."
            )

        loan = Loan(book_id=book.id, member_id=member.id, borrow_date=today,
                    due_date=today + timedelta(days=self.loan_days))
        self.loans.add(loan)

        book.available_copies -= 1
        self.books.update(book)
        return loan

    def return_book(self, loan_id: int, today: date = None):
        today = today or date.today()
        loan = self.loans.get_by_id(loan_id)
        if loan is None:
            raise LibraryError("Loan record not found.")
        if loan.return_date is not None:
            raise LibraryError("This book has already been returned.")

        loan.return_date = today
        self.loans.update(loan)

        book = self.books.get_by_id(loan.book_id)
        if book is not None:
            book.available_copies = min(book.available_copies + 1, book.total_copies)
            self.books.update(book)
        return loan

    # ---------- Safe deletes ----------
    def delete_book(self, book_id: int):
        if self.loans.count_active_for_book(book_id) > 0:
            raise LibraryError("This book is currently borrowed and cannot be deleted.")
        self.books.delete(book_id)

    def delete_member(self, member_id: int):
        if self.loans.count_active_for_member(member_id) > 0:
            raise LibraryError("This member still has borrowed books and cannot be deleted.")
        self.members.delete(member_id)

    # ---------- Book copies ----------
    def save_book(self, book, is_new: bool):
        """Keep available_copies consistent when total_copies changes."""
        if book.total_copies < 1:
            raise LibraryError("Total copies must be at least 1.")
        if is_new:
            book.available_copies = book.total_copies
            return self.books.add(book)

        borrowed = self.loans.count_active_for_book(book.id)
        if book.total_copies < borrowed:
            raise LibraryError(
                f"{borrowed} copies are currently borrowed; total copies cannot be lower than that."
            )
        book.available_copies = book.total_copies - borrowed
        return self.books.update(book)

    # ---------- Dashboard ----------
    def dashboard_stats(self):
        active = self.loans.get_active()
        return {
            "total_books": self.books.count(),
            "total_members": self.members.count(),
            "active_loans": len(active),
            "overdue_loans": sum(1 for l in active if l.is_overdue),
            "recent_active": active[:5],
        }
