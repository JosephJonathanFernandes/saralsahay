"""SaralSahay - Simplified Government Scheme Finder (Flask + SQLite).

Run:  pip install -r requirements.txt  &&  python app.py
Open: http://127.0.0.1:5000
Admin: set SARALSAHAY_ADMIN_PASSWORD before first run (no default account
       is created without it). Set SARALSAHAY_SECRET for a stable secret key.
Language: ?lang=en|hi|mr|kok or the ss-lang cookie; English fallback is
shown whenever a translation is missing (and flagged in the UI).
"""
import os
import re
import secrets
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, abort, g, make_response, send_from_directory)
from werkzeug.security import generate_password_hash, check_password_hash

from database import get_conn, init_db
from eligibility import check_scheme

app = Flask(__name__)
_secret = os.environ.get("SARALSAHAY_SECRET")
if not _secret:
    _secret = secrets.token_hex(32)  # ephemeral: sessions reset on restart
    print("WARNING: SARALSAHAY_SECRET not set - using a random per-run secret.")
app.secret_key = _secret
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=os.environ.get("SARALSAHAY_HTTPS") == "1",
                  MAX_CONTENT_LENGTH=1_000_000)

LANGS = ["en", "hi", "mr", "kok"]
TRANS_FIELDS = ["name", "simple_description", "eligibility", "benefits", "how_to_apply"]
VERIFICATION_STATUSES = ["verified", "pending", "sample"]
CATEGORIES = ["Senior Citizens", "Persons with Disabilities", "Education",
              "Healthcare", "Women", "Farmers", "Employment", "Housing",
              "Financial Assistance"]
STATES = ["Andhra Pradesh", "Assam", "Bihar", "Delhi", "Goa", "Gujarat",
          "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Punjab",
          "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh",
          "West Bengal", "Other"]

FIELDS = ["name", "department", "description", "simple_description",
          "eligibility", "benefits", "documents", "how_to_apply", "apply_url",
          "source_url", "level", "state", "category", "target",
          "min_age", "max_age", "max_income", "requires_disability",
          "gender_req", "occupation_req", "last_verified", "verified",
          "verification_status"]

STATUS_LABEL = {"verified": "Verified source", "pending": "Pending verification",
                "sample": "Sample / unverified"}


# ---------------- Security (CSRF + headers + validation) ----------------
def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


@app.context_processor
def inject_globals():
    return {"csrf_token": csrf_token, "lang": getattr(g, "lang", "en"),
            "status_label": STATUS_LABEL}


@app.before_request
def _csrf_and_lang():
    # Language: explicit ?lang= wins, then cookie, then English.
    lang = request.args.get("lang") or request.cookies.get("ss-lang") or "en"
    g.lang = lang if lang in LANGS else "en"
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not sent or not secrets.compare_digest(sent, session.get("csrf", "")):
            abort(403, "Invalid or missing security token. Please reload the page and try again.")


@app.after_request
def _set_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "same-origin")
    if request.args.get("lang") in LANGS:
        resp.set_cookie("ss-lang", request.args["lang"], max_age=60 * 60 * 24 * 365,
                        httponly=False, samesite="Lax")  # JS also reads this cookie
    return resp


def clean_text(v, limit=4000):
    v = (v or "").strip()
    v = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", v)
    return v[:limit]


def clean_url(v):
    v = clean_text(v, 500)
    if v and not re.match(r"^https?://", v, re.I):
        return ""
    return v


# ---------------- Admin account (env-only, no default) ----------------
def ensure_admin():
    conn = get_conn()
    try:
        if conn.execute("SELECT COUNT(*) FROM admin").fetchone()[0] == 0:
            pw = os.environ.get("SARALSAHAY_ADMIN_PASSWORD", "")
            if not pw:
                print("WARNING: no admin exists and SARALSAHAY_ADMIN_PASSWORD is not set - "
                      "no admin account created. Set the env var, then restart.")
                return
            conn.execute("INSERT INTO admin (username,password_hash) VALUES (?,?)",
                         ("admin", generate_password_hash(pw)))
            conn.commit()
    finally:
        conn.close()


