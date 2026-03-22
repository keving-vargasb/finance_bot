import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

from bot.config import DB_PATH, DEFAULT_CURRENCY
from bot.parser import ParsedTransaction


@contextmanager
def _get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                type        TEXT NOT NULL CHECK(type IN ('gasto', 'ingreso')),
                amount      REAL NOT NULL,
                description TEXT NOT NULL,
                category    TEXT NOT NULL,
                created_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                chat_id     INTEGER NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_tx_created ON transactions(created_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_tx_chat ON transactions(chat_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_tx_category ON transactions(category)")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_settings (
                chat_id     INTEGER PRIMARY KEY,
                currency    TEXT NOT NULL DEFAULT 'COP'
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS splits (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id     INTEGER NOT NULL,
                description TEXT NOT NULL,
                total       REAL NOT NULL,
                paid_by     TEXT NOT NULL,
                created_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS split_members (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                split_id    INTEGER NOT NULL,
                member_name TEXT NOT NULL,
                amount      REAL NOT NULL,
                paid        INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (split_id) REFERENCES splits(id) ON DELETE CASCADE
            )
        """)


def add_transaction(chat_id: int, tx: ParsedTransaction) -> int:
    with _get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO transactions (type, amount, description, category, chat_id) VALUES (?, ?, ?, ?, ?)",
            (tx.type, tx.amount, tx.description, tx.category, chat_id),
        )
        return cursor.lastrowid


def delete_transaction(chat_id: int, tx_id: int) -> bool:
    with _get_conn() as conn:
        cursor = conn.execute(
            "DELETE FROM transactions WHERE id = ? AND chat_id = ?",
            (tx_id, chat_id),
        )
        return cursor.rowcount > 0


def get_today(chat_id: int) -> list[dict]:
    today = datetime.now().strftime("%Y-%m-%d")
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE chat_id = ? AND date(created_at) = ? ORDER BY created_at DESC",
            (chat_id, today),
        ).fetchall()
        return [dict(r) for r in rows]


def get_week(chat_id: int) -> list[dict]:
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())
    since = monday.strftime("%Y-%m-%d")
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE chat_id = ? AND date(created_at) >= ? ORDER BY created_at DESC",
            (chat_id, since),
        ).fetchall()
        return [dict(r) for r in rows]


def get_month(chat_id: int) -> list[dict]:
    first_day = datetime.now().strftime("%Y-%m-01")
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE chat_id = ? AND date(created_at) >= ? ORDER BY created_at DESC",
            (chat_id, first_day),
        ).fetchall()
        return [dict(r) for r in rows]


def get_summary(chat_id: int, transactions: list[dict]) -> dict:
    total_gastos = sum(t["amount"] for t in transactions if t["type"] == "gasto")
    total_ingresos = sum(t["amount"] for t in transactions if t["type"] == "ingreso")
    return {
        "total_gastos": total_gastos,
        "total_ingresos": total_ingresos,
        "balance": total_ingresos - total_gastos,
        "num_transacciones": len(transactions),
    }


def get_categories_breakdown(chat_id: int, transactions: list[dict]) -> list[dict]:
    categories = {}
    for t in transactions:
        if t["type"] != "gasto":
            continue
        cat = t["category"]
        if cat not in categories:
            categories[cat] = {"category": cat, "total": 0, "count": 0}
        categories[cat]["total"] += t["amount"]
        categories[cat]["count"] += 1

    result = sorted(categories.values(), key=lambda x: x["total"], reverse=True)
    return result


def get_last_n(chat_id: int, n: int = 10) -> list[dict]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE chat_id = ? ORDER BY created_at DESC LIMIT ?",
            (chat_id, n),
        ).fetchall()
        return [dict(r) for r in rows]


# ── Settings ──────────────────────────────────────────────

def get_currency(chat_id: int) -> str:
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT currency FROM chat_settings WHERE chat_id = ?", (chat_id,)
        ).fetchone()
        return row["currency"] if row else DEFAULT_CURRENCY


def set_currency(chat_id: int, currency: str):
    with _get_conn() as conn:
        conn.execute(
            "INSERT INTO chat_settings (chat_id, currency) VALUES (?, ?) "
            "ON CONFLICT(chat_id) DO UPDATE SET currency = excluded.currency",
            (chat_id, currency),
        )


# ── Splits (cuenta dividida) ─────────────────────────────

def add_split(chat_id: int, description: str, total: float, paid_by: str, members: list[str]) -> int:
    share = round(total / len(members), 2)
    with _get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO splits (chat_id, description, total, paid_by) VALUES (?, ?, ?, ?)",
            (chat_id, description, total, paid_by),
        )
        split_id = cursor.lastrowid
        for member in members:
            is_payer = 1 if member.lower() == paid_by.lower() else 0
            conn.execute(
                "INSERT INTO split_members (split_id, member_name, amount, paid) VALUES (?, ?, ?, ?)",
                (split_id, member, share, is_payer),
            )
        return split_id


def get_debts(chat_id: int) -> list[dict]:
    with _get_conn() as conn:
        rows = conn.execute("""
            SELECT s.paid_by, sm.member_name, SUM(sm.amount) as total_debt
            FROM splits s
            JOIN split_members sm ON s.id = sm.split_id
            WHERE s.chat_id = ? AND sm.paid = 0 AND LOWER(sm.member_name) != LOWER(s.paid_by)
            GROUP BY s.paid_by, sm.member_name
        """, (chat_id,)).fetchall()
        return [dict(r) for r in rows]


def mark_paid(chat_id: int, debtor: str, creditor: str) -> int:
    with _get_conn() as conn:
        cursor = conn.execute("""
            UPDATE split_members SET paid = 1
            WHERE split_id IN (SELECT id FROM splits WHERE chat_id = ? AND LOWER(paid_by) = LOWER(?))
            AND LOWER(member_name) = LOWER(?) AND paid = 0
        """, (chat_id, creditor, debtor))
        return cursor.rowcount


def get_splits_history(chat_id: int, limit: int = 10) -> list[dict]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM splits WHERE chat_id = ? ORDER BY created_at DESC LIMIT ?",
            (chat_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]
