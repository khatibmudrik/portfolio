# import sqlite3
# import time
# import os
# import uuid

# from functools import wraps
# from flask import (Flask, render_template, abort, request,
#                    session, redirect, url_for)
# from werkzeug.security import check_password_hash


# app = Flask(__name__)
# app.config.from_pyfile("config.py")
# app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
# DATABASE = "portfolio.db"

# UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
# ALLOWED_EXT = {"png", "jpg", "jpeg", "webp"}
# app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # picha isizidi 5 MB
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# profile = {
#     "name": "Mudrik Hassan Khatib",
#     "role": "Data Scientist & AI Engineer",
#     "bio": "I'm a Data Science and AI student at Ardhi University. I build data and AI tools that help solve real problems in Tanzania.",
#     "phone": "+255 778 824 595",
#     "linkedin": "https://www.linkedin.com/in/mudrik-khatib-90a091406/",
#     "github": "https://github.com/khatibmudrik",
# }

# def get_db():
#     conn = sqlite3.connect(DATABASE)
#     conn.row_factory = sqlite3.Row   # tunaweza kusoma kwa jina: row["title"]
#     return conn

# def init_db():
#     with get_db() as db:
#         db.execute("""
#             CREATE TABLE IF NOT EXISTS projects (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 title TEXT NOT NULL,
#                 summary TEXT NOT NULL,
#                 description TEXT,
#                 tools TEXT,
#                 image TEXT,
#                 link TEXT,
#                 created_at TEXT DEFAULT CURRENT_TIMESTAMP
#             )
#         """)

# @app.route("/")
# def home():
#     return render_template("home.html", profile=profile)

# @app.route("/projects")
# def projects():
#     db = get_db()
#     rows = db.execute(
#         "SELECT * FROM projects ORDER BY created_at DESC, id DESC"
#     ).fetchall()
#     db.close()
#     return render_template("projects.html", profile=profile, projects=rows)

# @app.route("/projects/<int:project_id>")
# def project_detail(project_id):
#     db = get_db()
#     row = db.execute(
#         "SELECT * FROM projects WHERE id = ?", (project_id,)
#     ).fetchone()
#     db.close()
#     if row is None:
#         abort(404)
#     return render_template("project.html", profile=profile, project=row)

# def login_required(view):
#     @wraps(view)
#     def wrapped(*args, **kwargs):
#         if not session.get("admin"):
#             return redirect(url_for("login"))
#         return view(*args, **kwargs)
#     return wrapped

# @app.route("/admin/login", methods=["GET", "POST"])
# def login():
#     error = None
#     if request.method == "POST":
#         password = request.form.get("password", "")
#         if check_password_hash(app.config["ADMIN_PASSWORD_HASH"], password):
#             session["admin"] = True
#             return redirect(url_for("dashboard"))
#         time.sleep(1)  # inapunguza kasi ya mtu anayekisia password
#         error = "Wrong password."
#     return render_template("login.html", profile=profile, error=error)

# @app.route("/admin")
# @login_required
# def dashboard():
#     db = get_db()
#     rows = db.execute(
#         "SELECT * FROM projects ORDER BY created_at DESC, id DESC"
#     ).fetchall()
#     db.close()
#     return render_template("dashboard.html", profile=profile, projects=rows)

# @app.route("/admin/logout")
# def logout():
#     session.clear()
#     return redirect(url_for("home"))

# def save_image(file):
#     """Inahifadhi picha na kurudisha jina jipya, au None kama haikubaliki."""
#     if "." not in file.filename:
#         return None
#     ext = file.filename.rsplit(".", 1)[1].lower()
#     if ext not in ALLOWED_EXT:
#         return None
#     name = f"{uuid.uuid4().hex}.{ext}"
#     file.save(os.path.join(UPLOAD_FOLDER, name))
#     return name

# @app.route("/admin/new", methods=["GET", "POST"])
# @login_required
# def new_project():
#     error = None
#     if request.method == "POST":
#         title = request.form.get("title", "").strip()
#         summary = request.form.get("summary", "").strip()
#         description = request.form.get("description", "").strip()
#         tools = request.form.get("tools", "").strip()
#         link = request.form.get("link", "").strip()
#         file = request.files.get("image")

