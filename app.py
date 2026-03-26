from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_name TEXT,
        author TEXT,
        quantity INTEGER,
        available INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS issued_books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT,
        book_name TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "1234":
            return redirect("/dashboard")
        else:
            return "Invalid Login ❌"
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/add_book", methods=["GET","POST"])
def add_book():
    if request.method == "POST":
        name = request.form["name"]
        author = request.form["author"]
        qty = int(request.form["quantity"])

        conn = get_db()
        conn.execute(
            "INSERT INTO books (book_name, author, quantity, available) VALUES (?, ?, ?, ?)",
            (name, author, qty, qty)
        )
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_book.html")

@app.route("/issue_book", methods=["GET","POST"])
def issue_book():
    conn = get_db()
    books = conn.execute("SELECT * FROM books WHERE available > 0").fetchall()

    if request.method == "POST":
        student = request.form["student"]
        book_id = request.form["book_id"]

        book = conn.execute("SELECT book_name FROM books WHERE id=?", (book_id,)).fetchone()

        conn.execute(
            "INSERT INTO issued_books (student_name, book_name) VALUES (?, ?)",
            (student, book["book_name"])
        )

        conn.execute(
            "UPDATE books SET available = available - 1 WHERE id=?",
            (book_id,)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    conn.close()
    return render_template("issue_book.html", books=books)

@app.route("/view_books")
def view_books():
    conn = get_db()
    books = conn.execute("SELECT * FROM books").fetchall()
    conn.close()
    return render_template("view_books.html", books=books)

@app.route("/view_issued")
def view_issued():
    conn = get_db()
    data = conn.execute("SELECT * FROM issued_books").fetchall()
    conn.close()
    return render_template("view_issued.html", data=data)

if __name__ == "__main__":
    app.run(debug=True)