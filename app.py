import os
from datetime import date

import psycopg
from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

from database import connect
from repositories import BookRepository, LoanRepository, MemberRepository
from services.library_service import LibraryError, LibraryService

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]


def get_service():
    """Create the repositories and give them to the service (once per request)."""
    if "service" not in g:
        g.conn = connect()
        g.service = LibraryService(
            BookRepository(g.conn),
            MemberRepository(g.conn),
            LoanRepository(g.conn),
            loan_days=int(os.environ.get("LOAN_DAYS", 7)),
            max_books=int(os.environ.get("MAX_BOOKS", 3)),
            fine_per_day=int(os.environ.get("FINE_PER_DAY", 5)),
        )
    return g.service


@app.teardown_appcontext
def close_connection(error):
    conn = g.pop("conn", None)
    if conn:
        conn.close()


def save(action, message):
    """Run an action, commit if it is okay, and show the error if it is not."""
    try:
        action()
        g.conn.commit()
        flash(message, "success")
        return True
    except LibraryError as error:
        g.conn.rollback()
        flash(str(error), "error")
        return False


def add_status(loans):
    """Add the fine and the status that will be shown in the table."""
    for loan in loans:
        loan["fine"] = get_service().compute_fine(loan)
        if loan["return_date"]:
            loan["status"] = "Returned"
        elif loan["due_date"] < date.today():
            loan["status"] = "Overdue"
        else:
            loan["status"] = "Borrowed"
    return loans


# ---------- dashboard ----------

@app.get("/")
def dashboard():
    service = get_service()
    active = add_status(service.loans.get_active())
    return render_template(
        "dashboard.html",
        total_books=len(service.books.get_all()),
        total_members=len(service.members.get_all()),
        total_borrowed=len(active),
        total_overdue=len([loan for loan in active if loan["status"] == "Overdue"]),
        loans=active,
    )


# ---------- books ----------

@app.get("/books")
def books():
    keyword = request.args.get("q", "").strip()
    repo = get_service().books
    result = repo.search(keyword) if keyword else repo.get_all()
    return render_template("books.html", books=result, keyword=keyword)


@app.route("/books/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        service = get_service()
        if save(lambda: service.save_book(request.form), "Book added."):
            return redirect(url_for("books"))
    return render_template("book_form.html", book=request.form, heading="Add Book")


@app.route("/books/<int:id>/edit", methods=["GET", "POST"])
def edit_book(id):
    service = get_service()
    book = service.books.get_by_id(id) or abort(404)
    if request.method == "POST":
        if save(lambda: service.save_book(request.form, id), "Book updated."):
            return redirect(url_for("books"))
        book = request.form
    return render_template("book_form.html", book=book, heading="Edit Book")


@app.post("/books/<int:id>/delete")
def delete_book(id):
    service = get_service()
    service.books.get_by_id(id) or abort(404)
    save(lambda: service.delete_book(id), "Book deleted.")
    return redirect(url_for("books"))


# ---------- members ----------

@app.get("/members")
def members():
    return render_template("members.html", members=get_service().members.get_all())


@app.route("/members/add", methods=["GET", "POST"])
def add_member():
    if request.method == "POST":
        service = get_service()
        if save(lambda: service.save_member(request.form), "Member added."):
            return redirect(url_for("members"))
    return render_template("member_form.html", member=request.form, heading="Add Member")


@app.route("/members/<int:id>/edit", methods=["GET", "POST"])
def edit_member(id):
    service = get_service()
    member = service.members.get_by_id(id) or abort(404)
    if request.method == "POST":
        if save(lambda: service.save_member(request.form, id), "Member updated."):
            return redirect(url_for("members"))
        member = request.form
    return render_template("member_form.html", member=member, heading="Edit Member")


@app.post("/members/<int:id>/delete")
def delete_member(id):
    service = get_service()
    service.members.get_by_id(id) or abort(404)
    save(lambda: service.delete_member(id), "Member deleted.")
    return redirect(url_for("members"))


# ---------- borrow and return ----------

@app.route("/loans", methods=["GET", "POST"])
def loans():
    service = get_service()
    if request.method == "POST":
        book_id = request.form.get("book_id", type=int)
        member_id = request.form.get("member_id", type=int)
        save(lambda: service.borrow(book_id, member_id), "Book borrowed.")
        return redirect(url_for("loans"))
    return render_template(
        "loans.html",
        loans=add_status(service.loans.get_all()),
        books=service.books.get_all(),
        members=service.members.get_all(),
        loan_days=service.loan_days,
        fine_per_day=service.fine_per_day,
    )


@app.post("/loans/<int:id>/return")
def return_book(id):
    service = get_service()
    save(lambda: service.return_book(id), "Book returned.")
    return redirect(url_for("loans"))


# ---------- others ----------

@app.get("/health")
def health():
    """Used to check if the web container can talk to the database container."""
    get_service()
    version = g.conn.execute("SHOW server_version").fetchone()["server_version"]
    return {"web": "running", "database": "connected", "postgres_version": version}


@app.errorhandler(404)
def not_found(error):
    return render_template("error.html", message="Page not found."), 404


@app.errorhandler(psycopg.OperationalError)
def database_error(error):
    app.logger.error("Database error: %s", error)
    return render_template("error.html", message="Cannot connect to the database."), 503