# ---------------- Localization ----------------
def localize(row, conn, lang):
    """Return scheme as dict, overlaying translations for `lang` where present.
    Missing fields keep English and are listed in _fallback_fields (UI flags them).
    Translation review state is exposed via _unreviewed."""
    if row is None:
        return None
    d = dict(row)
    d.setdefault("verification_status",
                 "verified" if d.get("verified") else "sample")
    d["_fallback_fields"] = []
    d["_unreviewed"] = False
    d["_lang"] = lang
    if lang == "en":
        return d
    trows = conn.execute(
        "SELECT field, value, reviewed FROM scheme_translations WHERE scheme_id=? AND lang=?",
        (d["id"], lang)).fetchall()
    tmap = {t["field"]: t for t in trows}
    for f in TRANS_FIELDS:
        t = tmap.get(f)
        if t and t["value"].strip():
            d[f] = t["value"]
            if not t["reviewed"]:
                d["_unreviewed"] = True
        else:
            d["_fallback_fields"].append(f)
    return d


def localize_many(rows, lang):
    conn = get_conn()
    out = [localize(r, conn, lang) for r in rows]
    conn.close()
    return out


def query_schemes(q="", category="", state="", target="", lang="en"):
    q = clean_text(q, 100)
    conn = get_conn()
    sql = "SELECT DISTINCT s.* FROM schemes s WHERE 1=1"
    args = []
    if q:
        sql += (" AND (s.name LIKE ? OR s.simple_description LIKE ? OR s.department LIKE ?"
                " OR EXISTS (SELECT 1 FROM scheme_translations t WHERE t.scheme_id=s.id AND t.value LIKE ?))")
        args += [f"%{q}%"] * 4
    if category:
        sql += " AND s.category=?"
        args.append(category)
    if state:
        sql += " AND (s.state=? OR s.state='All India')"
        args.append(state)
    if target:
        sql += " AND s.target LIKE ?"
        args.append(f"%{target}%")
    sql += " ORDER BY s.name"
    rows = conn.execute(sql, args).fetchall()
    out = [localize(r, conn, lang) for r in rows]
    conn.close()
    return out


def get_scheme(sid, lang="en"):
    conn = get_conn()
    row = conn.execute("SELECT * FROM schemes WHERE id=?", (sid,)).fetchone()
    out = localize(row, conn, lang) if row else None
    conn.close()
    return out


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return f(*a, **kw)
    return wrapper


# ---------------- Public pages ----------------
@app.route("/")
def index():
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0]
    conn.close()
    with_lang = {c: url_for("schemes", category=c, lang=g.lang) for c in CATEGORIES}
    return render_template("index.html", total=total, categories=CATEGORIES,
                           category_urls=with_lang)


@app.route("/schemes")
def schemes():
    rows = query_schemes(request.args.get("q", ""), request.args.get("category", ""),
                         request.args.get("state", ""), request.args.get("target", ""),
                         lang=g.lang)
    return render_template("schemes.html", schemes=rows, categories=CATEGORIES,
                           states=STATES, args=request.args)


