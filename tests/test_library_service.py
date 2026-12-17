"""
Unit tests for the business rules.

Thanks to the Repository Pattern, these tests plug IN-MEMORY repositories
into LibraryService. No database or Docker container is needed.

Run with:  python -m pytest -v
"""
from datetime import date, timedelta

import pytest

from app.models import Book, Member
from app.repositories.memory_repositories import (
    InMemoryBookRepository,
    InMemoryLoanRepository,
    InMemoryMemberRepository,
)
from app.services.library_service import LibraryError, LibraryService


@pytest.fixture
def service():
    svc = LibraryService(
        book_repo=InMemoryBookRepository(),
        member_repo=InMemoryMemberRepository(),
        loan_repo=InMemoryLoanRepository(),
        loan_days=14,
        max_active_loans=2,
    )
    svc.save_book(Book(title="Clean Code", author="Robert C. Martin", isbn="111", total_copies=1), is_new=True)
    svc.save_book(Book(title="Design Patterns", author="Gamma", isbn="222", total_copies=3), is_new=True)
    svc.save_book(Book(title="Docker Deep Dive", author="Poulton", isbn="333", total_copies=2), is_new=True)
    svc.members.add(Member(full_name="Maria Santos", email="maria@x.ph"))
    return svc


def test_borrow_reduces_available_copies_and_sets_due_date(service):
    today = date(2026, 12, 1)
    loan = service.borrow_book(book_id=2, member_id=1, today=today)
    assert service.books.get_by_id(2).available_copies == 2
    assert loan.due_date == today + timedelta(days=14)


def test_cannot_borrow_when_no_copies_left(service):
    service.borrow_book(1, 1)
    with pytest.raises(LibraryError, match="No copies"):
        service.borrow_book(1, 1)


def test_member_borrow_limit_is_enforced(service):
    service.borrow_book(2, 1)
    service.borrow_book(3, 1)
    with pytest.raises(LibraryError, match="maximum"):
        service.borrow_book(2, 1)


def test_return_restores_copy(service):
    loan = service.borrow_book(1, 1)
    service.return_book(loan.id)
    assert service.books.get_by_id(1).available_copies == 1
    with pytest.raises(LibraryError, match="already been returned"):
        service.return_book(loan.id)


def test_cannot_delete_borrowed_book_or_member(service):
    service.borrow_book(1, 1)
    with pytest.raises(LibraryError):
        service.delete_book(1)
    with pytest.raises(LibraryError):
        service.delete_member(1)


def test_overdue_is_counted_on_dashboard(service):
    service.borrow_book(2, 1, today=date.today() - timedelta(days=30))
    stats = service.dashboard_stats()
    assert stats["active_loans"] == 1
    assert stats["overdue_loans"] == 1
