"""
REPOSITORY PATTERN: in-memory implementations.

These classes follow the SAME contract as the PostgreSQL repositories but
keep data in Python lists. They are used by the automated tests, so the
business rules can be tested without a database. This is one of the main
benefits of the Repository Pattern: storage can be swapped freely.
"""
from typing import List, Optional

from app.models import Book, Loan, Member
from app.repositories.base_repository import BaseRepository


class _InMemoryRepository(BaseRepository):
    def __init__(self):
        self._items = {}
        self._next_id = 1

    def get_all(self) -> List:
        return list(self._items.values())

    def get_by_id(self, entity_id: int) -> Optional[object]:
        return self._items.get(entity_id)

    def add(self, entity):
        entity.id = self._next_id
        self._items[entity.id] = entity
        self._next_id += 1
        return entity

    def update(self, entity):
        self._items[entity.id] = entity
        return entity

    def delete(self, entity_id: int) -> None:
        self._items.pop(entity_id, None)

    def count(self) -> int:
        return len(self._items)


class InMemoryBookRepository(_InMemoryRepository):
    def search(self, keyword: str) -> List[Book]:
        k = keyword.lower()
        return [b for b in self._items.values()
                if k in b.title.lower() or k in b.author.lower() or k in b.isbn.lower()]


class InMemoryMemberRepository(_InMemoryRepository):
    pass


class InMemoryLoanRepository(_InMemoryRepository):
    def get_active(self) -> List[Loan]:
        return [l for l in self._items.values() if l.return_date is None]

    def count_active_for_member(self, member_id: int) -> int:
        return sum(1 for l in self.get_active() if l.member_id == member_id)

    def count_active_for_book(self, book_id: int) -> int:
        return sum(1 for l in self.get_active() if l.book_id == book_id)
