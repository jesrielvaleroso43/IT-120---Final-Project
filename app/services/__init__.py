from flask import current_app

from app.db import get_connection
from app.repositories import (
    PostgresBookRepository,
    PostgresLoanRepository,
    PostgresMemberRepository,
)
from app.services.library_service import LibraryError, LibraryService


def get_library_service() -> LibraryService:
    """
    The ONE place where concrete repositories are chosen and plugged in.
    To switch storage, change only these three lines.
    """
    conn = get_connection()
    return LibraryService(
        book_repo=PostgresBookRepository(conn),
        member_repo=PostgresMemberRepository(conn),
        loan_repo=PostgresLoanRepository(conn),
        loan_days=current_app.config["LOAN_DAYS"],
        max_active_loans=current_app.config["MAX_ACTIVE_LOANS"],
    )


__all__ = ["LibraryService", "LibraryError", "get_library_service"]