@app.route("/scheme/<int:sid>")
def scheme_details(sid):
    row = get_scheme(sid, lang=g.lang)
    if not row:
        abort(404)
    return render_template("scheme_details.html", s=row)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        def to_int(v, lo, hi):
            try:
                n = int(v)
                return n if lo <= n <= hi else None
            except (TypeError, ValueError):
                return None
        income_map = {"below1": 100000, "1to2.5": 250000, "2.5to6": 600000,
                      "6to12": 1200000, "above12": None}
        occupation = request.form.get("occupation", "")
        if occupation not in ("farmer", "student", "self-employed", "salaried",
                              "daily-wage", "homemaker", "retired", "unemployed", "other", ""):
            occupation = "other"
        state = request.form.get("state", "")
        if state and state not in STATES:
            state = ""
        # Form-error feedback (results still shown; bad values treated as unknown)
        _age_raw = (request.form.get("age") or "").strip()
        if _age_raw and to_int(_age_raw, 0, 120) is None:
            flash("Age: please enter a number between 0 and 120, or leave it blank. We treated age as unknown.", "warning")
        _state_raw = request.form.get("state", "")
        if _state_raw and _state_raw not in STATES:
            flash("State: please pick a state from the list, or leave it blank. We treated state as unknown.", "warning")
        profile_data = {
            "age": to_int(request.form.get("age"), 0, 120),
            "income": income_map.get(request.form.get("income_range", "")),
            "gender": request.form.get("gender", "") or None,
            "disability": (request.form.get("disability") == "yes") if request.form.get("disability") else None,
            "state": state or None,
            "occupation": occupation or None,
        }
        conn = get_conn()
        all_schemes = conn.execute("SELECT * FROM schemes ORDER BY name").fetchall()
        results = []
        for s in all_schemes:
            loc = localize(s, conn, g.lang)
            r = check_scheme(loc, profile_data)
            results.append(r)
        conn.close()
        order = {"likely": 0, "manual": 1, "unlikely": 2}
        results.sort(key=lambda r: order[r["status"]])
        return render_template("results.html", results=results, profile=profile_data)
    return render_template("profile.html", states=STATES)


# ---------------- Offline / PWA ----------------
@app.route("/sw.js")
def service_worker():
    resp = send_from_directory(os.path.join(app.root_path, "static"), "sw.js",
                               mimetype="application/javascript")
    resp.headers["Service-Worker-Allowed"] = "/"
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@app.route("/offline")
def offline():
    return render_template("offline.html")


@app.route("/api/schemes.json")
def schemes_json():
    """Small public JSON cache source for the service worker / offline use.
    Contains only public scheme text - never profile/admin data."""
    rows = query_schemes(lang=g.lang)
    public = [{k: r[k] for k in ("id", "name", "simple_description", "category",
                                 "state", "target", "verification_status",
                                 "last_verified", "source_url")}
              for r in rows]
    resp = make_response({"lang": g.lang, "count": len(public), "schemes": public})
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


# ---------------- Admin ----------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        conn = get_conn()
        row = conn.execute("SELECT * FROM admin WHERE username=?",
                           (clean_text(request.form.get("username", ""), 100),)).fetchone()
        conn.close()
        if row and check_password_hash(row["password_hash"], request.form.get("password", "")):
            session["admin"] = row["username"]
            session["csrf"] = secrets.token_urlsafe(32)  # rotate on privilege change
            return redirect(url_for("admin_dashboard"))
        flash("Wrong username or password", "danger")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


def scheme_from_form():
    data = {}
    for f in FIELDS:
        raw = request.form.get(f, "")
        if f in ("min_age", "max_age"):
            data[f] = int(raw) if raw.strip().isdigit() and 0 <= int(raw) <= 130 else None
        elif f == "max_income":
            data[f] = int(raw) if raw.strip().isdigit() else None
        elif f in ("requires_disability", "verified"):
            data[f] = 1 if raw else 0
        elif f in ("apply_url", "source_url"):
            data[f] = clean_url(raw)
        elif f == "verification_status":
            data[f] = raw if raw in VERIFICATION_STATUSES else "pending"
        elif f in ("level", "gender_req", "category", "state"):
            data[f] = clean_text(raw, 100)
        else:
            data[f] = clean_text(raw)
    # Keep legacy flag consistent with the explicit status
    data["verified"] = 1 if data.get("verification_status") == "verified" else 0
    data["last_verified"] = clean_text(data.get("last_verified", ""), 20)
    return data


@app.route("/admin")
@login_required
def admin_dashboard():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM schemes ORDER BY name").fetchall()
    conn.close()
    return render_template("admin_dashboard.html", schemes=[dict(r) for r in rows],
                           status_label=STATUS_LABEL)


