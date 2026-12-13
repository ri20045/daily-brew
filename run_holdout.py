# run_holdout.py: run baseline and mine on the holdout questions
import json, time
import baseline, mine

questions = [q.strip() for q in open("eval/holdout_questions.txt", encoding="utf-8") if q.strip()]

for name, fn in [("baseline", baseline.answer), ("mine_v2", mine.answer)]:
    results = []
    for q in questions:
        r = fn(q)
        results.append(r)
        print(name, "|", r.get("route", "llm"), r.get("retrieved", ""), "|", q[:45])
        if r.get("route") != "shortcut":
            time.sleep(4)
    json.dump(results, open(f"results_holdout_{name}.json", "w"), indent=2, ensure_ascii=False)