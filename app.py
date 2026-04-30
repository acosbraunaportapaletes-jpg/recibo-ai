"""ReciboAI — Flask + SQLite + htmx MVP."""
import os
import io
import csv
import json
import base64
import sqlite3
import secrets
from datetime import datetime, date
from functools import wraps
from pathlib import Path

from flask import (
    Flask, request, session, redirect, url_for, render_template,
    g, flash, jsonify, abort, Response, send_from_directory
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ---------- config ----------
BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ.get("SECRET_KEY", secrets.token_hex(32))
DATABASE_URL = os.environ.get("DATABASE_URL", str(BASE_DIR / "recibo.db"))
UPLOAD_DIR = Path(os.environ.get("UPLOAD_DIR", str(BASE_DIR / "uploads")))
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "")
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp", "pdf", "gif"}
FREE_LIMIT = 10

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_CATEGORIES = [
    "Alimentação", "Software/SaaS", "Transporte", "Material de escritório",
    "Hospedagem/Cloud", "Marketing", "Serviços profissionais",
    "Equipamentos", "Combustível", "Telefonia/Internet", "Outros",
]

CATEGORY_KEYWORDS = {
    "Alimentação":            ["restaurante", "lanchonete", "padaria", "ifood", "uber eats", "rappi", "pizzaria", "bar", "café", "cafe", "supermercado"],
    "Software/SaaS":          ["github", "google", "aws", "amazon web", "azure", "openai", "anthropic", "notion", "figma", "linear", "vercel", "netlify", "stripe", "saas", "software"],
    "Transporte":             ["uber", "99", "taxi", "metrô", "metro", "ônibus", "passagem", "rodoviária", "latam", "gol", "azul"],
    "Material de escritório": ["kalunga", "papelaria", "escritório", "caneta", "papel"],
    "Hospedagem/Cloud":       ["digitalocean", "linode", "hetzner", "cloudflare", "hostgator", "godaddy", "registro.br"],
    "Marketing":              ["google ads", "meta ads", "facebook", "instagram ads", "anúncio"],
    "Serviços profissionais": ["advogado", "contador", "consultoria", "freelance", "freelancer"],
    "Equipamentos":           ["dell", "apple", "macbook", "monitor", "teclado", "mouse", "notebook", "kabum"],
    "Combustível":            ["posto", "shell", "ipiranga", "petrobras", "br mania", "gasolina", "etanol", "diesel"],
    "Telefonia/Internet":     ["vivo", "claro", "tim", "oi", "net", "internet", "celular"],
}


# ---------- app ----------
app = Flask(__name__)
app.config.update(
    SECRET_KEY=SECRET_KEY,
    MAX_CONTENT_LENGTH=16 * 1024 * 1024,
)


