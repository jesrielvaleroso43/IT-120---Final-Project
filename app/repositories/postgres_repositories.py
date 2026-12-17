"""
REPOSITORY PATTERN: concrete PostgreSQL implementations.

ALL the SQL in this application lives in this one file. If the database
changes (for example, to MySQL), only this file needs to be rewritten;
the controllers, the service and the templates stay the same.
"""
from typing import List, Optional

from app.models import Book, Loan, Member
from app.repositories.base_repository import BaseRepository


class PostgresBookRepository(BaseRepository[Book]):
    def __init__(self, conn):
        self.conn = conn

    @staticmethod
    def _to_book(row) -> Book:
        return Book(**row)

    def get_all(self) -> List[Book]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM books ORDER BY title")
            return [self._to_book(r) for r in cur.fetchall()]

    def search(self, keyword: str) -> List[Book]:
        """Extra query specific to books: search by title, author, ISBN or category."""
        like = f"%{keyword}%"
        with self.conn.cursor() as cur:
            cur.execute(
                """SELECT * FROM books
                   WHERE title ILIKE %s OR author ILIKE %s OR isbn ILIKE %s OR category ILIKE %s
                   ORDER BY title""",
                (like, like, like, like),
            )
            return [self._to_book(r) for r in cur.fetchall()]

    def get_by_id(self, entity_id: int) -> Optional[Book]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM books WHERE id = %s", (entity_id,))
            row = cur.fetchone()
            return self._to_book(row) if row else None

    def add(self, book: Book) -> Book:
        with self.conn.cursor() as cur:
            cur.execute(
                """INSERT INTO books (title, author, isbn, category, published_year,
                                      total_copies, available_copies)
                   VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id, created_at""",
                (book.title, book.author, book.isbn, book.category, book.published_year,
                 book.total_copies, book.available_copies),
            )
            row = cur.fetchone()
        self.conn.commit()
        book.id, book.created_at = row["id"], row["created_at"]
        return book

    def update(self, book: Book) -> Book:
        with self.conn.cursor() as cur:
            cur.execute(
                """UPDATE books SET title=%s, author=%s, isbn=%s, category=%s,
                          published_year=%s, total_copies=%s, available_copies=%s
                   WHERE id=%s""",
                (book.title, book.author, book.isbn, book.category, book.published_year,
                 book.total_copies, book.available_copies, book.id),
            )
        self.conn.commit()
        return book

    def delete(self, entity_id: int) -> None:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM books WHERE id = %s", (entity_id,))
        self.conn.commit()

    def count(self) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM books")
            return cur.fetchone()["n"]


class PostgresMemberRepository(BaseRepository[Member]):
    def __init__(self, conn):
        self.conn = conn

    def get_all(self) -> List[Member]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM members ORDER BY full_name")
            return [Member(**r) for r in cur.fetchall()]

    def get_by_id(self, entity_id: int) -> Optional[Member]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM members WHERE id = %s", (entity_id,))
            row = cur.fetchone()
            return Member(**row) if row else None

    def add(self, member: Member) -> Member:
        with self.conn.cursor() as cur:
            cur.execute(
                """INSERT INTO members (full_name, email, phone, member_type)
                   VALUES (%s, %s, %s, %s) RETURNING id, created_at""",
                (member.full_name, member.email, member.phone, member.member_type),
            )
            row = cur.fetchone()
        self.conn.commit()
        member.id, member.created_at = row["id"], row["created_at"]
        return member

    def update(self, member: Member) -> Member:
        with self.conn.cursor() as cur:
            cur.execute(
                """UPDATE members SET full_name=%s, email=%s, phone=%s, member_type=%s
                   WHERE id=%s""",
                (member.full_name, member.email, member.phone, member.member_type, member.id),
            )
        self.conn.commit()
        return member

    def delete(self, entity_id: int) -> None:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM members WHERE id = %s", (entity_id,))
        self.conn.commit()

    def count(self) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM members")
            return cur.fetchone()["n"]


class PostgresLoanRepository(BaseRepository[Loan]):
    _SELECT = """SELECT l.*, b.title AS book_title, m.full_name AS member_name
                 FROM loans l
                 JOIN books b ON b.id = l.book_id
                 JOIN members m ON m.id = l.member_id"""

    def __init__(self, conn):
        self.conn = conn

    def get_all(self) -> List[Loan]:
        with self.conn.cursor() as cur:
            cur.execute(self._SELECT + " ORDER BY l.return_date IS NOT NULL, l.due_date")
            return [Loan(**r) for r in cur.fetchall()]

    def get_by_id(self, entity_id: int) -> Optional[Loan]:
        with self.conn.cursor() as cur:
            cur.execute(self._SELECT + " WHERE l.id = %s", (entity_id,))
            row = cur.fetchone()
            return Loan(**row) if row else None

    def get_active(self) -> List[Loan]:
        with self.conn.cursor() as cur:
            cur.execute(self._SELECT + " WHERE l.return_date IS NULL ORDER BY l.due_date")
            return [Loan(**r) for r in cur.fetchall()]

    def count_active_for_member(self, member_id: int) -> int:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS n FROM loans WHERE member_id = %s AND return_date IS NULL",
                (member_id,),
            )
            return cur.fetchone()["n"]

    def count_active_for_book(self, book_id: int) -> int:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS n FROM loans WHERE book_id = %s AND return_date IS NULL",
                (book_id,),
            )
            return cur.fetchone()["n"]

    def add(self, loan: Loan) -> Loan:
        with self.conn.cursor() as cur:
            cur.execute(
                """INSERT INTO loans (book_id, member_id, borrow_date, due_date)
                   VALUES (%s, %s, %s, %s) RETURNING id""",
                (loan.book_id, loan.member_id, loan.borrow_date, loan.due_date),
            )
            loan.id = cur.fetchone()["id"]
        self.conn.commit()
        return loan

    def update(self, loan: Loan) -> Loan:
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE loans SET due_date=%s, return_date=%s WHERE id=%s",
                (loan.due_date, loan.return_date, loan.id),
            )
        self.conn.commit()
        return loan

    def delete(self, entity_id: int) -> None:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM loans WHERE id = %s", (entity_id,))
        self.conn.commit()
