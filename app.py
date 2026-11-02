import sqlite3
import time
import os
import uuid

from functools import wraps
from flask import (Flask, render_template, abort, request,
                   session, redirect, url_for)
from werkzeug.security import check_password_hash


app = Flask(__name__)
app.config.from_pyfile("config.py")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
DATABASE = "portfolio.db"

UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp"}
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # picha isizidi 5 MB
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

profile = {
    "name": "Mudrik Hassan Khatib",
    "role": "Data Scientist & AI Engineer",
    "bio": "I'm a Data Science and AI student at Ardhi University. I build data and AI tools that help solve real problems in Tanzania.",
    "phone": "+255 778 824 595",
    "linkedin": "https://www.linkedin.com/in/mudrik-khatib-90a091406/",
    "github": "https://github.com/khatibmudrik",
}

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row   # tunaweza kusoma kwa jina: row["title"]
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                description TEXT,
                tools TEXT,
                image TEXT,
                link TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

@app.route("/")
def home():
    return render_template("home.html", profile=profile)

@app.route("/projects")
def projects():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM projects ORDER BY created_at DESC, id DESC"
    ).fetchall()
    db.close()
    return render_template("projects.html", profile=profile, projects=rows)

@app.route("/projects/<int:project_id>")
def project_detail(project_id):
    db = get_db()
    row = db.execute(
        "SELECT * FROM projects WHERE id = ?", (project_id,)
    ).fetchone()
    db.close()
    if row is None:
        abort(404)
    return render_template("project.html", profile=profile, project=row)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/admin/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        password = request.form.get("password", "")
        if check_password_hash(app.config["ADMIN_PASSWORD_HASH"], password):
            session["admin"] = True
            return redirect(url_for("dashboard"))
        time.sleep(1)  # inapunguza kasi ya mtu anayekisia password
        error = "Wrong password."
    return render_template("login.html", profile=profile, error=error)

@app.route("/admin")
@login_required
def dashboard():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM projects ORDER BY created_at DESC, id DESC"
    ).fetchall()
    db.close()
    return render_template("dashboard.html", profile=profile, projects=rows)

@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

def save_image(file):
    """Inahifadhi picha na kurudisha jina jipya, au None kama haikubaliki."""
    if "." not in file.filename:
        return None
    ext = file.filename.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_EXT:
        return None
    name = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(UPLOAD_FOLDER, name))
    return name

@app.route("/admin/new", methods=["GET", "POST"])
@login_required
def new_project():
    error = None
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        summary = request.form.get("summary", "").strip()
        description = request.form.get("description", "").strip()
        tools = request.form.get("tools", "").strip()
        link = request.form.get("link", "").strip()
        file = request.files.get("image")

        if not title or not summary:
            error = "Title and summary are required."
        elif link and not link.startswith(("http://", "https://")):
            error = "Link must start with http:// or https://"
        else:
            image = None
            if file and file.filename:
                image = save_image(file)
                if image is None:
                    error = "Image must be png, jpg, jpeg or webp."
            if error is None:
                db = get_db()
                db.execute(
                    "INSERT INTO projects (title, summary, description, tools, image, link) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (title, summary, description, tools, image, link),
                )
                db.commit()
                db.close()
                return redirect(url_for("dashboard"))
    return render_template("new_project.html", profile=profile,
                           error=error, form=request.form)

@app.route("/admin/delete/<int:project_id>", methods=["POST"])
@login_required
def delete_project(project_id):
    db = get_db()
    row = db.execute("SELECT image FROM projects WHERE id = ?", (project_id,)).fetchone()
    if row:
        if row["image"]:
            path = os.path.join(UPLOAD_FOLDER, row["image"])
            if os.path.exists(path):
                os.remove(path)
        db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        db.commit()
    db.close()
    return redirect(url_for("dashboard"))
@app.route("/admin/edit/<int:project_id>", methods=["GET", "POST"])
@login_required
def edit_project(project_id):
    db = get_db()
    row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if row is None:
        db.close()
        abort(404)

    error = None
    form = dict(row)          # fomu inaanza na data zilizopo
    if request.method == "POST":
        form = request.form
        title = form.get("title", "").strip()
        summary = form.get("summary", "").strip()
        description = form.get("description", "").strip()
        tools = form.get("tools", "").strip()
        link = form.get("link", "").strip()
        file = request.files.get("image")

        if not title or not summary:
            error = "Title and summary are required."
        elif link and not link.startswith(("http://", "https://")):
            error = "Link must start with http:// or https://"
        else:
            image = row["image"]
            if file and file.filename:
                new_image = save_image(file)
                if new_image is None:
                    error = "Image must be png, jpg, jpeg or webp."
                else:
                    if image:   # futa picha ya zamani
                        old = os.path.join(UPLOAD_FOLDER, image)
                        if os.path.exists(old):
                            os.remove(old)
                    image = new_image
            if error is None:
                db.execute(
                    "UPDATE projects SET title=?, summary=?, description=?, "
                    "tools=?, image=?, link=? WHERE id=?",
                    (title, summary, description, tools, image, link, project_id),
                )
                db.commit()
                db.close()
                return redirect(url_for("dashboard"))

    db.close()
    return render_template("new_project.html", profile=profile, error=error,
                           form=form, editing=True, current_image=row["image"])

init_db()

if __name__ == "__main__":
    app.run(debug=True)