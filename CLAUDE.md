# Daily Brew: Brew Buddy assignment

## What this project is
A take-home assignment. Part B: make the Brew Buddy support chatbot cheaper without making the
answers worse, and prove it with measured numbers. Part C: a small "Where is my order?" tool for
the support team.

## Structure
- kb/             knowledge base, one file per entry (id, topic, text, optional keywords line)
- eval/           questions.txt, expected.md, holdout_questions.txt, holdout_expected.md, scores_*.md
- baseline.py     starter code, sends the WHOLE KB every time. Do not delete it.
- mine.py         retrieval (BM25) + order shortcut + Hinglish word list + medical safety rule
- mine_cached.py  exact-match cache on top of mine.py
- run_holdout.py  runs baseline and mine on the holdout questions
- chat.py         small chat loop for manual testing
- make_data.py    makes orders.csv and tickets.csv (Part C)
- db.py           loads the CSVs into SQLite with indexes, search and reply helpers (Part C)
- app.py          Streamlit page for support (Part C)

## How to run
1. python3 -m venv .venv, then source .venv/bin/activate
2. pip install -r requirements.txt
3. copy .env.example to .env and add GEMINI_API_KEY and GEMINI_MODEL
4. Part B: python baseline.py, python mine.py, python run_holdout.py
5. Part C: python make_data.py, python db.py, streamlit run app.py

## Conventions
- Python 3.11, simple readable code, small functions, a comment where it is not obvious
- call_llm must always return (text, input_tokens, output_tokens)
- Use the token counts from the API response, never guess them
- Keep old result files (results_mine_v2.json etc.) when making a new version. Do not overwrite them.
- Compute averages and costs with a script, never by hand

## Do NOT
- Never hard-code or print API keys. They live only in .env
- Never commit .env, cache.json or support.db
- Never edit expected.md or holdout_expected.md after seeing results
- Do not tune mine.py on the holdout questions without calling it a new version
- Do not rewrite baseline.py. Build on top of it
- Do not invent facts in the KB that contradict other entries