# ---------- db ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE_URL)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    con = sqlite3.connect(DATABASE_URL)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            plan TEXT NOT NULL DEFAULT 'free',
            recibos_mes INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NULL REFERENCES users(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            is_default INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            file_path TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            vendor TEXT,
            cnpj TEXT,
            issued_at TEXT,
            total_cents INTEGER,
            category_id INTEGER NULL REFERENCES categories(id) ON DELETE SET NULL,
            raw_json TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS receipt_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_id INTEGER NOT NULL REFERENCES receipts(id) ON DELETE CASCADE,
            category_id INTEGER NULL REFERENCES categories(id) ON DELETE SET NULL,
            description TEXT,
            amount_cents INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS vendor_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            vendor_key TEXT NOT NULL,
            category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
            UNIQUE(user_id, vendor_key)
        );
    """)
    cur.execute("SELECT COUNT(*) AS c FROM categories WHERE is_default = 1")
    if cur.fetchone()["c"] == 0:
        cur.executemany(
            "INSERT INTO categories (user_id, name, is_default) VALUES (NULL, ?, 1)",
            [(n,) for n in DEFAULT_CATEGORIES],
        )
    con.commit()
    con.close()


# ---------- auth helpers ----------
def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    row = get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    return row


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            if request.headers.get("HX-Request"):
                resp = Response("", status=401)
                resp.headers["HX-Redirect"] = url_for("index")
                return resp
            return redirect(url_for("index"))
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_user():
    return {"user": current_user()}


# ---------- domain helpers ----------
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


def get_user_categories(user_id: int):
    return get_db().execute(
        "SELECT * FROM categories WHERE is_default = 1 OR user_id = ? ORDER BY name",
        (user_id,),
    ).fetchall()


def find_category_id(user_id: int, name: str):
    row = get_db().execute(
        "SELECT id FROM categories WHERE name = ? AND (is_default = 1 OR user_id = ?) LIMIT 1",
        (name, user_id),
    ).fetchone()
    return row["id"] if row else None


def vendor_key(vendor: str) -> str:
    return (vendor or "").strip().lower()[:64]


def categorize_heuristic(text: str) -> str:
    t = (text or "").lower()
    for cat, keywords in CATEGORY_KEYWORDS.items():
        if any(k in t for k in keywords):
            return cat
    return "Outros"


def categorize_for_user(user_id: int, vendor: str, blob_text: str) -> int:
    db = get_db()
    vk = vendor_key(vendor)
    if vk:
        row = db.execute(
            "SELECT category_id FROM vendor_memory WHERE user_id = ? AND vendor_key = ?",
            (user_id, vk),
        ).fetchone()
        if row:
            return row["category_id"]
    name = categorize_heuristic(blob_text)
    cid = find_category_id(user_id, name) or find_category_id(user_id, "Outros")
    return cid


def remember_vendor_category(user_id: int, vendor: str, category_id: int):
    vk = vendor_key(vendor)
    if not vk or not category_id:
        return
    db = get_db()
    db.execute(
        "INSERT INTO vendor_memory (user_id, vendor_key, category_id) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, vendor_key) DO UPDATE SET category_id = excluded.category_id",
        (user_id, vk, category_id),
    )
    db.commit()


def parse_brl_amount(s) -> int:
    if s is None:
        return 0
    if isinstance(s, (int, float)):
        return int(round(float(s) * 100))
    s = str(s).strip().replace("R$", "").replace(" ", "")
    if not s:
        return 0
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return int(round(float(s) * 100))
    except ValueError:
        return 0


def cents_to_brl(c: int) -> str:
    c = c or 0
    return f"R$ {c/100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


app.jinja_env.filters["brl"] = cents_to_brl


# ---------- IA extraction ----------
def extract_with_anthropic(file_path: Path) -> dict:
    """Call Claude Vision to extract structured data. Falls back to stub."""
    if not ANTHROPIC_API_KEY:
        return _stub_extraction(file_path)
    try:
        import anthropic
    except ImportError:
        return _stub_extraction(file_path)

    ext = file_path.suffix.lower().lstrip(".")
    if ext not in {"png", "jpg", "jpeg", "webp", "gif"}:
        return _stub_extraction(file_path)

    media_type = {
        "jpg": "image/jpeg", "jpeg": "image/jpeg",
        "png": "image/png", "webp": "image/webp", "gif": "image/gif",
    }[ext]

    with open(file_path, "rb") as f:
        b64 = base64.standard_b64encode(f.read()).decode()

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    prompt = (
        "Extraia os dados deste recibo/nota fiscal brasileiro e devolva APENAS JSON "
        "válido com os campos: vendor (string), cnpj (string ou null), "
        "issued_at (YYYY-MM-DD ou null), total (number em reais), "
        "items (array de {description, amount}). Sem texto fora do JSON."
    )
    try:
        msg = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image", "source": {
                        "type": "base64", "media_type": media_type, "data": b64,
                    }},
                    {"type": "text", "text": prompt},
                ],
            }],
        )
        text = "".join(b.text for b in msg.content if getattr(b, "type", None) == "text").strip()
        if text.startswith("```"):
            text = text.strip("`")
            if text.lower().startswith("json"):
                text = text[4:]
        data = json.loads(text)
        data.setdefault("vendor", None)
        data.setdefault("cnpj", None)
        data.setdefault("issued_at", None)
        data.setdefault("total", 0)
        data.setdefault("items", [])
        return data
    except Exception as e:
        app.logger.warning("anthropic extract failed: %s", e)
        return _stub_extraction(file_path)


def _stub_extraction(file_path: Path) -> dict:
    """Deterministic placeholder when no API key is available."""
    name = file_path.stem.lower()
    vendor = "Fornecedor (extração manual)"
    if "uber" in name: vendor = "Uber"
    elif "ifood" in name: vendor = "iFood"
    elif "github" in name: vendor = "GitHub"
    elif "aws" in name: vendor = "Amazon Web Services"
    return {
        "vendor": vendor,
        "cnpj": None,
        "issued_at": date.today().isoformat(),
        "total": 0,
        "items": [],
        "_stub": True,
    }


# ---------- routes ----------
@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/signup", methods=["POST"])
def signup():
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""
    if not email or len(password) < 6:
        flash("Email válido e senha de 6+ caracteres são obrigatórios.", "error")
        return redirect(url_for("index"))
    db = get_db()
    if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        flash("Email já cadastrado.", "error")
        return redirect(url_for("index"))
    cur = db.execute(
        "INSERT INTO users (email, password_hash) VALUES (?, ?)",
        (email, generate_password_hash(password)),
    )
    db.commit()
    session["user_id"] = cur.lastrowid
    return redirect(url_for("dashboard"))


@app.route("/login", methods=["POST"])
def login():
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""
    row = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if not row or not check_password_hash(row["password_hash"], password):
        flash("Credenciais inválidas.", "error")
        return redirect(url_for("index"))
    session["user_id"] = row["id"]
    return redirect(url_for("dashboard"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/app")
@login_required
def dashboard():
    user = current_user()
    db = get_db()
    month = request.args.get("month") or datetime.utcnow().strftime("%Y-%m")
    q = (request.args.get("q") or "").strip()

    sql = """
        SELECT r.*, c.name AS category_name
        FROM receipts r
        LEFT JOIN categories c ON c.id = r.category_id
        WHERE r.user_id = ?
          AND substr(COALESCE(r.issued_at, r.created_at), 1, 7) = ?
    """
    params = [user["id"], month]
    if q:
        sql += " AND (LOWER(r.vendor) LIKE ? OR r.cnpj LIKE ?)"
        params += [f"%{q.lower()}%", f"%{q}%"]
    sql += " ORDER BY COALESCE(r.issued_at, r.created_at) DESC, r.id DESC"

    receipts = db.execute(sql, params).fetchall()

    totals = db.execute("""
        SELECT COALESCE(c.name, 'Sem categoria') AS name,
               SUM(COALESCE(r.total_cents, 0)) AS total
        FROM receipts r
        LEFT JOIN categories c ON c.id = r.category_id
        WHERE r.user_id = ?
          AND substr(COALESCE(r.issued_at, r.created_at), 1, 7) = ?
        GROUP BY COALESCE(c.name, 'Sem categoria')
        ORDER BY total DESC
    """, (user["id"], month)).fetchall()

    grand_total = sum((r["total_cents"] or 0) for r in receipts)
    categories = get_user_categories(user["id"])

    return render_template(
        "dashboard.html",
        receipts=receipts, totals=totals, grand_total=grand_total,
        categories=categories, month=month, q=q,
    )


@app.route("/receipts/upload", methods=["POST"])
@login_required
def upload_receipt():
    user = current_user()
    if user["plan"] == "free" and (user["recibos_mes"] or 0) >= FREE_LIMIT:
        flash(f"Limite de {FREE_LIMIT} recibos no plano Free atingido. Faça upgrade.", "error")
        return redirect(url_for("dashboard"))

    f = request.files.get("file")
    if not f or not f.filename:
        flash("Selecione um arquivo.", "error")
        return redirect(url_for("dashboard"))
    if not allowed_file(f.filename):
        flash("Formato não suportado.", "error")
        return redirect(url_for("dashboard"))

    user_dir = UPLOAD_DIR / str(user["id"])
    user_dir.mkdir(parents=True, exist_ok=True)
    safe = secure_filename(f.filename)
    final_name = f"{int(datetime.utcnow().timestamp())}_{safe}"
    path = user_dir / final_name
    f.save(path)

    db = get_db()
    cur = db.execute(
        "INSERT INTO receipts (user_id, file_path, status) VALUES (?, ?, 'processing')",
        (user["id"], str(path.relative_to(BASE_DIR))),
    )
    receipt_id = cur.lastrowid
    db.commit()

    data = extract_with_anthropic(path)
    blob = " ".join([
        str(data.get("vendor") or ""),
        " ".join((it.get("description") or "") for it in (data.get("items") or [])),
    ])
    cat_id = categorize_for_user(user["id"], data.get("vendor") or "", blob)
    total_cents = parse_brl_amount(data.get("total"))

    db.execute("""
        UPDATE receipts SET
            status = ?, vendor = ?, cnpj = ?, issued_at = ?,
            total_cents = ?, category_id = ?, raw_json = ?
        WHERE id = ? AND user_id = ?
    """, (
        "ready", data.get("vendor"), data.get("cnpj"), data.get("issued_at"),
        total_cents, cat_id, json.dumps(data, ensure_ascii=False),
        receipt_id, user["id"],
    ))
    for it in (data.get("items") or []):
        db.execute(
            "INSERT INTO receipt_items (receipt_id, category_id, description, amount_cents) VALUES (?, ?, ?, ?)",
            (receipt_id, cat_id, it.get("description"), parse_brl_amount(it.get("amount"))),
        )
    db.execute("UPDATE users SET recibos_mes = recibos_mes + 1 WHERE id = ?", (user["id"],))
    db.commit()

    if request.headers.get("HX-Request"):
        return redirect(url_for("dashboard"), code=303)
    return redirect(url_for("dashboard"))


@app.route("/receipts/<int:rid>", methods=["GET"])
@login_required
def receipt_detail(rid):
    user = current_user()
    db = get_db()
    r = db.execute("""
        SELECT r.*, c.name AS category_name
        FROM receipts r LEFT JOIN categories c ON c.id = r.category_id
        WHERE r.id = ? AND r.user_id = ?
    """, (rid, user["id"])).fetchone()
    if not r:
        abort(404)
    items = db.execute("SELECT * FROM receipt_items WHERE receipt_id = ?", (rid,)).fetchall()
    categories = get_user_categories(user["id"])
    return render_template("receipt_detail.html", r=r, items=items, categories=categories)


@app.route("/receipts/<int:rid>", methods=["POST"])
@login_required
def update_receipt(rid):
    user = current_user()
    db = get_db()
    r = db.execute("SELECT * FROM receipts WHERE id = ? AND user_id = ?", (rid, user["id"])).fetchone()
    if not r:
        abort(404)
    vendor = (request.form.get("vendor") or "").strip() or None
    cnpj = (request.form.get("cnpj") or "").strip() or None
    issued_at = (request.form.get("issued_at") or "").strip() or None
    total = parse_brl_amount(request.form.get("total"))
    cat_id = request.form.get("category_id")
    cat_id = int(cat_id) if cat_id and cat_id.isdigit() else None

    db.execute("""
        UPDATE receipts SET vendor=?, cnpj=?, issued_at=?, total_cents=?, category_id=?
        WHERE id = ? AND user_id = ?
    """, (vendor, cnpj, issued_at, total, cat_id, rid, user["id"]))
    db.commit()

    if cat_id and vendor:
        remember_vendor_category(user["id"], vendor, cat_id)

    if request.headers.get("HX-Request"):
        return redirect(url_for("receipt_detail", rid=rid), code=303)
    return redirect(url_for("dashboard"))


@app.route("/receipts/<int:rid>/delete", methods=["POST"])
@login_required
def delete_receipt(rid):
    user = current_user()
    db = get_db()
    r = db.execute("SELECT * FROM receipts WHERE id = ? AND user_id = ?", (rid, user["id"])).fetchone()
    if not r:
        abort(404)
    try:
        fp = BASE_DIR / r["file_path"]
        if fp.exists():
            fp.unlink()
    except OSError:
        pass
    db.execute("DELETE FROM receipts WHERE id = ? AND user_id = ?", (rid, user["id"]))
    db.commit()
    if request.headers.get("HX-Request"):
        return Response("", status=200, headers={"HX-Redirect": url_for("dashboard")})
    return redirect(url_for("dashboard"))


@app.route("/export.csv")
@login_required
def export_csv():
    user = current_user()
    month = request.args.get("month") or datetime.utcnow().strftime("%Y-%m")
    rows = get_db().execute("""
        SELECT r.issued_at, r.vendor, r.cnpj, r.total_cents,
               COALESCE(c.name, 'Sem categoria') AS category
        FROM receipts r LEFT JOIN categories c ON c.id = r.category_id
        WHERE r.user_id = ? AND substr(COALESCE(r.issued_at, r.created_at), 1, 7) = ?
        ORDER BY COALESCE(r.issued_at, r.created_at)
    """, (user["id"], month)).fetchall()

    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["Data", "Fornecedor", "CNPJ", "Categoria", "Valor (R$)"])
    for r in rows:
        valor = f"{(r['total_cents'] or 0)/100:.2f}".replace(".", ",")
        w.writerow([r["issued_at"] or "", r["vendor"] or "", r["cnpj"] or "", r["category"], valor])
    csv_bytes = "﻿" + buf.getvalue()
    return Response(
        csv_bytes,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="recibos_{month}.csv"'},
    )


@app.route("/billing/upgrade", methods=["POST"])
@login_required
def upgrade():
    user = current_user()
    db = get_db()
    db.execute("UPDATE users SET plan = 'pro' WHERE id = ?", (user["id"],))
    db.commit()
    flash("Plano Pro ativado (stub Stripe). Limite removido.", "success")
    return redirect(url_for("dashboard"))


@app.route("/files/<path:relpath>")
@login_required
def serve_file(relpath):
    user = current_user()
    if not relpath.startswith(f"uploads/{user['id']}/") and not relpath.startswith(f"uploads\\{user['id']}\\"):
        abort(403)
    return send_from_directory(BASE_DIR, relpath)


# ---------- bootstrap ----------
with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
