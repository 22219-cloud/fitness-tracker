import os
import time
from flask import Flask, render_template, request, redirect, url_for, flash
import MySQLdb

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret")

DB_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "db"),
    "user": os.environ.get("MYSQL_USER", "planner"),
    "passwd": os.environ.get("MYSQL_PASSWORD", "plannerpass"),
    "db": os.environ.get("MYSQL_DATABASE", "planner"),
    "port": int(os.environ.get("MYSQL_PORT", "3306")),
    "charset": "utf8mb4",
}


def get_db():
    # Retry briefly in case MySQL is still starting
    last_err = None
    for _ in range(10):
        try:
            return MySQLdb.connect(**DB_CONFIG)
        except MySQLdb.OperationalError as e:
            last_err = e
            time.sleep(2)
    raise last_err


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS assignments (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            subject VARCHAR(100) NOT NULL,
            due_date DATE NOT NULL,
            estimated_hours DECIMAL(5,2) NOT NULL DEFAULT 1,
            status ENUM('Pending', 'Completed') NOT NULL DEFAULT 'Pending'
        )
        """
    )
    conn.commit()
    cur.close()
    conn.close()


@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    subject = request.args.get("subject", "").strip()

    query = "SELECT id, title, subject, due_date, estimated_hours, status FROM assignments WHERE 1=1"
    params = []
    if search:
        query += " AND title LIKE %s"
        params.append(f"%{search}%")
    if subject:
        query += " AND subject = %s"
        params.append(subject)
    query += " ORDER BY status ASC, due_date ASC"

    conn = get_db()
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()

    cur.execute("SELECT DISTINCT subject FROM assignments ORDER BY subject")
    subjects = [r[0] for r in cur.fetchall()]

    cur.close()
    conn.close()

    assignments = [
        {
            "id": r[0],
            "title": r[1],
            "subject": r[2],
            "due_date": r[3],
            "estimated_hours": r[4],
            "status": r[5],
        }
        for r in rows
    ]
    return render_template(
        "index.html",
        assignments=assignments,
        subjects=subjects,
        search=search,
        selected_subject=subject,
    )


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        title = request.form["title"].strip()
        subject = request.form["subject"].strip()
        due_date = request.form["due_date"]
        estimated_hours = request.form.get("estimated_hours") or 1
        status = request.form.get("status", "Pending")

        if not title or not subject or not due_date:
            flash("Please fill all required fields.", "error")
            return redirect(url_for("add"))

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO assignments (title, subject, due_date, estimated_hours, status) VALUES (%s,%s,%s,%s,%s)",
            (title, subject, due_date, estimated_hours, status),
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Assignment added.", "success")
        return redirect(url_for("index"))
    return render_template("form.html", assignment=None, action=url_for("add"))


@app.route("/edit/<int:aid>", methods=["GET", "POST"])
def edit(aid):
    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        title = request.form["title"].strip()
        subject = request.form["subject"].strip()
        due_date = request.form["due_date"]
        estimated_hours = request.form.get("estimated_hours") or 1
        status = request.form.get("status", "Pending")
        cur.execute(
            "UPDATE assignments SET title=%s, subject=%s, due_date=%s, estimated_hours=%s, status=%s WHERE id=%s",
            (title, subject, due_date, estimated_hours, status, aid),
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Assignment updated.", "success")
        return redirect(url_for("index"))

    cur.execute(
        "SELECT id, title, subject, due_date, estimated_hours, status FROM assignments WHERE id=%s",
        (aid,),
    )
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        flash("Assignment not found.", "error")
        return redirect(url_for("index"))
    assignment = {
        "id": row[0],
        "title": row[1],
        "subject": row[2],
        "due_date": row[3],
        "estimated_hours": row[4],
        "status": row[5],
    }
    return render_template("form.html", assignment=assignment, action=url_for("edit", aid=aid))


@app.route("/delete/<int:aid>", methods=["POST"])
def delete(aid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM assignments WHERE id=%s", (aid,))
    conn.commit()
    cur.close()
    conn.close()
    flash("Assignment deleted.", "success")
    return redirect(url_for("index"))


@app.route("/toggle/<int:aid>", methods=["POST"])
def toggle(aid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE assignments SET status = IF(status='Pending','Completed','Pending') WHERE id=%s",
        (aid,),
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