@app.route("/admin/add", methods=["GET", "POST"])
@login_required
def add_scheme():
    if request.method == "POST":
        d = scheme_from_form()
        if not d["name"] or not d["simple_description"]:
            flash("Scheme name and simple description are required.", "danger")
            return redirect(url_for("add_scheme"))
        conn = get_conn()
        conn.execute(
            f"INSERT INTO schemes ({','.join(FIELDS)}) VALUES ({','.join('?'*len(FIELDS))})",
            [d[f] for f in FIELDS])
        conn.commit(); conn.close()
        flash("Scheme added", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("scheme_form.html", s=None, categories=CATEGORIES,
                           states=STATES, statuses=VERIFICATION_STATUSES)


@app.route("/admin/edit/<int:sid>", methods=["GET", "POST"])
@login_required
def edit_scheme(sid):
    conn = get_conn()
    row = conn.execute("SELECT * FROM schemes WHERE id=?", (sid,)).fetchone()
    conn.close()
    if not row:
        abort(404)
    if request.method == "POST":
        d = scheme_from_form()
        conn = get_conn()
        conn.execute(
            f"UPDATE schemes SET {','.join(f+'=?' for f in FIELDS)} WHERE id=?",
            [d[f] for f in FIELDS] + [sid])
        conn.commit(); conn.close()
        flash("Scheme updated", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("scheme_form.html", s=dict(row), categories=CATEGORIES,
                           states=STATES, statuses=VERIFICATION_STATUSES)


@app.route("/admin/delete/<int:sid>", methods=["POST"])
@login_required
def delete_scheme(sid):
    conn = get_conn()
    conn.execute("DELETE FROM schemes WHERE id=?", (sid,))
    conn.commit(); conn.close()
    flash("Scheme deleted", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/translations/<int:sid>", methods=["GET", "POST"])
@login_required
def edit_translations(sid):
    """Review/edit draft translations. reviewed=1 is set only via the
    explicit 'I reviewed this' checkbox for that field."""
    conn = get_conn()
    scheme = conn.execute("SELECT * FROM schemes WHERE id=?", (sid,)).fetchone()
    if not scheme:
        conn.close()
        abort(404)
    if request.method == "POST":
        for lang in ("hi", "mr", "kok"):
            for field in TRANS_FIELDS:
                key = f"{lang}__{field}"
                value = clean_text(request.form.get(key, ""))
                reviewed = 1 if request.form.get(f"rev__{key}") else 0
                if value:
                    conn.execute(
                        """INSERT INTO scheme_translations (scheme_id,lang,field,value,reviewed)
                           VALUES (?,?,?,?,?)
                           ON CONFLICT(scheme_id,lang,field)
                           DO UPDATE SET value=excluded.value, reviewed=excluded.reviewed""",
                        (sid, lang, field, value, reviewed))
                else:
                    conn.execute("DELETE FROM scheme_translations WHERE scheme_id=? AND lang=? AND field=?",
                                 (sid, lang, field))
        conn.commit(); conn.close()
        flash("Translations saved. Unchecked fields stay marked as draft/unreviewed.", "success")
        return redirect(url_for("edit_translations", sid=sid))
    existing = {(t["lang"], t["field"]): t for t in conn.execute(
        "SELECT * FROM scheme_translations WHERE scheme_id=?", (sid,))}
    conn.close()
    coverage = {}
    for lang in ("hi", "mr", "kok"):
        present = [f for f in TRANS_FIELDS if (lang, f) in existing and existing[(lang, f)]["value"].strip()]
        reviewed = [f for f in present if existing[(lang, f)]["reviewed"]]
        coverage[lang] = {"translated": len(present), "total": len(TRANS_FIELDS),
                          "reviewed": len(reviewed),
                          "missing": [f for f in TRANS_FIELDS if f not in present],
                          "draft": [f for f in present if f not in reviewed]}
    return render_template("translations_form.html", s=dict(scheme),
                           langs=["hi", "mr", "kok"], fields=TRANS_FIELDS,
                           existing=existing, coverage=coverage)


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


init_db()
ensure_admin()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
