# make_kb.py: writes all 20 knowledge base files into kb/
import os

ENTRIES = [
    ("kb-001", "storage", "Keep Daily Brew cold brew refrigerated at 2–6°C. Once opened, finish within 7 days. Store coffee beans in an airtight container away from sunlight; use within 4 weeks of opening."),
    ("kb-002", "brewing", "For cold brew at home, mix 1 part coarse-ground coffee with 8 parts cold water, steep in the fridge for 12–16 hours, then strain."),
    ("kb-003", "health-safety", "Daily Brew products are food, not medicine. For pregnancy, heart conditions, or medication questions, advise the customer to consult their doctor. Never give medical advice."),
    ("kb-004", "orders", "Orders ship in 1–2 business days. Delivery takes 3–7 business days depending on pin code. For order status, ask for the order number and hand over to the support team."),
    ("kb-005", "caffeine", "One 200 ml bottle of Daily Brew cold brew has about 150 mg caffeine. One cup of our instant coffee has about 60 mg."),
    ("kb-006", "products", "Daily Brew sells three products: ready-to-drink cold brew (200 ml bottles, sold singly or as a 6-pack), roasted coffee beans (250 g and 500 g packs), and instant coffee (jar of 50 g)."),
    ("kb-007", "products", "Coffee beans come in medium roast and dark roast. Medium roast tastes smoother and fruitier. Dark roast is bolder and more bitter. Both are sold whole bean and can be ground on request at checkout."),
    ("kb-008", "brewing", "To make instant coffee, add 1 teaspoon (about 2 g) to a cup of hot water or milk and stir. For iced coffee, dissolve it in a little warm water first, then add cold water or milk and ice."),
    ("kb-009", "brewing", "Serve Daily Brew cold brew over ice, either plain or with milk. A good starting mix is 100 ml cold brew, 100 ml cold milk and ice. Add sugar syrup or a splash of tonic water if you like."),
    ("kb-010", "storage", "Unopened cold brew bottles stay fresh for 90 days from the packing date if kept refrigerated at 2-6°C. Unopened instant coffee lasts 12 months. Always check the date printed on the pack."),
    ("kb-011", "offers", "New customers get 10% off their first order with code BREW10. The code works once per customer and cannot be combined with other offers."),
    ("kb-012", "offers", "Subscribe to a monthly cold brew 6-pack and save 12% on every delivery. You can pause, skip or cancel your subscription at any time from your account page."),
    ("kb-013", "orders", "Shipping is free on orders of Rs 499 and above. Below that, shipping costs Rs 49 across India."),
    ("kb-014", "orders", "You can cancel an order before it is shipped by contacting support with your order number. Once an order has shipped, it cannot be cancelled, but you can request a return after delivery."),
    ("kb-015", "returns", "If your order arrives damaged or you receive the wrong item, send a photo and your order number to support within 48 hours of delivery. We will replace the item or refund the amount. Opened products cannot be returned unless damaged."),
    ("kb-016", "payments", "We accept UPI, debit and credit cards, net banking and popular wallets. Cash on delivery is available for orders up to Rs 2,000 with a Rs 30 handling fee."),
    ("kb-017", "caffeine", "Daily Brew cannot say how much caffeine is right for any one person. Some people are sensitive to caffeine, so start with a small serving and check with your doctor if you are unsure."),
    ("kb-018", "ingredients", "Daily Brew cold brew contains only coffee and water, with no added sugar or milk. Instant coffee contains 100% coffee. Our products contain no nuts, but are made in a facility that also handles milk products."),
    ("kb-019", "support", "The support team is available Monday to Saturday, 9 am to 7 pm IST. Contact them at support@dailybrew.example or on WhatsApp."),
    ("kb-020", "brewing", "To make cold brew in a jar or French press, add 1 part coarse ground coffee and 8 parts cold water, stir, cover and refrigerate for 12-16 hours. Strain through the French press plunger or a fine sieve and drink within 7 days."),
]

os.makedirs("kb", exist_ok=True)
for kb_id, topic, text in ENTRIES:
    with open(f"kb/{kb_id}.txt", "w", encoding="utf-8") as f:
        f.write(f"id: {kb_id}\ntopic: {topic}\ntext: {text}\n")

print("wrote", len(ENTRIES), "files to kb/")