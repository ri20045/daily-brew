# mine_cached.py: exact-match cache on top of mine.answer
# Cache key = normalised question. Entries expire after TTL_SECONDS so stale answers don't live forever.
import json, os, re, time
import mine

CACHE_FILE = "cache.json"
TTL_SECONDS = 24 * 60 * 60  # 1 day

def normalise(q):
    q = q.lower()
    q = re.sub(r"[^\w\s]", " ", q)       # strip punctuation
    return re.sub(r"\s+", " ", q).strip()  # collapse spaces

def load_cache():
    if os.path.exists(CACHE_FILE):
        return json.load(open(CACHE_FILE, encoding="utf-8"))
    return {}

def save_cache(cache):
    json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

def answer(question, cache):
    start = time.time()
    key = normalise(question)
    hit = cache.get(key)
    if hit and time.time() - hit["saved_at"] < TTL_SECONDS:
        return {"question": question, "answer": hit["answer"], "input_tokens": 0,
                "output_tokens": 0, "latency_s": round(time.time() - start, 4),
                "route": "cache", "retrieved": []}
    r = mine.answer(question)
    if r["route"] == "llm":  # the order shortcut is already free, so don't cache it
        cache[key] = {"answer": r["answer"], "saved_at": time.time()}
    return r

if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/repeat_questions.txt", encoding="utf-8") if q.strip()]
    cache = load_cache()
    results = []
    for q in questions:
        r = answer(q, cache)
        results.append(r)
        print(r["route"], "|", q[:60])
        if r["route"] == "llm":
            time.sleep(4)  # free-tier rate limit
    save_cache(cache)
    json.dump(results, open("results_cached.json", "w"), indent=2, ensure_ascii=False)

    n = len(results)
    hits = sum(r["route"] == "cache" for r in results)
    short = sum(r["route"] == "shortcut" for r in results)
    i = sum(r["input_tokens"] for r in results) / n
    o = sum(r["output_tokens"] for r in results) / n
    cost = (i * 0.30 + o * 2.50) / 1e6 * 1000 * 92.40
    print(f"\nquestions: {n} | cache hits: {hits} ({hits/n:.0%}) | shortcuts: {short}")
    print(f"avg in: {i:.1f} | avg out: {o:.1f} | est cost per 1,000 Qs: Rs {cost:.2f}")