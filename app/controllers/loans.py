"""CONTROLLER for borrowing and returning books."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.services import LibraryError, get_library_service

bp = Blueprint("loans", __name__, url_prefix="/loans")


@bp.route("/")
def list_loans():
    service = get_library_service()
    show = request.args.get("show", "active")
    loans = service.loans.get_all() if show == "all" else service.loans.get_active()
    return render_template("loans/list.html", loans=loans, show=show)


@bp.route("/borrow", methods=["GET", "POST"])
def borrow():
    service = get_library_service()
    if request.method == "POST":
        try:
            service.borrow_book(int(request.form["book_id"]), int(request.form["member_id"]))
            flash("Book borrowed successfully.", "success")
            return redirect(url_for("loans.list_loans"))
        except LibraryError as e:
            flash(str(e), "error")

    available_books = [b for b in service.books.get_all() if b.available_copies > 0]
    return render_template(
        "loans/borrow.html",
        books=available_books,
        members=service.members.get_all(),
        loan_days=service.loan_days,
        selected_book=request.args.get("book_id", type=int),
    )


@bp.route("/<int:loan_id>/return", methods=["POST"])
def return_book(loan_id):
    service = get_library_service()
    try:
        loan = service.return_book(loan_id)
        flash(f'"{loan.book_title}" was returned.', "success")
    except LibraryError as e:
        flash(str(e), "error")
    return redirect(url_for("loans.list_loans"))
