"""
CONTROLLER for books. It handles HTTP requests and renders templates.
It never writes SQL; it only calls the service / repositories.
"""
import psycopg2
from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.models import Book
from app.services import LibraryError, get_library_service

bp = Blueprint("books", __name__, url_prefix="/books")


def _book_from_form(form, book_id=None) -> Book:
    year = form.get("published_year", "").strip()
    return Book(
        id=book_id,
        title=form["title"].strip(),
        author=form["author"].strip(),
        isbn=form["isbn"].strip(),
        category=form.get("category", "General").strip() or "General",
        published_year=int(year) if year else None,
        total_copies=int(form.get("total_copies") or 1),
    )


@bp.route("/")
def list_books():
    service = get_library_service()
    q = request.args.get("q", "").strip()
    books = service.books.search(q) if q else service.books.get_all()
    return render_template("books/list.html", books=books, q=q)


@bp.route("/new", methods=["GET", "POST"])
def create_book():
    if request.method == "POST":
        service = get_library_service()
        try:
            book = service.save_book(_book_from_form(request.form), is_new=True)
            flash(f'Book "{book.title}" was added.', "success")
            return redirect(url_for("books.list_books"))
        except LibraryError as e:
            flash(str(e), "error")
        except psycopg2.errors.UniqueViolation:
            service.books.conn.rollback()
            flash("A book with that ISBN already exists.", "error")
        except ValueError:
            flash("Year and copies must be numbers.", "error")
    return render_template("books/form.html", book=None)


@bp.route("/<int:book_id>/edit", methods=["GET", "POST"])
def edit_book(book_id):
    service = get_library_service()
    book = service.books.get_by_id(book_id)
    if book is None:
        flash("Book not found.", "error")
        return redirect(url_for("books.list_books"))

    if request.method == "POST":
        try:
            updated = service.save_book(_book_from_form(request.form, book_id), is_new=False)
            flash(f'Book "{updated.title}" was updated.', "success")
            return redirect(url_for("books.list_books"))
        except LibraryError as e:
            flash(str(e), "error")
        except psycopg2.errors.UniqueViolation:
            service.books.conn.rollback()
            flash("A book with that ISBN already exists.", "error")
        except ValueError:
            flash("Year and copies must be numbers.", "error")
    return render_template("books/form.html", book=book)


@bp.route("/<int:book_id>/delete", methods=["POST"])
def delete_book(book_id):
    service = get_library_service()
    try:
        service.delete_book(book_id)
        flash("Book deleted.", "success")
    except LibraryError as e:
        flash(str(e), "error")
    return redirect(url_for("books.list_books"))
