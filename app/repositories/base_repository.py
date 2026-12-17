"""
REPOSITORY PATTERN: the abstract contract.

A repository acts like an in-memory collection of objects. The rest of
the application asks it to "get all books" or "add a member" and never
needs to know HOW or WHERE the data is stored (PostgreSQL, a file,
memory, an API, ...).

Every concrete repository must implement these five operations.
"""
from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):

    @abstractmethod
    def get_all(self) -> List[T]:
        """Return every record."""

    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[T]:
        """Return one record, or None if it does not exist."""

    @abstractmethod
    def add(self, entity: T) -> T:
        """Insert a new record and return it with its new id."""

    @abstractmethod
    def update(self, entity: T) -> T:
        """Save changes to an existing record."""

    @abstractmethod
    def delete(self, entity_id: int) -> None:
        """Remove a record."""
