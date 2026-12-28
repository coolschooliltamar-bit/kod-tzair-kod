"""קוד צעיר – אתר ללימוד פייתון לילדים.

הרצה:  python app.py   ואז לפתוח http://127.0.0.1:5000
"""
import html
import os
import re
import secrets
import sqlite3
from datetime import datetime
from functools import wraps

from flask import (Flask, abort, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from markupsafe import Markup
from werkzeug.security import check_password_hash, generate_password_hash

from lessons_seed import SEED_LESSONS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("KOD_DATA_DIR", os.path.join(BASE_DIR, "data"))
DB_PATH = os.path.join(DATA_DIR, "kodtzair.db")
ADMIN_USERNAME = "yehoshua"

os.makedirs(DATA_DIR, exist_ok=True)


def _secret_key():
    """מפתח סודי לעוגיות ההתחברות, נשמר בקובץ כדי שההתחברות תשרוד הפעלה מחדש."""
    path = os.path.join(DATA_DIR, "secret.key")
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(secrets.token_hex(32))
    with open(path) as f:
        return f.read().strip()


app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or _secret_key(),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

ROLE_NAMES = {"admin": "מנהל", "teacher": "מורה", "kid": "תלמיד/ה"}
LEVELS = [
    (0, "ביצת קוד", "🥚"),
    (100, "נחשון קטן", "🐍"),
    (250, "מתכנת/ת צעיר/ה", "💻"),
    (450, "קוסם/ת לולאות", "🪄"),
    (700, "אלוף/ת הפונקציות", "🏆"),
    (1000, "מאסטר פייתון", "🚀"),
]


# ---------------------------------------------------------------- database
SCHEMA = """
CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT,
    display_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin','teacher','kid')),
    group_id INTEGER REFERENCES groups(id) ON DELETE SET NULL,
    created_by INTEGER,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    position INTEGER NOT NULL,
    title TEXT NOT NULL,
    emoji TEXT NOT NULL DEFAULT '🐍',
    content TEXT NOT NULL,
    example_code TEXT NOT NULL DEFAULT '',
    challenge TEXT NOT NULL DEFAULT '',
    starter_code TEXT NOT NULL DEFAULT '',
    expected_output TEXT NOT NULL DEFAULT '',
    hint TEXT NOT NULL DEFAULT '',
    xp INTEGER NOT NULL DEFAULT 50
);
CREATE TABLE IF NOT EXISTS progress (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    code TEXT NOT NULL DEFAULT '',
    completed_at TEXT NOT NULL,
    PRIMARY KEY (user_id, lesson_id)
);
"""


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript(SCHEMA)
    if not db.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
        pw = os.environ.get("ADMIN_PASSWORD")
        db.execute(
            "INSERT INTO users (username, password_hash, display_name, role, created_at)"
            " VALUES (?,?,?,?,?)",
            (ADMIN_USERNAME, generate_password_hash(pw) if pw else None,
             "יהושע", "admin", now()),
        )
    if not db.execute("SELECT 1 FROM lessons").fetchone():
        for i, l in enumerate(SEED_LESSONS, 1):
            db.execute(
                "INSERT INTO lessons (position,title,emoji,content,example_code,challenge,"
                "starter_code,expected_output,hint,xp) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (i, l["title"], l["emoji"], l["content"].strip(), l["example"].strip(),
                 l["challenge"].strip(), l["starter"].strip(), l["expected"].strip(),
                 l["hint"].strip(), l["xp"]),
            )
    db.commit()
    db.close()


# ---------------------------------------------------------------- helpers
def current_user():
    if "user" not in g:
        uid = session.get("uid")
        g.user = None
        if uid:
            g.user = get_db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    return g.user


