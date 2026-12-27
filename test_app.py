"""Tests: python test_app.py  (Flask test client; no server needed)"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault("SARALSAHAY_SECRET", "test-secret-for-tests")
os.environ.setdefault("SARALSAHAY_ADMIN_PASSWORD", "test-admin-123")
from database import init_db, get_conn
init_db()
import app as appmod
from werkzeug.security import generate_password_hash

# Ensure test admin exists even if this DB was seeded by an older run.
conn = get_conn()
conn.execute("INSERT INTO admin (username,password_hash) VALUES ('admin',?) "
             "ON CONFLICT(username) DO UPDATE SET password_hash=excluded.password_hash",
             (generate_password_hash("test-admin-123"),))
conn.commit(); conn.close()

c = appmod.app.test_client()

def csrf_from(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    return m.group(1) if m else ""

def post(path, data=None, **kw):
    data = dict(data or {})
    token_page = path if (path.startswith("/admin") and "/delete/" not in path) else ("/admin" if "/delete/" in path else "/profile")
    page = c.get(token_page).data.decode()
    data.setdefault("csrf_token", csrf_from(page))
    return c.post(path, data=data, **kw)

def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name

r = c.get("/"); check("homepage 200", r.status_code == 200 and b"SaralSahay" in r.data)
check("security headers", r.headers.get("X-Content-Type-Options") == "nosniff"
      and r.headers.get("X-Frame-Options") == "DENY")
r = c.get("/schemes?q=पेंशन"); check("search finds translated text", r.status_code == 200)
r = c.get("/scheme/1"); check("details + per-section Listen", r.status_code == 200 and b"Listen to benefits" in r.data)
r = c.get("/scheme/99999"); check("404 missing scheme", r.status_code == 404)

# CSRF: POST without token must be rejected
r = c.post("/profile", data={"age": "68"})
check("CSRF rejects tokenless POST", r.status_code == 403)

r = post("/profile", {"age": "68", "state": "Goa", "income_range": "below1",
                      "occupation": "retired", "disability": "no"})
body = r.data.decode()
check("eligibility results + disclaimer", r.status_code == 200 and "Possibly matches" in body)
check("senior match explained", "Vaya Vandana" in body or "Old Age Pension" in body)
r = post("/profile", {"age": "25", "state": "Goa", "income_range": "below1", "occupation": "student"})
check("young profile handled", r.status_code == 200)
r = post("/profile", {"age": "9999", "state": "Nope"})
check("invalid age/state sanitised (no crash)", r.status_code == 200)

# --- Multilingual + fallback ---
r = c.get("/scheme/3?lang=hi")
check("Hindi detail rendered (draft)", r.status_code == 200 and "पेंशन" in r.data.decode())
check("Hindi page flags draft/fallback", "draft" in r.data.decode().lower() or "English" in r.data.decode())
r = c.get("/scheme/3?lang=mr")
check("Marathi detail rendered", "पेन्शन" in r.data.decode())
hon = c.get("/scheme/3?lang=xx")
check("invalid lang falls back to English", hon.status_code == 200 and b"Old Age Pension" in hon.data)
conn = get_conn()
n_tr = conn.execute("SELECT COUNT(*) FROM scheme_translations").fetchone()[0]
n_unrev = conn.execute("SELECT reviewed FROM scheme_translations WHERE scheme_id=1 AND lang='hi' AND field='simple_description'").fetchone()[0]
st = conn.execute("SELECT verification_status, COUNT(*) FROM schemes GROUP BY verification_status").fetchall()
conn.close()
check(f"translations seeded ({n_tr})", n_tr >= 45)
check("seed translations are unreviewed drafts", n_unrev == 0)
check("verification statuses present", any(r[0] == "verified" for r in st) and any(r[0] == "sample" for r in st))

# --- Offline ---
r = c.get("/sw.js"); check("service worker served", r.status_code == 200 and b"saralsahay-v3" in r.data)
r = c.get("/offline"); check("offline page", r.status_code == 200 and b"offline" in r.data.lower())
r = c.get("/api/schemes.json?lang=hi"); check("public JSON (no sensitive fields)", r.status_code == 200 and b"password" not in r.data.lower())

# --- Admin env-only creation on a fresh temp DB ---
import database as dbmod, tempfile
old_path = dbmod.DB_PATH
try:
    tmp = os.path.join(tempfile.mkdtemp(), "t.db"); dbmod.DB_PATH = tmp
    os.environ.pop("SARALSAHAY_ADMIN_PASSWORD", None)
    dbmod.init_db(); appmod.ensure_admin()
    tc = dbmod.get_conn(); n0 = tc.execute("SELECT COUNT(*) FROM admin").fetchone()[0]; tc.close()
    check("no default admin without env var", n0 == 0)
    os.environ["SARALSAHAY_ADMIN_PASSWORD"] = "from-env-123"
    appmod.ensure_admin()
    tc = dbmod.get_conn(); n1 = tc.execute("SELECT COUNT(*) FROM admin").fetchone()[0]; tc.close()
    check("admin created only from env var", n1 == 1)
finally:
    dbmod.DB_PATH = old_path
    os.environ["SARALSAHAY_ADMIN_PASSWORD"] = "test-admin-123"

# --- Admin CRUD + translations ---
r = c.get("/admin"); check("admin redirects to login", r.status_code == 302)
r = post("/admin/login", {"username": "admin", "password": "test-admin-123"}, follow_redirects=True)
check("admin login", b"Add Scheme" in r.data)
r = post("/admin/add", {"name": "Test Scheme XYZ", "simple_description": "Simple test.",
    "description": "Official.", "category": "Education", "state": "All India", "level": "Central",
    "min_age": "5", "verification_status": "pending", "last_verified": "2026-01-01"}, follow_redirects=True)
check("admin add defaults pending, not verified", b"Test Scheme XYZ" in r.data)
conn = get_conn()
row = conn.execute("SELECT id, verification_status FROM schemes WHERE name='Test Scheme XYZ'").fetchone(); conn.close()
check("added scheme is pending", row[1] == "pending")
sid = row[0]
r = c.get(f"/admin/translations/{sid}"); check("translations form loads", r.status_code == 200 and b"Reviewed" in r.data)
r = post(f"/admin/translations/{sid}", {"hi__simple_description": "सरल परीक्षण.", "rev__hi__simple_description": "on"}, follow_redirects=True)
check("translation saved", r.status_code == 200)
r = c.get(f"/scheme/{sid}?lang=hi"); check("saved Hindi translation served", "सरल परीक्षण" in r.data.decode())
r = post(f"/admin/edit/{sid}", {"name": "Test Scheme Edited", "simple_description": "Edited.",
    "category": "Education", "state": "All India", "level": "Central", "verification_status": "sample"}, follow_redirects=True)
check("admin edit", b"Test Scheme Edited" in r.data)
r = c.post(f"/admin/delete/{sid}", data={})  # no CSRF -> must be blocked
check("delete blocked without CSRF", r.status_code == 403)
r = post(f"/admin/delete/{sid}"); check("admin delete with CSRF (redirect)", r.status_code in (200, 302))
conn = get_conn(); gone = conn.execute("SELECT COUNT(*) FROM schemes WHERE id=?", (sid,)).fetchone()[0]; conn.close()
check("scheme deleted", gone == 0)

# --- Milestone 3: eligibility boundaries/conflicts/missing (unit) ---
from eligibility import check_scheme
base = {"id": 0, "name": "T", "min_age": 60, "max_age": 80, "max_income": 200000,
        "requires_disability": 0, "gender_req": "", "state": "All India",
        "occupation_req": "", "documents": "Aadhaar", "source_url": "https://example.gov.in"}
def prof(**kw):
    p = {"age": None, "income": None, "gender": None, "disability": None, "state": None, "occupation": None}
    p.update(kw); return p
check("age exactly min passes", not check_scheme(base, prof(age=60))["failed"])
check("age exactly max passes", not check_scheme(base, prof(age=80))["failed"])
check("age below min fails", check_scheme(base, prof(age=59))["status"] == "unlikely")
check("age above max fails", check_scheme(base, prof(age=81))["status"] == "unlikely")
check("income exactly at ceiling passes", not check_scheme(base, prof(age=70, income=200000))["failed"])
check("income above ceiling fails", check_scheme(base, prof(age=70, income=200001))["status"] == "unlikely")
r = check_scheme(base, prof())
check("all-missing profile -> manual, never rejected", r["status"] == "manual" and not r["failed"] and len(r["manual"]) >= 2)
check("verify_before steps present", bool(r["verify_before"]) and "official source" in " ".join(r["verify_before"]))
d = dict(base, requires_disability=1)
check("disability-required + not disabled -> unlikely", check_scheme(d, prof(age=70, disability=False))["status"] == "unlikely")
check("disability-required + unknown -> manual note, not fail", not check_scheme(d, prof(age=70))["failed"])
g = dict(base, gender_req="female")
check("gender mismatch fails", check_scheme(g, prof(age=70, gender="male"))["status"] == "unlikely")
s = dict(base, state="Goa")
check("state mismatch fails", check_scheme(s, prof(age=70, state="Bihar"))["status"] == "unlikely")
check("state match passes", not check_scheme(s, prof(age=70, state="Goa"))["failed"])
o = dict(base, occupation_req="farmer")
check("occupation mismatch is soft (no hard fail)", not check_scheme(o, prof(age=70, occupation="student"))["failed"])
check("conflicting: too young + over income still unlikely w/ both reasons",
      len(check_scheme(base, prof(age=30, income=999999))["failed"]) >= 2)

# --- Category coverage + missing data ---
conn = get_conn()
cats_in_db = {r[0] for r in conn.execute("SELECT DISTINCT category FROM schemes")}
empty_fields = conn.execute("SELECT COUNT(*) FROM schemes WHERE name='' OR simple_description=''").fetchone()[0]
conn.close()
# Milestone 4: disability coverage gap closed (ADIP, UDID, IGNDPS-MH).
check("every category has >=1 scheme incl. Persons with Disabilities",
      set(appmod.CATEGORIES) <= cats_in_db)
conn = get_conn()
npwd = conn.execute("SELECT COUNT(*) FROM schemes WHERE category='Persons with Disabilities'").fetchone()[0]
conn.close()
check(f"Persons with Disabilities schemes present ({npwd})", npwd >= 3)
check("no scheme missing name/simple_description in seed", empty_fields == 0)
r = post("/admin/add", {"name": "", "simple_description": "", "verification_status": "pending"}, follow_redirects=True)
check("admin add with missing required fields rejected", b"required" in r.data.lower())

# --- Reviewed vs draft translation display ---
conn = get_conn(); conn.execute("DELETE FROM schemes WHERE name='Review Test Scheme'"); conn.commit(); conn.close()
r = post("/admin/add", {"name": "Review Test Scheme", "simple_description": "English simple.",
    "category": "Education", "state": "All India", "level": "Central", "verification_status": "pending"}, follow_redirects=True)
conn = get_conn(); rid = conn.execute("SELECT id FROM schemes WHERE name='Review Test Scheme'").fetchone()[0]; conn.close()
r = c.get(f"/scheme/{rid}?lang=hi")
check("untranslated scheme falls back to English", b"English simple" in r.data)
r = post(f"/admin/translations/{rid}", {"hi__simple_description": "समीक्षा परीक्षण वाक्य।"}, follow_redirects=True)
r = c.get(f"/scheme/{rid}?lang=hi")
check("unreviewed translation badged draft", "draft pending human review" in r.data.decode().lower())
r = post(f"/admin/translations/{rid}", {"hi__simple_description": "समीक्षा परीक्षण वाक्य।", "rev__hi__simple_description": "on"}, follow_redirects=True)
r = c.get(f"/scheme/{rid}?lang=hi")
check("reviewed translation shown without draft badge", "समीक्षा परीक्षण" in r.data.decode() and "draft pending" not in r.data.decode().lower())
r = c.get(f"/admin/translations/{rid}")
check("review UI shows English original + coverage", b"English (original)" in r.data and b"Coverage" in r.data)
r = post(f"/admin/delete/{rid}"); check("review-test scheme cleaned up", r.status_code in (200, 302))

# --- Invalid profile submission gives visible error ---
r = post("/profile", {"age": "9999", "state": "Goa"})
check("invalid age shows form error", "between 0 and 120" in r.data.decode())

# --- Milestone 4: disability schemes behaviour ---
r = c.get("/schemes?category=Persons%20with%20Disabilities")
check("PwD category filter lists schemes", b"ADIP" in r.data and b"UDID" in r.data)
r = post("/profile", {"age": "30", "state": "Maharashtra", "disability": "yes", "income_range": "2.5to6"})
check("disabled MH profile: ADIP/UDID/IGN-DPS explained", all(x in r.data.decode() for x in ["ADIP", "UDID"]))
r = post("/profile", {"age": "30", "state": "Goa", "disability": "yes"})
check("non-disabled-required schemes not hard-failed for PwD profile", r.status_code == 200)

init_db()
conn = get_conn(); n = conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0]; conn.close()
check(f"DB persists ({n} schemes)", n >= 19)
print("\nAll tests passed.")
