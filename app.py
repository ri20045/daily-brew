# app.py: "Where is my order?" tool for support. Run: streamlit run app.py
import streamlit as st
import db

st.set_page_config(page_title="Where is my order?", layout="wide")
st.title("Where is my order?")

counts = db.open_ticket_counts()
tab1, tab2, tab3 = st.tabs(["Search", "Open tickets", "Flags"])

with tab1:
    q = st.text_input("Phone number, order ID or AWB")
    if q:
        orders = db.search(q)
        if not orders:
            st.warning("No orders found.")
        for o in orders:
            tag = " 🔴 LATE" if db.is_late(o) else ""
            st.write(f"**{o['order_id']}** | {o['created_at']} | {o['status']}{tag} | "
                     f"{o['courier'] or '-'} {o['awb'] or ''} | {o['items']} | Rs {o['total']}")

with tab2:
    tickets = db.open_tickets()
    st.caption(f"{len(tickets)} open tickets")
    for t in tickets:
        order = db.latest_order(t["customer_phone"])
        multi = counts.get(t["customer_phone"], 0) > 1
        label = f"{t['ticket_id']} | {t['customer_phone']} | {t['channel']}" + (" ⚠️ multiple open tickets" if multi else "")
        with st.expander(label):
            st.write(f"Customer said: _{t['message']}_")
            if order:
                late = " 🔴 LATE" if db.is_late(order) else ""
                st.write(f"Latest order: **{order['order_id']}** ({order['status']}){late}, {order['items']}")
            st.text_area("Suggested reply (edit before sending)", db.suggested_reply(order),
                         key=f"reply_{t['ticket_id']}", height=120)

with tab3:
    conn = db.get_conn()
    rows = conn.execute("SELECT * FROM orders WHERE status='shipped' ORDER BY created_at").fetchall()
    conn.close()
    late = [o for o in rows if db.is_late(o)]
    st.subheader(f"Shipped more than 7 days ago, not delivered ({len(late)})")
    st.dataframe([dict(o) for o in late], use_container_width=True)
    st.subheader("Customers with more than 1 open ticket")
    multi = [{"phone": p, "open_tickets": c} for p, c in counts.items() if c > 1]
    st.dataframe(multi, use_container_width=True)