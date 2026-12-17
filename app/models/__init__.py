"""
MODELS: plain data classes that describe the library's records.
They hold data only; they do not know how they are stored.
"""
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional


@dataclass
class Book:
    title: str
    author: str
    isbn: str
    category: str = "General"
    published_year: Optional[int] = None
    total_copies: int = 1
    available_copies: int = 1
    id: Optional[int] = None
    created_at: Optional[datetime] = None


@dataclass
class Member:
    full_name: str
    email: str
    phone: str = ""
    member_type: str = "Student"
    id: Optional[int] = None
    created_at: Optional[datetime] = None


@dataclass
class Loan:
    book_id: int
    member_id: int
    borrow_date: date
    due_date: date
    return_date: Optional[date] = None
    id: Optional[int] = None
    # Filled in by joins, for display only
    book_title: str = field(default="", compare=False)
    member_name: str = field(default="", compare=False)

    @property
    def is_returned(self) -> bool:
        return self.return_date is not None

    @property
    def is_overdue(self) -> bool:
        return not self.is_returned and self.due_date < date.today()
