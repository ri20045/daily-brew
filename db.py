# db.py: load CSVs into SQLite, with indexes, and search
import csv, sqlite3, re
from datetime import datetime, timedelta

DB = "support.db"

def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def build_db():
    conn = get_conn()
    conn.executescript("""
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS tickets;
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY, customer_phone TEXT, customer_name TEXT,
            created_at TEXT, status TEXT, courier TEXT, awb TEXT,
            pincode TEXT, items TEXT, total INTEGER);
        CREATE TABLE tickets (
            ticket_id TEXT PRIMARY KEY, customer_phone TEXT, created_at TEXT,
            channel TEXT, message TEXT, status TEXT);
        CREATE INDEX idx_orders_phone ON orders(customer_phone, created_at);
        CREATE INDEX idx_orders_awb ON orders(awb);
        CREATE INDEX idx_tickets_phone_status ON tickets(customer_phone, status);
    """)
    with open("orders.csv", encoding="utf-8") as f:
        rows = [tuple(r.values()) for r in csv.DictReader(f)]
    conn.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
    with open("tickets.csv", encoding="utf-8") as f:
        rows = [tuple(r.values()) for r in csv.DictReader(f)]
    conn.executemany("INSERT INTO tickets VALUES (?,?,?,?,?,?)", rows)
    conn.commit()
    conn.close()

def search(query):
    """Look up by phone, order ID or AWB. Returns all orders of that customer, newest first."""
    q = re.sub(r"\s+", "", query).upper()
    if not q:
        return []
    conn = get_conn()
    phone = None
    if q.isdigit():
        phone = q[-10:]  # tolerate +91 / 0 prefixes
    else:
        row = conn.execute(
            "SELECT customer_phone FROM orders WHERE order_id = ? OR awb = ?", (q, q)).fetchone()
        if row:
            phone = row["customer_phone"]
    result = []
    if phone:
        result = conn.execute(
            "SELECT * FROM orders WHERE customer_phone = ? ORDER BY created_at DESC",
            (phone,)).fetchall()
    conn.close()
    return result

def is_late(order, days=7):
    """Shipped more than `days` days ago and still not delivered."""
    return (order["status"] == "shipped"
            and datetime.fromisoformat(order["created_at"]) < datetime.now() - timedelta(days=days))

REPLY_TEMPLATES = {
    "packed": ("Hi {name}, your order {order_id} ({items}) has been packed and will be handed to "
               "the courier within 1-2 business days. We'll share tracking details as soon as it ships."),
    "shipped": ("Hi {name}, your order {order_id} ({items}) has shipped with {courier} "
                "(tracking number {awb}). Delivery usually takes 3-7 business days depending on your pin code."),
    "delivered": ("Hi {name}, our records show order {order_id} was delivered. If you haven't received it, "
                  "please check with neighbours or your building reception, and reply here so we can investigate with {courier}."),
    "returned": ("Hi {name}, order {order_id} was returned to us. We're sorry for the trouble. "
                 "We can arrange a refund or send a fresh order, which would you prefer?"),
}

def suggested_reply(order):
    if order is None:
        return "Hi, we couldn't find an order for this phone number. Could you share your order number?"
    reply = REPLY_TEMPLATES[order["status"]].format(
        name=order["customer_name"].split()[0], order_id=order["order_id"],
        items=order["items"], courier=order["courier"] or "the courier", awb=order["awb"])
    if is_late(order):
        reply += " We're sorry it is taking longer than usual; we are checking with the courier and will update you shortly."
    return reply

def open_tickets():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM tickets WHERE status='open' ORDER BY created_at DESC").fetchall()
    conn.close()
    return rows

def open_ticket_counts():
    conn = get_conn()
    rows = conn.execute("SELECT customer_phone, COUNT(*) c FROM tickets WHERE status='open' "
                        "GROUP BY customer_phone").fetchall()
    conn.close()
    return {r["customer_phone"]: r["c"] for r in rows}

def latest_order(phone):
    res = search(phone)
    return res[0] if res else None

if __name__ == "__main__":
    build_db()
    print("database built")
    for term in ["9876500011", "DB10231", "DL883201"]:
        res = search(term)
        print(term, "->", len(res), "orders; newest:", res[0]["order_id"] if res else None)