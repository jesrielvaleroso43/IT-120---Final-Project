"""CONTROLLER for library members."""
import psycopg2
from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.models import Member
from app.services import LibraryError, get_library_service

bp = Blueprint("members", __name__, url_prefix="/members")


def _member_from_form(form, member_id=None) -> Member:
    return Member(
        id=member_id,
        full_name=form["full_name"].strip(),
        email=form["email"].strip(),
        phone=form.get("phone", "").strip(),
        member_type=form.get("member_type", "Student"),
    )


@bp.route("/")
def list_members():
    service = get_library_service()
    return render_template("members/list.html", members=service.members.get_all())


@bp.route("/new", methods=["GET", "POST"])
def create_member():
    if request.method == "POST":
        service = get_library_service()
        try:
            member = service.members.add(_member_from_form(request.form))
            flash(f"Member {member.full_name} was registered.", "success")
            return redirect(url_for("members.list_members"))
        except psycopg2.errors.UniqueViolation:
            service.members.conn.rollback()
            flash("A member with that email already exists.", "error")
    return render_template("members/form.html", member=None)


@bp.route("/<int:member_id>/edit", methods=["GET", "POST"])
def edit_member(member_id):
    service = get_library_service()
    member = service.members.get_by_id(member_id)
    if member is None:
        flash("Member not found.", "error")
        return redirect(url_for("members.list_members"))

    if request.method == "POST":
        try:
            updated = service.members.update(_member_from_form(request.form, member_id))
            flash(f"Member {updated.full_name} was updated.", "success")
            return redirect(url_for("members.list_members"))
        except psycopg2.errors.UniqueViolation:
            service.members.conn.rollback()
            flash("A member with that email already exists.", "error")
    return render_template("members/form.html", member=member)


@bp.route("/<int:member_id>/delete", methods=["POST"])
def delete_member(member_id):
    service = get_library_service()
    try:
        service.delete_member(member_id)
        flash("Member deleted.", "success")
    except LibraryError as e:
        flash(str(e), "error")
    return redirect(url_for("members.list_members"))
