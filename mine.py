# mine.py: cheaper Brew Buddy. Retrieval + order shortcut + Hinglish expansion.
import glob, re, time, json
from rank_bm25 import BM25Okapi
from baseline import call_llm  # reuse the same LLM wrapper, so the comparison is fair

TOP_K = 3

# ---------- 1. Load KB as separate entries ----------
def load_entries():
    entries = []
    for path in sorted(glob.glob("kb/*.txt")):
        raw = open(path, encoding="utf-8").read()
        kb_id = re.search(r"^id:\s*(.+)$", raw, re.M).group(1).strip()
        topic = re.search(r"^topic:\s*(.+)$", raw, re.M).group(1).strip()
        text = re.search(r"^text:\s*(.+?)(?=^keywords:|\Z)", raw, re.M | re.S).group(1).strip()
        kw = re.search(r"^keywords:\s*(.+)$", raw, re.M)
        keywords = kw.group(1).strip() if kw else ""
        # raw sent to the LLM = id/topic/text only (keywords are for search, not for the prompt)
        clean = f"id: {kb_id}\ntopic: {topic}\ntext: {text}"
        entries.append({"id": kb_id, "topic": topic, "text": text,
                        "keywords": keywords, "raw": clean})
    return entries

STOPWORDS = {"the", "a", "an", "is", "are", "of", "to", "in", "on", "do", "does", "i",
             "my", "me", "you", "your", "it", "for", "and", "or", "how", "what", "can", "we", "our"}

def tokenize(s):
    return [w for w in re.findall(r"\w+", s.lower()) if w not in STOPWORDS]

ENTRIES = load_entries()
BM25 = BM25Okapi([tokenize(e["topic"] + " " + e["text"] + " " + e["keywords"]) for e in ENTRIES])

# ---------- 2. Hinglish -> English keyword expansion (query side only) ----------
HINGLISH = {
    "kitne": "how long", "din": "days", "chalega": "last fresh opened",
    "fridge": "refrigerated storage", "kaise": "how make", "banani": "make",
    "banane": "make", "kholne": "opened", "paisa": "price", "daam": "price",
    "kab": "when delivery", "kahan": "where", "wapas": "return refund",
}

def expand_query(q):
    extra = [HINGLISH[w] for w in re.findall(r"\w+", q.lower()) if w in HINGLISH]
    return q + " " + " ".join(extra)

# ---------- 3. Safety: medical questions always get kb-003 ----------
MEDICAL = re.compile(r"pregnan|heart|doctor|medicine|medication|diabet|blood pressure|"
                     r"bp\b|health|garbh|dil ki|sugar level|anxiety|ulcer|breastfeed", re.I)

# ---------- 4. Order-status shortcut (no LLM call) ----------
ORDER_STATUS = re.compile(
    r"(order|parcel|package|delivery).{0,25}(hasn'?t|not|nahi|nhi|late|delay|where|status|track|stuck)"
    r"|where.{0,10}(is|'s).{0,10}(my )?(order|parcel|package)"
    r"|track(ing)?\b|\bawb\b|order status|mera order|order kahan|order nahi", re.I)
DAMAGE = re.compile(r"broken|damaged|wrong item|leak|spill|torn", re.I)

HANDOVER = ("I'm sorry your order hasn't reached you yet. Please share your order number and "
            "I'll hand this over to our support team, who can check the live status for you. "
            "Orders usually ship in 1-2 business days and delivery takes 3-7 business days "
            "depending on your pin code.")

def is_order_status(q):
    return bool(ORDER_STATUS.search(q)) and not DAMAGE.search(q)

# ---------- 5. Retrieval ----------
def retrieve(q):
    scores = BM25.get_scores(tokenize(expand_query(q)))
    ranked = sorted(range(len(ENTRIES)), key=lambda i: scores[i], reverse=True)
    picked = [i for i in ranked[:TOP_K] if scores[i] > 0]  # score 0 = no real match
    if MEDICAL.search(q):
        safety = next(i for i, e in enumerate(ENTRIES) if e["id"] == "kb-003")
        if safety not in picked:
            picked = [safety] + picked[:TOP_K - 1]
    return [ENTRIES[i] for i in picked]

# ---------- 6. Prompt ----------
SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base entries below.
- If the question is about Daily Brew but the answer is not in the entries, say you are
  not sure and offer to connect the customer to the support team.
- If the question has nothing to do with Daily Brew or coffee, politely say you can only
  help with Daily Brew questions.
- Never give medical advice.
- Reply in the same language as the customer's LAST message. If it is written in English,
  reply in plain English only, with no Hindi or Hinglish words. If it is written in Hinglish
  (Hindi in English letters), reply in Hinglish. Keep it short and friendly.
- Do not use slang like 'yaar' or 'arre'.
- For medical questions, always tell the customer to consult their doctor.

KNOWLEDGE BASE ENTRIES:
{kb}
"""

def answer(question):
    start = time.time()
    if is_order_status(question):
        return {"question": question, "answer": HANDOVER, "input_tokens": 0,
                "output_tokens": 0, "latency_s": round(time.time() - start, 3),
                "route": "shortcut", "retrieved": []}
    docs = retrieve(question)
    kb = "\n\n".join(d["raw"] for d in docs) if docs else "(no matching entries)"
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return {"question": question, "answer": text, "input_tokens": tok_in,
            "output_tokens": tok_out, "latency_s": round(time.time() - start, 2),
            "route": "llm", "retrieved": [d["id"] for d in docs]}

if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    results = []
    for q in questions:
        r = answer(q)
        results.append(r)
        print(r["route"], r["retrieved"], "|", q[:50])
        if r["route"] == "llm":
            time.sleep(4)  # free-tier rate limit
    json.dump(results, open("results_mine_v3.json", "w"), indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")