#         if not title or not summary:
#             error = "Title and summary are required."
#         elif link and not link.startswith(("http://", "https://")):
#             error = "Link must start with http:// or https://"
#         else:
#             image = None
#             if file and file.filename:
#                 image = save_image(file)
#                 if image is None:
#                     error = "Image must be png, jpg, jpeg or webp."
#             if error is None:
#                 db = get_db()
#                 db.execute(
#                     "INSERT INTO projects (title, summary, description, tools, image, link) "
#                     "VALUES (?, ?, ?, ?, ?, ?)",
#                     (title, summary, description, tools, image, link),
#                 )
#                 db.commit()
#                 db.close()
#                 return redirect(url_for("dashboard"))
#     return render_template("new_project.html", profile=profile,
#                            error=error, form=request.form)

# @app.route("/admin/delete/<int:project_id>", methods=["POST"])
# @login_required
# def delete_project(project_id):
#     db = get_db()
#     row = db.execute("SELECT image FROM projects WHERE id = ?", (project_id,)).fetchone()
#     if row:
#         if row["image"]:
#             path = os.path.join(UPLOAD_FOLDER, row["image"])
#             if os.path.exists(path):
#                 os.remove(path)
#         db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
#         db.commit()
#     db.close()
#     return redirect(url_for("dashboard"))
# @app.route("/admin/edit/<int:project_id>", methods=["GET", "POST"])
# @login_required
# def edit_project(project_id):
#     db = get_db()
#     row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
#     if row is None:
#         db.close()
#         abort(404)

#     error = None
#     form = dict(row)          # fomu inaanza na data zilizopo
#     if request.method == "POST":
#         form = request.form
#         title = form.get("title", "").strip()
#         summary = form.get("summary", "").strip()
#         description = form.get("description", "").strip()
#         tools = form.get("tools", "").strip()
#         link = form.get("link", "").strip()
#         file = request.files.get("image")

#         if not title or not summary:
#             error = "Title and summary are required."
#         elif link and not link.startswith(("http://", "https://")):
#             error = "Link must start with http:// or https://"
#         else:
#             image = row["image"]
#             if file and file.filename:
#                 new_image = save_image(file)
#                 if new_image is None:
#                     error = "Image must be png, jpg, jpeg or webp."
#                 else:
#                     if image:   # futa picha ya zamani
#                         old = os.path.join(UPLOAD_FOLDER, image)
#                         if os.path.exists(old):
#                             os.remove(old)
#                     image = new_image
#             if error is None:
#                 db.execute(
#                     "UPDATE projects SET title=?, summary=?, description=?, "
#                     "tools=?, image=?, link=? WHERE id=?",
#                     (title, summary, description, tools, image, link, project_id),
#                 )
#                 db.commit()
#                 db.close()
#                 return redirect(url_for("dashboard"))

#     db.close()
#     return render_template("new_project.html", profile=profile, error=error,
#                            form=form, editing=True, current_image=row["image"])

# init_db()

# if __name__ == "__main__":
#     app.run(debug=True)

import os
import sqlite3
import time
import uuid
from functools import wraps

from flask import (Flask, render_template, abort, request,
                   session, redirect, url_for)
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config.from_pyfile("config.py")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024   # faili lisizidi 10 MB