def login_required(*roles):
    """דורש התחברות; אם ניתנו תפקידים – רק הם מורשים."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            user = current_user()
            if not user:
                return redirect(url_for("login", next=request.path))
            if roles and user["role"] not in roles:
                abort(403)
            return fn(*a, **kw)
        return wrapper
    return deco


STAFF = ("admin", "teacher")


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


@app.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.form.get("csrf") or request.headers.get("X-CSRF")
        if not sent or sent != session.get("csrf"):
            abort(400, "בקשה לא תקינה – רעננו את הדף ונסו שוב")


def user_xp(user_id):
    row = get_db().execute(
        "SELECT COALESCE(SUM(l.xp),0) AS xp, COUNT(p.lesson_id) AS done FROM progress p "
        "JOIN lessons l ON l.id=p.lesson_id WHERE p.user_id=?", (user_id,)).fetchone()
    return row["xp"], row["done"]


def level_for(xp):
    idx = 0
    for i, (need, _n, _e) in enumerate(LEVELS):
        if xp >= need:
            idx = i
    need, name, emoji = LEVELS[idx]
    nxt = LEVELS[idx + 1][0] if idx + 1 < len(LEVELS) else None
    pct = 100 if nxt is None else int((xp - need) * 100 / (nxt - need))
    return {"num": idx + 1, "name": name, "emoji": emoji, "next": nxt, "pct": pct}


@app.context_processor
def inject():
    user = current_user()
    stats = None
    if user and user["role"] == "kid":
        xp, done = user_xp(user["id"])
        stats = {"xp": xp, "done": done, "level": level_for(xp)}
    return {"me": user, "csrf_token": csrf_token, "ROLE_NAMES": ROLE_NAMES,
            "my_stats": stats, "STAFF": STAFF}


@app.template_filter("lesson_md")
def lesson_md(text):
    """מארקדאון קטן ובטוח: ``` בלוקי קוד, `קוד`, **מודגש**, רשימות ופסקאות."""
    out, blocks = [], re.split(r"```(?:python)?\n?(.*?)```", text or "", flags=re.S)
    for i, part in enumerate(blocks):
        if i % 2:
            out.append(f'<pre class="code-block" dir="ltr">{html.escape(part.strip())}</pre>')
            continue
        for para in re.split(r"\n\s*\n", part.strip()):
            if not para.strip():
                continue
            esc = html.escape(para.strip())
            esc = re.sub(r"`([^`]+)`", r'<code dir="ltr">\1</code>', esc)
            esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
            lines = esc.split("\n")
            if all(l.strip().startswith("- ") for l in lines):
                items = "".join(f"<li>{l.strip()[2:]}</li>" for l in lines)
                out.append(f"<ul>{items}</ul>")
            else:
                out.append(f"<p>{'<br>'.join(lines)}</p>")
    return Markup("".join(out))


def valid_username(name):
    return re.fullmatch(r"[A-Za-z0-9_.\-]{3,30}", name or "") is not None


def admin_needs_setup():
    row = get_db().execute("SELECT password_hash FROM users WHERE role='admin'").fetchone()
    return row is not None and not row["password_hash"]


# ---------------------------------------------------------------- auth
@app.route("/setup", methods=["GET", "POST"])
def setup():
    """הפעלה ראשונה: קובעים את הסיסמה של yehoshua (פעם אחת בלבד)."""
    if not admin_needs_setup():
        return redirect(url_for("login"))
    if request.method == "POST":
        pw, pw2 = request.form.get("password", ""), request.form.get("password2", "")
        if len(pw) < 6:
            flash("הסיסמה צריכה להיות לפחות 6 תווים", "error")
        elif pw != pw2:
            flash("הסיסמאות לא תואמות", "error")
        else:
            db = get_db()
            db.execute("UPDATE users SET password_hash=? WHERE role='admin'",
                       (generate_password_hash(pw),))
            db.commit()
            flash("הסיסמה נשמרה! עכשיו אפשר להתחבר 🎉", "success")
            return redirect(url_for("login"))
    return render_template("setup.html", admin=ADMIN_USERNAME)


@app.route("/login", methods=["GET", "POST"])
def login():
    if admin_needs_setup():
        return redirect(url_for("setup"))
    if current_user():
        return redirect(url_for("home"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        pw = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user and user["password_hash"] and check_password_hash(user["password_hash"], pw):
            session.clear()
            session["uid"] = user["id"]
            session.permanent = True
            nxt = request.args.get("next", "")
            if not nxt.startswith("/") or nxt.startswith("//"):
                nxt = url_for("home")
            return redirect(nxt)
        flash("שם משתמש או סיסמה לא נכונים", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/account", methods=["GET", "POST"])
@login_required()
def account():
    me = current_user()
    if request.method == "POST":
        old, new = request.form.get("old", ""), request.form.get("new", "")
        if not check_password_hash(me["password_hash"], old):
            flash("הסיסמה הנוכחית לא נכונה", "error")
        elif len(new) < 4:
            flash("הסיסמה החדשה קצרה מדי", "error")
        else:
            db = get_db()
            db.execute("UPDATE users SET password_hash=? WHERE id=?",
                       (generate_password_hash(new), me["id"]))
            db.commit()
            flash("הסיסמה עודכנה ✔", "success")
            return redirect(url_for("home"))
    return render_template("account.html")


# ---------------------------------------------------------------- kids area
@app.route("/")
@login_required()
def home():
    if current_user()["role"] == "kid":
        return redirect(url_for("lesson_map"))
    return redirect(url_for("dashboard"))


def lessons_with_status(user_id):
    return get_db().execute(
        "SELECT l.*, p.completed_at FROM lessons l LEFT JOIN progress p "
        "ON p.lesson_id=l.id AND p.user_id=? ORDER BY l.position, l.id", (user_id,)).fetchall()


@app.route("/map")
@login_required()
def lesson_map():
    me = current_user()
    lessons = lessons_with_status(me["id"])
    # שיעור פתוח אם הוא הראשון, אם הקודם הושלם, או אם מדובר במורה/מנהל
    status, prev_done = [], True
    for l in lessons:
        done = l["completed_at"] is not None
        unlocked = prev_done or me["role"] in STAFF
        status.append({"l": l, "done": done, "unlocked": unlocked,
                       "current": unlocked and not done and prev_done})
        prev_done = done
    group = None
    if me["group_id"]:
        group = get_db().execute("SELECT name FROM groups WHERE id=?", (me["group_id"],)).fetchone()
    return render_template("map.html", items=status, group=group)


@app.route("/lesson/<int:lesson_id>")
@login_required()
def lesson(lesson_id):
    me = current_user()
    lessons = lessons_with_status(me["id"])
    ids = [l["id"] for l in lessons]
    if lesson_id not in ids:
        abort(404)
    idx = ids.index(lesson_id)
    if me["role"] == "kid" and idx > 0 and lessons[idx - 1]["completed_at"] is None:
        flash("קודם צריך לסיים את השיעור הקודם 🔒", "error")
        return redirect(url_for("lesson_map"))
    saved = get_db().execute("SELECT code FROM progress WHERE user_id=? AND lesson_id=?",
                             (me["id"], lesson_id)).fetchone()
    nxt = lessons[idx + 1] if idx + 1 < len(lessons) else None
    return render_template("lesson.html", l=lessons[idx], num=idx + 1, total=len(lessons),
                           saved=saved["code"] if saved else None, nxt=nxt)


@app.route("/api/complete/<int:lesson_id>", methods=["POST"])
@login_required()
def complete(lesson_id):
    me = current_user()
    db = get_db()
    if not db.execute("SELECT 1 FROM lessons WHERE id=?", (lesson_id,)).fetchone():
        abort(404)
    before, _ = user_xp(me["id"])
    first = not db.execute("SELECT 1 FROM progress WHERE user_id=? AND lesson_id=?",
                           (me["id"], lesson_id)).fetchone()
    code = (request.get_json(silent=True) or {}).get("code", "")[:20000]
    db.execute("INSERT INTO progress (user_id, lesson_id, code, completed_at) VALUES (?,?,?,?) "
               "ON CONFLICT(user_id, lesson_id) DO UPDATE SET code=excluded.code",
               (me["id"], lesson_id, code, now()))
    db.commit()
    after, _ = user_xp(me["id"])
    return jsonify(first=first, xp=after, gained=after - before,
                   level_up=level_for(after)["num"] > level_for(before)["num"],
                   level=level_for(after))


@app.route("/playground")
@login_required()
def playground():
    return render_template("playground.html")


# ---------------------------------------------------------------- staff
def all_kids():
    return get_db().execute(
        "SELECT u.*, g.name AS group_name, "
        "(SELECT COUNT(*) FROM progress p WHERE p.user_id=u.id) AS done, "
        "(SELECT COALESCE(SUM(l.xp),0) FROM progress p JOIN lessons l ON l.id=p.lesson_id "
        " WHERE p.user_id=u.id) AS xp, "
        "(SELECT MAX(completed_at) FROM progress p WHERE p.user_id=u.id) AS last_seen "
        "FROM users u LEFT JOIN groups g ON g.id=u.group_id WHERE u.role='kid' "
        "ORDER BY g.name IS NULL, g.name, u.display_name").fetchall()


@app.route("/dashboard")
@login_required(*STAFF)
def dashboard():
    db = get_db()
    kids = all_kids()
    total = db.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    counts = {
        "kids": len(kids),
        "teachers": db.execute("SELECT COUNT(*) FROM users WHERE role='teacher'").fetchone()[0],
        "groups": db.execute("SELECT COUNT(*) FROM groups").fetchone()[0],
        "lessons": total,
        "completions": db.execute("SELECT COUNT(*) FROM progress p JOIN users u ON u.id=p.user_id "
                                  "WHERE u.role='kid'").fetchone()[0],
    }
    top = sorted(kids, key=lambda k: -k["xp"])[:5]
    recent = db.execute(
        "SELECT u.display_name, l.title, l.emoji, p.completed_at FROM progress p "
        "JOIN users u ON u.id=p.user_id JOIN lessons l ON l.id=p.lesson_id "
        "WHERE u.role='kid' ORDER BY p.completed_at DESC LIMIT 8").fetchall()
    return render_template("dashboard.html", counts=counts, top=top, recent=recent, total=total)


@app.route("/kids", methods=["GET", "POST"])
@login_required(*STAFF)
def kids():
    db = get_db()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        name = request.form.get("display_name", "").strip()
        pw = request.form.get("password", "")
        if not valid_username(username):
            flash("שם משתמש: 3–30 תווים באנגלית, ספרות או _ . -", "error")
        elif not name:
            flash("צריך שם לתצוגה", "error")
        elif len(pw) < 4:
            flash("סיסמה של לפחות 4 תווים", "error")
        elif db.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
            flash("שם המשתמש תפוס", "error")
        else:
            db.execute("INSERT INTO users (username,password_hash,display_name,role,created_by,"
                       "created_at) VALUES (?,?,?,?,?,?)",
                       (username, generate_password_hash(pw), name, "kid",
                        current_user()["id"], now()))
            db.commit()
            flash(f"החשבון של {name} נוצר 🎉", "success")
        return redirect(url_for("kids"))
    total = db.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    groups = db.execute("SELECT * FROM groups ORDER BY name").fetchall()
    return render_template("kids.html", kids=all_kids(), total=total, groups=groups)


def get_kid(kid_id):
    kid = get_db().execute("SELECT u.*, g.name AS group_name FROM users u LEFT JOIN groups g "
                           "ON g.id=u.group_id WHERE u.id=? AND u.role='kid'", (kid_id,)).fetchone()
    if not kid:
        abort(404)
    return kid


@app.route("/kids/<int:kid_id>")
@login_required(*STAFF)
def kid_detail(kid_id):
    kid = get_kid(kid_id)
    xp, done = user_xp(kid_id)
    lessons = lessons_with_status(kid_id)
    codes = {r["lesson_id"]: r["code"] for r in get_db().execute(
        "SELECT lesson_id, code FROM progress WHERE user_id=?", (kid_id,))}
    return render_template("kid_detail.html", kid=kid, xp=xp, done=done, level=level_for(xp),
                           lessons=lessons, codes=codes)


@app.route("/kids/<int:kid_id>/password", methods=["POST"])
@login_required(*STAFF)
def kid_password(kid_id):
    kid = get_kid(kid_id)
    pw = request.form.get("password", "")
    if len(pw) < 4:
        flash("סיסמה של לפחות 4 תווים", "error")
    else:
        db = get_db()
        db.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(pw), kid_id))
        db.commit()
        flash(f"הסיסמה של {kid['display_name']} עודכנה", "success")
    return redirect(url_for("kid_detail", kid_id=kid_id))


@app.route("/kids/<int:kid_id>/delete", methods=["POST"])
@login_required(*STAFF)
def kid_delete(kid_id):
    kid = get_kid(kid_id)
    db = get_db()
    db.execute("DELETE FROM users WHERE id=?", (kid_id,))
    db.commit()
    flash(f"החשבון של {kid['display_name']} נמחק", "success")
    return redirect(url_for("kids"))


# ---------------------------------------------------------------- admin only
@app.route("/teachers", methods=["GET", "POST"])
@login_required("admin")
def teachers():
    db = get_db()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        name = request.form.get("display_name", "").strip()
        pw = request.form.get("password", "")
        if not valid_username(username):
            flash("שם משתמש: 3–30 תווים באנגלית, ספרות או _ . -", "error")
        elif not name:
            flash("צריך שם לתצוגה", "error")
        elif len(pw) < 6:
            flash("למורים – סיסמה של לפחות 6 תווים", "error")
        elif db.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
            flash("שם המשתמש תפוס", "error")
        else:
            db.execute("INSERT INTO users (username,password_hash,display_name,role,created_by,"
                       "created_at) VALUES (?,?,?,?,?,?)",
                       (username, generate_password_hash(pw), name, "teacher",
                        current_user()["id"], now()))
            db.commit()
            flash(f"המורה {name} נוסף/ה 🎉", "success")
        return redirect(url_for("teachers"))
    rows = db.execute("SELECT * FROM users WHERE role='teacher' ORDER BY display_name").fetchall()
    return render_template("teachers.html", teachers=rows)


def get_teacher(tid):
    t = get_db().execute("SELECT * FROM users WHERE id=? AND role='teacher'", (tid,)).fetchone()
    if not t:
        abort(404)
    return t


@app.route("/teachers/<int:tid>/password", methods=["POST"])
@login_required("admin")
def teacher_password(tid):
    t = get_teacher(tid)
    pw = request.form.get("password", "")
    if len(pw) < 6:
        flash("למורים – סיסמה של לפחות 6 תווים", "error")
    else:
        db = get_db()
        db.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(pw), tid))
        db.commit()
        flash(f"הסיסמה של {t['display_name']} עודכנה", "success")
    return redirect(url_for("teachers"))


@app.route("/teachers/<int:tid>/delete", methods=["POST"])
@login_required("admin")
def teacher_delete(tid):
    t = get_teacher(tid)
    db = get_db()
    db.execute("DELETE FROM users WHERE id=?", (tid,))
    db.commit()
    flash(f"המורה {t['display_name']} הוסר/ה", "success")
    return redirect(url_for("teachers"))


@app.route("/groups", methods=["GET", "POST"])
@login_required(*STAFF)
def groups():
    """מורים רואים את הקבוצות; רק המנהל יוצר קבוצות ומשבץ ילדים."""
    db = get_db()
    if request.method == "POST":
        if current_user()["role"] != "admin":
            abort(403)
        action = request.form.get("action")
        if action == "create":
            name = request.form.get("name", "").strip()
            if not name:
                flash("צריך שם לקבוצה", "error")
            elif db.execute("SELECT 1 FROM groups WHERE name=?", (name,)).fetchone():
                flash("כבר יש קבוצה בשם הזה", "error")
            else:
                db.execute("INSERT INTO groups (name, created_at) VALUES (?,?)", (name, now()))
                flash(f"הקבוצה {name} נוצרה", "success")
        elif action == "delete":
            db.execute("DELETE FROM groups WHERE id=?", (request.form.get("group_id"),))
            flash("הקבוצה נמחקה (הילדים נשארו בלי קבוצה)", "success")
        elif action == "assign":
            kid_id = request.form.get("kid_id", type=int)
            gid = request.form.get("group_id") or None
            if gid and not db.execute("SELECT 1 FROM groups WHERE id=?", (gid,)).fetchone():
                abort(400)
            get_kid(kid_id)
            db.execute("UPDATE users SET group_id=? WHERE id=? AND role='kid'", (gid, kid_id))
            flash("השיבוץ נשמר ✔", "success")
        db.commit()
        return redirect(url_for("groups"))
    glist = db.execute("SELECT g.*, (SELECT COUNT(*) FROM users u WHERE u.group_id=g.id) AS n "
                       "FROM groups g ORDER BY g.name").fetchall()
    return render_template("groups.html", groups=glist, kids=all_kids())


# ---------------------------------------------------------------- lessons editor (staff)
LESSON_FIELDS = ["title", "emoji", "content", "example_code", "challenge", "starter_code",
                 "expected_output", "hint"]


@app.route("/lessons")
@login_required(*STAFF)
def lessons_manage():
    rows = get_db().execute(
        "SELECT l.*, (SELECT COUNT(*) FROM progress p JOIN users u ON u.id=p.user_id "
        "WHERE p.lesson_id=l.id AND u.role='kid') AS done FROM lessons l "
        "ORDER BY position, id").fetchall()
    return render_template("lessons_manage.html", lessons=rows)


@app.route("/lessons/new", methods=["GET", "POST"])
@app.route("/lessons/<int:lesson_id>/edit", methods=["GET", "POST"])
@login_required(*STAFF)
def lesson_edit(lesson_id=None):
    db = get_db()
    l = None
    if lesson_id:
        l = db.execute("SELECT * FROM lessons WHERE id=?", (lesson_id,)).fetchone()
        if not l:
            abort(404)
    if request.method == "POST":
        data = {f: request.form.get(f, "").replace("\r\n", "\n").strip() for f in LESSON_FIELDS}
        data["emoji"] = data["emoji"] or "🐍"
        xp = max(10, min(500, request.form.get("xp", 50, type=int) or 50))
        if not data["title"] or not data["content"]:
            flash("חובה כותרת ותוכן", "error")
            return render_template("lesson_edit.html", l=data | {"xp": xp, "id": lesson_id})
        if l:
            db.execute(f"UPDATE lessons SET {', '.join(f + '=?' for f in LESSON_FIELDS)}, xp=? "
                       "WHERE id=?", [data[f] for f in LESSON_FIELDS] + [xp, lesson_id])
        else:
            pos = db.execute("SELECT COALESCE(MAX(position),0)+1 FROM lessons").fetchone()[0]
            db.execute(f"INSERT INTO lessons ({', '.join(LESSON_FIELDS)}, xp, position) "
                       f"VALUES ({', '.join('?' * len(LESSON_FIELDS))}, ?, ?)",
                       [data[f] for f in LESSON_FIELDS] + [xp, pos])
        db.commit()
        flash("השיעור נשמר ✔", "success")
        return redirect(url_for("lessons_manage"))
    return render_template("lesson_edit.html", l=l)


@app.route("/lessons/<int:lesson_id>/move/<direction>", methods=["POST"])
@login_required(*STAFF)
def lesson_move(lesson_id, direction):
    db = get_db()
    rows = db.execute("SELECT id FROM lessons ORDER BY position, id").fetchall()
    ids = [r["id"] for r in rows]
    if lesson_id not in ids:
        abort(404)
    i = ids.index(lesson_id)
    j = i - 1 if direction == "up" else i + 1
    if 0 <= j < len(ids):
        ids[i], ids[j] = ids[j], ids[i]
        for pos, lid in enumerate(ids, 1):
            db.execute("UPDATE lessons SET position=? WHERE id=?", (pos, lid))
        db.commit()
    return redirect(url_for("lessons_manage"))


@app.route("/lessons/<int:lesson_id>/delete", methods=["POST"])
@login_required(*STAFF)
def lesson_delete(lesson_id):
    db = get_db()
    db.execute("DELETE FROM lessons WHERE id=?", (lesson_id,))
    db.commit()
    flash("השיעור נמחק", "success")
    return redirect(url_for("lessons_manage"))


@app.errorhandler(403)
def forbidden(_e):
    return render_template("error.html", code=403, msg="אין לך הרשאה לדף הזה 🙅"), 403


@app.errorhandler(404)
def not_found(_e):
    return render_template("error.html", code=404, msg="הדף לא נמצא 🔍"), 404


@app.errorhandler(400)
def bad_request(e):
    return render_template("error.html", code=400, msg=e.description), 400


init_db()

if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("DEBUG") == "1")
