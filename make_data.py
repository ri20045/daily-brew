# make_data.py: builds orders.csv (~1000 rows) and tickets.csv (~30 rows)
import csv, random
from datetime import datetime, timedelta

random.seed(42)
NOW = datetime.now().replace(microsecond=0)

FIRST = ["Asha", "Rohit", "Meera", "Karan", "Priya", "Aman", "Neha", "Vikram", "Sneha", "Arjun",
         "Pooja", "Rahul", "Anjali", "Siddharth", "Divya", "Manish", "Kavya", "Nikhil", "Riya", "Imran"]
LAST = ["R", "K", "S", "Sharma", "Patel", "Verma", "Iyer", "Reddy", "Singh", "Gupta", "Nair", "Khan"]
PINCODES = ["560034", "400050", "110017", "600001", "700001", "380001", "411001", "500001",
            "302001", "226001", "395003", "364001"]
PRODUCTS = [("Cold Brew 6-pack", 540), ("Beans 250g", 399), ("Beans 500g", 749),
            ("Instant Coffee", 249), ("Hazelnut Cold Brew 6-pack", 580)]
COURIERS = {"Delhivery": "DL", "BlueDart": "BD", "Ecom Express": "EE", "Xpressbees": "XB"}

# ---- customers (about 400, some order many times) ----
customers = []
used_phones = set()
while len(customers) < 400:
    phone = "98765" + str(random.randint(0, 99999)).zfill(5)
    if phone in used_phones:
        continue
    used_phones.add(phone)
    name = f"{random.choice(FIRST)} {random.choice(LAST)}"
    customers.append({"phone": phone, "name": name, "pincode": random.choice(PINCODES)})

def make_items():
    parts, total = [], 0
    for name, price in random.sample(PRODUCTS, random.randint(1, 2)):
        qty = random.randint(1, 3)
        parts.append(f"{name} x{qty}")
        total += price * qty
    return ", ".join(parts), total

def make_status(age_days):
    r = random.random()
    if age_days < 1:
        return "packed" if r < 0.8 else "shipped"
    if age_days < 4:
        return "shipped" if r < 0.6 else ("packed" if r < 0.8 else "delivered")
    if age_days < 8:
        return "delivered" if r < 0.65 else ("shipped" if r < 0.95 else "returned")
    # older orders: mostly delivered, a few stuck in shipped (the flag should catch these)
    if r < 0.88: return "delivered"
    if r < 0.94: return "shipped"
    return "returned"

orders = []
# the 4 given sample rows, kept exactly as in the assignment
orders += [
    ["DB10231", "9876500011", "Asha R", "2026-11-20T10:12:00", "shipped", "Delhivery", "DL883201", "560034", "Cold Brew 6-pack x1", 540],
    ["DB10232", "9876500022", "Rohit K", "2026-11-21T14:40:00", "delivered", "BlueDart", "BD772110", "400050", "Beans 250g x2", 798],
    ["DB10233", "9876500011", "Asha R", "2026-11-25T09:05:00", "packed", "", "", "560034", "Instant Coffee x3", 747],
    ["DB10234", "9876500033", "Meera S", "2026-11-18T18:22:00", "returned", "Delhivery", "DL883355", "110017", "Cold Brew 6-pack x1", 540],
]

next_id = 10235
while len(orders) < 1000:
    c = random.choice(customers)
    age = random.uniform(0, 45)
    created = (NOW - timedelta(days=age)).replace(microsecond=0)
    status = make_status(age)
    if status in ("packed",):
        courier, awb = "", ""
    else:
        courier = random.choice(list(COURIERS))
        awb = COURIERS[courier] + str(random.randint(100000, 999999))
    items, total = make_items()
    orders.append([f"DB{next_id}", c["phone"], c["name"], created.isoformat(), status,
                   courier, awb, c["pincode"], items, total])
    next_id += 1

with open("orders.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["order_id", "customer_phone", "customer_name", "created_at", "status",
                "courier", "awb", "pincode", "items", "total"])
    w.writerows(orders)

# ---- tickets ----
MESSAGES = ["where is my order??", "order not received yet", "I never got my coffee, refund please",
            "tracking not updating", "package shows delivered but I don't have it",
            "kab aayega mera order?", "wrong item received", "please cancel my order"]
CHANNELS = ["whatsapp", "email", "instagram", "phone"]

tickets = [
    ["T501", "9876500011", "2026-11-26T11:00:00", "whatsapp", "where is my order??", "open"],
    ["T502", "9876500033", "2026-11-26T12:30:00", "email", "I never got my coffee, refund please", "open"],
]
phones_with_orders = [o[1] for o in orders[4:]]
tid = 503
for _ in range(28):
    phone = random.choice(phones_with_orders)
    created = (NOW - timedelta(days=random.uniform(0, 6))).replace(microsecond=0)
    status = "open" if random.random() < 0.7 else "closed"
    tickets.append([f"T{tid}", phone, created.isoformat(), random.choice(CHANNELS),
                    random.choice(MESSAGES), status])
    tid += 1
# make sure some customers clearly have more than 1 open ticket (for the flag)
for phone in random.sample(phones_with_orders, 3):
    for _ in range(2):
        tickets.append([f"T{tid}", phone, (NOW - timedelta(days=random.uniform(0, 3))).replace(microsecond=0).isoformat(),
                        random.choice(CHANNELS), random.choice(MESSAGES), "open"])
        tid += 1

with open("tickets.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ticket_id", "customer_phone", "created_at", "channel", "message", "status"])
    w.writerows(tickets)

print("orders:", len(orders), "| tickets:", len(tickets))