DATABASE = os.path.join(app.root_path, "portfolio.db")
UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
IMAGE_EXT = {"png", "jpg", "jpeg", "webp"}
DOC_EXT = IMAGE_EXT | {"pdf"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ------------------------------------------------------------------
# Taarifa zako (bandika hapa profile yako uliyokwisha jaza)
# ------------------------------------------------------------------
profile = {
    "name": "Mudrik Hassan Khatib",
    "role": "Data Scientist & AI Engineer",
    "bio": "I'm a Data Science and AI student at Ardhi University. I build data and AI tools that help solve real problems in Tanzania.",
    "email": "khatibmudrik123@gmail.com",
    "phone": "+255778824595",
    "linkedin": "https://www.linkedin.com/in/mudrik-khatib-90a091406/",
    "github": "https://github.com/khatibmudrik",
}

# Skills: unaweza kubadilisha, kuongeza au kupunguza makundi na vitu
skills = [
    {"group": "Programming Languages",
     "list": ["Python", "SQL", "JavaScript", "HTML & CSS"]},
    {"group": "Data & Machine Learning",
     "list": ["pandas", "scikit-learn", "Random Forest", "Time-series forecasting", "Data cleaning"]},
    {"group": "Dashboards",
     "list": ["Plotly Dash", "Power BI"]},
    {"group": "AI & Software",
     "list": ["Flask", "SQLite", "REST APIs", "Web scraping"]},
]

# Sababu za kuwasiliana (zinaonekana kwenye fomu ya contact)
REASONS = ["Job opportunity", "Project collaboration",
           "Freelance work",]


# ------------------------------------------------------------------
# Database
# ------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            summary TEXT NOT NULL,
            description TEXT,
            tools TEXT,
            image TEXT,
            link TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS certificates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            title TEXT NOT NULL,
            issuer TEXT NOT NULL,
            details TEXT,
            file TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            reason TEXT,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );
    """)
    db.commit()
    db.close()


def get_setting(db, key):
    row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def set_setting(db, key, value):
    db.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value),
    )
    db.commit()


# ------------------------------------------------------------------
# Uploads
# ------------------------------------------------------------------
def save_upload(file, allowed):
    """Inahifadhi faili kwa jina jipya la nasibu. Inarudisha jina, au None."""
    if not file or not file.filename or "." not in file.filename:
        return None
    ext = file.filename.rsplit(".", 1)[1].lower()
    if ext not in allowed:
        return None
    name = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(UPLOAD_FOLDER, name))
    return name


def remove_upload(name):
    if name:
        path = os.path.join(UPLOAD_FOLDER, name)
        if os.path.exists(path):
            os.remove(path)


@app.errorhandler(413)
def too_large(e):
    return "That file is too large (maximum 10 MB). Go back and choose a smaller one.", 413


# ------------------------------------------------------------------
# Kurasa za public
# ------------------------------------------------------------------
@app.route("/")
def home():
    db = get_db()
    certs = db.execute("SELECT * FROM certificates ORDER BY id DESC").fetchall()
    cv = get_setting(db, "cv_file")
    db.close()
    return render_template(
        "home.html", profile=profile, skills=skills, certs=certs, cv=cv,
        reasons=REASONS, sent=request.args.get("sent"),
        error=request.args.get("error"),
    )


@app.route("/contact", methods=["POST"])
def contact():
    # "website" ni uwanja uliofichwa: binadamu haujazi, roboti wa spam ndiyo wanaujaza
    if request.form.get("website"):
        return redirect(url_for("home", sent=1, _anchor="contact"))

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    reason = request.form.get("reason", "").strip()
    message = request.form.get("message", "").strip()

    valid = (name and email and message and "@" in email
             and len(name) <= 100 and len(email) <= 150 and len(message) <= 3000)
    if not valid:
        return redirect(url_for("home", error=1, _anchor="contact"))
    if reason not in REASONS:
        reason = "Other"

    db = get_db()
    recent = db.execute(
        "SELECT COUNT(*) FROM messages WHERE created_at > datetime('now', '-1 hour')"
    ).fetchone()[0]
    if recent >= 20:        # kinga dhidi ya spam nyingi kwa saa moja
        db.close()
        return redirect(url_for("home", error=1, _anchor="contact"))
    db.execute(
        "INSERT INTO messages (name, email, reason, message) VALUES (?, ?, ?, ?)",
        (name, email, reason, message),
    )
    db.commit()
    db.close()
    return redirect(url_for("home", sent=1, _anchor="contact"))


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
    row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    db.close()
    if row is None:
        abort(404)
    return render_template("project.html", profile=profile, project=row)


# ------------------------------------------------------------------
# Admin: login
# ------------------------------------------------------------------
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
        time.sleep(1)
        error = "Wrong password."
    return render_template("login.html", profile=profile, error=error)


@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin")
@login_required
def dashboard():
    db = get_db()
    projects_ = db.execute(
        "SELECT * FROM projects ORDER BY created_at DESC, id DESC").fetchall()
    certs = db.execute("SELECT * FROM certificates ORDER BY id DESC").fetchall()
    cv = get_setting(db, "cv_file")
    unread = db.execute("SELECT COUNT(*) FROM messages WHERE is_read = 0").fetchone()[0]
    db.close()
    return render_template(
        "dashboard.html", profile=profile, projects=projects_, certs=certs,
        cv=cv, unread=unread, cv_error=request.args.get("cv_error"),
    )


# ------------------------------------------------------------------
# Admin: projects
# ------------------------------------------------------------------
def project_fields(form):
    return (form.get("title", "").strip(), form.get("summary", "").strip(),
            form.get("description", "").strip(), form.get("tools", "").strip(),
            form.get("link", "").strip())


@app.route("/admin/new", methods=["GET", "POST"])
@login_required
def new_project():
    error = None
    if request.method == "POST":
        title, summary, description, tools, link = project_fields(request.form)
        file = request.files.get("image")
        if not title or not summary:
            error = "Title and summary are required."
        elif link and not link.startswith(("http://", "https://")):
            error = "Link must start with http:// or https://"
        else:
            image = None
            if file and file.filename:
                image = save_upload(file, IMAGE_EXT)
                if image is None:
                    error = "Image must be png, jpg, jpeg or webp."
            if error is None:
                db = get_db()
                db.execute(
                    "INSERT INTO projects (title, summary, description, tools, image, link) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (title, summary, description, tools, image, link))
                db.commit()
                db.close()
                return redirect(url_for("dashboard", _anchor="projects"))
    return render_template("new_project.html", profile=profile, error=error,
                           form=request.form)


@app.route("/admin/edit/<int:project_id>", methods=["GET", "POST"])
@login_required
def edit_project(project_id):
    db = get_db()
    row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if row is None:
        db.close()
        abort(404)
    error = None
    form = dict(row)
    if request.method == "POST":
        form = request.form
        title, summary, description, tools, link = project_fields(form)
        file = request.files.get("image")
        if not title or not summary:
            error = "Title and summary are required."
        elif link and not link.startswith(("http://", "https://")):
            error = "Link must start with http:// or https://"
        else:
            image = row["image"]
            if file and file.filename:
                new_image = save_upload(file, IMAGE_EXT)
                if new_image is None:
                    error = "Image must be png, jpg, jpeg or webp."
                else:
                    remove_upload(image)
                    image = new_image
            if error is None:
                db.execute(
                    "UPDATE projects SET title=?, summary=?, description=?, "
                    "tools=?, image=?, link=? WHERE id=?",
                    (title, summary, description, tools, image, link, project_id))
                db.commit()
                db.close()
                return redirect(url_for("dashboard", _anchor="projects"))
    db.close()
    return render_template("new_project.html", profile=profile, error=error,
                           form=form, editing=True, current_image=row["image"])


@app.route("/admin/delete/<int:project_id>", methods=["POST"])
@login_required
def delete_project(project_id):
    db = get_db()
    row = db.execute("SELECT image FROM projects WHERE id = ?", (project_id,)).fetchone()
    if row:
        remove_upload(row["image"])
        db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        db.commit()
    db.close()
    return redirect(url_for("dashboard", _anchor="projects"))


# ------------------------------------------------------------------
# Admin: certificates
# ------------------------------------------------------------------
def cert_fields(form):
    return (form.get("kind", "").strip(), form.get("title", "").strip(),
            form.get("issuer", "").strip(), form.get("details", "").strip())


@app.route("/admin/cert/new", methods=["GET", "POST"])
@login_required
def new_cert():
    error = None
    if request.method == "POST":
        kind, title, issuer, details = cert_fields(request.form)
        file = request.files.get("file")
        if not kind or not title or not issuer:
            error = "Type, title and issuer are required."
        else:
            filename = None
            if file and file.filename:
                filename = save_upload(file, DOC_EXT)
                if filename is None:
                    error = "File must be a PDF, png, jpg, jpeg or webp."
            if error is None:
                db = get_db()
                db.execute(
                    "INSERT INTO certificates (kind, title, issuer, details, file) "
                    "VALUES (?, ?, ?, ?, ?)", (kind, title, issuer, details, filename))
                db.commit()
                db.close()
                return redirect(url_for("dashboard", _anchor="certificates"))
    return render_template("cert_form.html", profile=profile, error=error,
                           form=request.form, editing=False, current_file=None)


@app.route("/admin/cert/edit/<int:cert_id>", methods=["GET", "POST"])
@login_required
def edit_cert(cert_id):
    db = get_db()
    row = db.execute("SELECT * FROM certificates WHERE id = ?", (cert_id,)).fetchone()
    if row is None:
        db.close()
        abort(404)
    error = None
    form = dict(row)
    if request.method == "POST":
        form = request.form
        kind, title, issuer, details = cert_fields(form)
        file = request.files.get("file")
        if not kind or not title or not issuer:
            error = "Type, title and issuer are required."
        else:
            filename = row["file"]
            if file and file.filename:
                new_file = save_upload(file, DOC_EXT)
                if new_file is None:
                    error = "File must be a PDF, png, jpg, jpeg or webp."
                else:
                    remove_upload(filename)
                    filename = new_file
            if error is None:
                db.execute(
                    "UPDATE certificates SET kind=?, title=?, issuer=?, details=?, "
                    "file=? WHERE id=?", (kind, title, issuer, details, filename, cert_id))
                db.commit()
                db.close()
                return redirect(url_for("dashboard", _anchor="certificates"))
    db.close()
    return render_template("cert_form.html", profile=profile, error=error,
                           form=form, editing=True, current_file=row["file"])


@app.route("/admin/cert/delete/<int:cert_id>", methods=["POST"])
@login_required
def delete_cert(cert_id):
    db = get_db()
    row = db.execute("SELECT file FROM certificates WHERE id = ?", (cert_id,)).fetchone()
    if row:
        remove_upload(row["file"])
        db.execute("DELETE FROM certificates WHERE id = ?", (cert_id,))
        db.commit()
    db.close()
    return redirect(url_for("dashboard", _anchor="certificates"))


# ------------------------------------------------------------------
# Admin: CV
# ------------------------------------------------------------------
@app.route("/admin/cv", methods=["POST"])
@login_required
def upload_cv():
    file = request.files.get("cv")
    name = save_upload(file, {"pdf"})
    if name is None:
        return redirect(url_for("dashboard", cv_error=1, _anchor="cv"))
    db = get_db()
    remove_upload(get_setting(db, "cv_file"))
    set_setting(db, "cv_file", name)
    db.close()
    return redirect(url_for("dashboard", _anchor="cv"))


@app.route("/admin/cv/delete", methods=["POST"])
@login_required
def delete_cv():
    db = get_db()
    remove_upload(get_setting(db, "cv_file"))
    db.execute("DELETE FROM settings WHERE key = 'cv_file'")
    db.commit()
    db.close()
    return redirect(url_for("dashboard", _anchor="cv"))


# ------------------------------------------------------------------
# Admin: messages kutoka kwa wageni
# ------------------------------------------------------------------
@app.route("/admin/messages")
@login_required
def messages():
    db = get_db()
    rows = db.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    db.execute("UPDATE messages SET is_read = 1")
    db.commit()
    db.close()
    return render_template("messages.html", profile=profile, messages=rows)


@app.route("/admin/messages/delete/<int:message_id>", methods=["POST"])
@login_required
def delete_message(message_id):
    db = get_db()
    db.execute("DELETE FROM messages WHERE id = ?", (message_id,))
    db.commit()
    db.close()
    return redirect(url_for("messages"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)