import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")
DATABASE = os.environ.get("DATABASE_PATH", os.path.join(app.instance_path, "blog.db"))
os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(post_id) REFERENCES posts(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """)

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)
    return wrapper

@app.context_processor
def inject_user():
    return {"current_user": session.get("username")}

@app.route("/")
def index():
    with get_db() as db:
        posts = db.execute("""
            SELECT p.*, u.username,
                   (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) AS comment_count
            FROM posts p JOIN users u ON u.id=p.user_id
            ORDER BY p.created_at DESC
        """).fetchall()
    return render_template("index.html", posts=posts)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not username or not email or len(password) < 6:
            flash("Enter all fields. Password must contain at least 6 characters.", "error")
            return render_template("register.html")
        try:
            with get_db() as db:
                cur = db.execute(
                    "INSERT INTO users(username,email,password_hash) VALUES(?,?,?)",
                    (username, email, generate_password_hash(password))
                )
                session["user_id"] = cur.lastrowid
                session["username"] = username
            flash("Account created successfully!", "success")
            return redirect(url_for("index"))
        except sqlite3.IntegrityError:
            flash("Username or email already exists.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute(
                "SELECT * FROM users WHERE username=? OR email=?",
                (identity, identity.lower())
            ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(request.args.get("next") or url_for("index"))
        flash("Invalid username/email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/post/new", methods=["GET", "POST"])
@login_required
def create_post():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if not title or not content:
            flash("Title and content are required.", "error")
        else:
            with get_db() as db:
                db.execute("INSERT INTO posts(user_id,title,content) VALUES(?,?,?)",
                           (session["user_id"], title, content))
            flash("Blog post published!", "success")
            return redirect(url_for("index"))
    return render_template("post_form.html", post=None)

@app.route("/post/<int:post_id>")
def post_detail(post_id):
    with get_db() as db:
        post = db.execute("""
            SELECT p.*, u.username FROM posts p JOIN users u ON u.id=p.user_id
            WHERE p.id=?
        """, (post_id,)).fetchone()
        if not post:
            abort(404)
        comments = db.execute("""
            SELECT c.*, u.username FROM comments c JOIN users u ON u.id=c.user_id
            WHERE c.post_id=? ORDER BY c.created_at ASC
        """, (post_id,)).fetchall()
    return render_template("post_detail.html", post=post, comments=comments)

@app.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    with get_db() as db:
        post = db.execute("SELECT * FROM posts WHERE id=?", (post_id,)).fetchone()
        if not post:
            abort(404)
        if post["user_id"] != session["user_id"]:
            abort(403)
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()
            if not title or not content:
                flash("Title and content are required.", "error")
            else:
                db.execute("UPDATE posts SET title=?, content=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                           (title, content, post_id))
                flash("Post updated.", "success")
                return redirect(url_for("post_detail", post_id=post_id))
    return render_template("post_form.html", post=post)

@app.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    with get_db() as db:
        post = db.execute("SELECT user_id FROM posts WHERE id=?", (post_id,)).fetchone()
        if not post:
            abort(404)
        if post["user_id"] != session["user_id"]:
            abort(403)
        db.execute("DELETE FROM posts WHERE id=?", (post_id,))
    flash("Post deleted.", "success")
    return redirect(url_for("index"))

@app.route("/post/<int:post_id>/comment", methods=["POST"])
@login_required
def add_comment(post_id):
    content = request.form.get("content", "").strip()
    if not content:
        flash("Comment cannot be empty.", "error")
    else:
        with get_db() as db:
            exists = db.execute("SELECT id FROM posts WHERE id=?", (post_id,)).fetchone()
            if not exists:
                abort(404)
            db.execute("INSERT INTO comments(post_id,user_id,content) VALUES(?,?,?)",
                       (post_id, session["user_id"], content))
        flash("Comment added.", "success")
    return redirect(url_for("post_detail", post_id=post_id))

# RESTful JSON API
@app.route("/api/posts", methods=["GET", "POST"])
def api_posts():
    if request.method == "GET":
        with get_db() as db:
            rows = db.execute("""
                SELECT p.id,p.title,p.content,p.created_at,u.username
                FROM posts p JOIN users u ON u.id=p.user_id
                ORDER BY p.created_at DESC
            """).fetchall()
        return jsonify([dict(row) for row in rows])
    if not session.get("user_id"):
        return jsonify({"error": "Authentication required"}), 401
    data = request.get_json(silent=True) or {}
    title, content = str(data.get("title", "")).strip(), str(data.get("content", "")).strip()
    if not title or not content:
        return jsonify({"error": "title and content are required"}), 400
    with get_db() as db:
        cur = db.execute("INSERT INTO posts(user_id,title,content) VALUES(?,?,?)",
                         (session["user_id"], title, content))
        post_id = cur.lastrowid
    return jsonify({"id": post_id, "title": title, "content": content}), 201

@app.route("/api/posts/<int:post_id>", methods=["GET", "PUT", "DELETE"])
def api_post_detail(post_id):
    with get_db() as db:
        post = db.execute("SELECT * FROM posts WHERE id=?", (post_id,)).fetchone()
        if not post:
            return jsonify({"error": "Post not found"}), 404
        if request.method == "GET":
            comments = db.execute("""
                SELECT c.id,c.content,c.created_at,u.username FROM comments c
                JOIN users u ON u.id=c.user_id WHERE c.post_id=? ORDER BY c.created_at
            """, (post_id,)).fetchall()
            result = dict(post)
            result["comments"] = [dict(c) for c in comments]
            result.pop("password_hash", None)
            return jsonify(result)
        if not session.get("user_id"):
            return jsonify({"error": "Authentication required"}), 401
        if post["user_id"] != session["user_id"]:
            return jsonify({"error": "Forbidden"}), 403
        if request.method == "DELETE":
            db.execute("DELETE FROM posts WHERE id=?", (post_id,))
            return jsonify({"message": "Post deleted"})
        data = request.get_json(silent=True) or {}
        title, content = str(data.get("title", post["title"])).strip(), str(data.get("content", post["content"])).strip()
        if not title or not content:
            return jsonify({"error": "title and content are required"}), 400
        db.execute("UPDATE posts SET title=?,content=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                   (title, content, post_id))
        return jsonify({"id": post_id, "title": title, "content": content})

@app.route("/api/posts/<int:post_id>/comments", methods=["POST"])
def api_comments(post_id):
    if not session.get("user_id"):
        return jsonify({"error": "Authentication required"}), 401
    data = request.get_json(silent=True) or {}
    content = str(data.get("content", "")).strip()
    if not content:
        return jsonify({"error": "content is required"}), 400
    with get_db() as db:
        if not db.execute("SELECT id FROM posts WHERE id=?", (post_id,)).fetchone():
            return jsonify({"error": "Post not found"}), 404
        cur = db.execute("INSERT INTO comments(post_id,user_id,content) VALUES(?,?,?)",
                         (post_id, session["user_id"], content))
    return jsonify({"id": cur.lastrowid, "post_id": post_id, "content": content}), 201

@app.errorhandler(403)
def forbidden(_):
    return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", code=404, message="The page you requested could not be found."), 404

with app.app_context():
    init_db()

if __name__ == "__main__":
    app.run(debug=True)
