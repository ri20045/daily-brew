Part B needs your own free Gemini API key (https://aistudio.google.com). Put it in `.env`.
Part C needs no key. My raw results are in `results_*.json` so the numbers can be checked
without running anything.

GEMINI_MODEL=gemini-3.5-flash-lite

# Daily Brew: Brew Buddy (cheaper and better)

This is my take-home assignment. I did Part B (the chatbot, mandatory) and Part C (the
"Where is my order?" tool for support).

## What this project is

Brew Buddy is a support chatbot for a made-up coffee company. The starter code (baseline) pastes
the whole knowledge base into every question, which wastes tokens and money. My job was to make
it cheaper without making the answers worse, and to prove it with numbers.

## How to run it (under 5 minutes)

```bash
git clone https://github.com/ri20045/daily-brew.git
cd daily-brew
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env               # then put your own GEMINI_API_KEY and GEMINI_MODEL in .env
```

Part B:
```bash
python baseline.py       # old version, writes results_baseline.json
python mine.py           # my version, writes results_mine_v3.json
python run_holdout.py    # runs both versions on 10 new questions
python chat.py           # chat with the bot yourself
python mine_cached.py    # cache test (delete cache.json first)
```

Part C:
```bash
python make_data.py      # makes orders.csv (1,000 rows) and tickets.csv
python db.py             # loads them into SQLite (support.db) with indexes
streamlit run app.py     # opens the support tool in the browser
```

I used the free Gemini tier with the model `gemini-3.5-flash-lite`. The API key is only in
`.env`, which is not uploaded to GitHub (`.env.example` shows the format).

## What is in the repo

| File or folder | What it is |
|---|---|
| `kb/` | 20 knowledge base files. 5 came from the assignment and 15 are extra ones. A few have a `keywords:` line that is used only for searching |
| `eval/questions.txt`, `eval/expected.md` | the 15 test questions and what a good answer should contain |
| `eval/holdout_questions.txt`, `eval/holdout_expected.md` | 10 extra questions with different wording |
| `eval/scores_*.md` | my good/bad marks for every version |
| `baseline.py` | starter code, sends the whole KB every time |
| `mine.py` | my cheaper version |
| `mine_cached.py` | my version plus a cache |
| `run_holdout.py`, `chat.py` | holdout runner and a small chat for manual testing |
| `make_data.py`, `db.py`, `app.py` | Part C (data, database, web page) |
| `results_*.json` | raw outputs of every run |

## What I did to make it cheaper

I picked **retrieval** as the main idea. The baseline sends about 1,189 input tokens for every
question, and almost all of that text has nothing to do with the question.

1. **Only send 3 KB entries.** I use BM25 (keyword search) to find the 3 best entries.
2. **Skip the AI for "where is my order" questions.** These get a fixed message asking for the
   order number and handing over to support. That costs 0 tokens. "My order arrived broken" is
   not treated as an order-status question, because it needs the returns info.
3. **Hinglish word list.** BM25 only matches exact words, so "kitne din chalega" would find
   nothing. A small list turns words like kitne, din, kaise into English search words.
4. **Safety rule.** If a question mentions pregnancy, heart, diabetes, medicine and similar
   words, the health-safety entry (kb-003) is always included, so search can never skip it.
5. **Prompt rules.** The bot says it can only help with Daily Brew for off-topic questions, replies
   in the same language as the customer, and tells people to see their doctor for health questions.
6. **Keywords in the KB.** I added a `keywords:` line (like broken, leaked, wrong item) to a few
   entries. It is used for searching only and is not sent to the AI, so it costs no tokens.
7. **A cache.** If the same question comes again, the saved answer is used and the AI is not called.

### Versions

- **v1:** retrieval + order shortcut + Hinglish list + safety rule
- **v2:** v1 + keywords in the KB (fixes a failure I found, see below)
- **v3:** v2 + clearer language rule + medical rule that overrides everything else + more medical
  words (fixes two bugs I found by chatting with the bot myself)

## Results

Price used (same for every row): input $0.30 and output $2.50 per 1 million tokens, 1 USD = Rs 92.40
(checked on 14 Dec 2026).

```
cost per question (USD) = (avg input tokens x input price + avg output tokens x output price) / 1,000,000
cost per 1,000 questions (Rs) = cost per question x 1000 x 92.40
```

The prices came from a third-party calculator website, and I did **not** double-check them on
Google's official pricing page. I did not actually pay anything (free tier), so these are estimates
of what it would cost on a paid plan. Token counts are the ones the API reported.

### Main test (15 questions)

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (of 15) |
|---|---|---|---|---|---|
| Baseline | 1,188.7 | 41.9 | 42.62 | 0.71 | 14 |
| Mine v1 | 272.6 | 35.3 | 15.71 | 0.59 | 14 |
| Mine v2 | 271.9 | 38.3 | 16.38 | 0.54 | 15 |
| Mine v3 | 338.2 | 31.1 | 16.55 | 1.22 | 15 |

v3 uses about 72% fewer input tokens and costs about 61% less than the baseline.

### Holdout test (10 new questions with different wording)

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (of 10) |
|---|---|---|---|---|---|
| Baseline | 1,247.0 | 40.1 | 43.83 | 1.16 | 8 |
| Mine v2 | 250.6 | 33.2 | 14.62 | 0.56 | 9 |
| Mine v3 | 314.5 | 28.1 | 15.21 | 0.88 | 9 |

v3 uses about 75% fewer input tokens and costs about 65% less than the baseline.

Note: I ran the baseline on the holdout questions twice (the first run gave 44.2 output tokens
and 1.00 s). The table uses the second run, because it overwrote the first file.

### Cache test (simulated)

| Version | Questions | Cache hits | Avg input | Avg output | Est. cost per 1,000 Qs (Rs) |
|---|---|---|---|---|---|
| Mine v2 + cache | 30 | 15 (50%) | 136.0 | 19.2 | 8.21 |

I made this test file myself so that half of the questions are repeats with different capital
letters or punctuation. The 50% is **my choice, not real customer data**. With only unique
questions the cache saves nothing. This test was run on v2, before the v3 changes. The cache only
matches the same words, so "how long does cold brew stay good" would not match "how long does cold
brew last".

### How the answers were marked

I judged each answer against the expected line in `eval/expected.md`, using the same strict rule
for every version: it must have the key fact, it must not invent anything, it must not give
medical advice, and it must not guess an order status. I did not change `expected.md` after seeing
results. The AI drafted the good/bad verdicts from my result files, and I read them and saved them
in `eval/scores_*.md`. Marking everything by myself would have been better practice.

## What went wrong and what I learned

- **v1 failed on the angry customer question.** The customer said "broken", but the returns entry
  says "damaged". BM25 only matches exact words, so the returns entry was never found and the bot
  gave a weak answer. The baseline never had this problem because it sees the whole KB. This is
  the real downside of retrieval. v2 fixes it with keywords, but I did that after seeing the
  failure, so v2's 15/15 is a bit too good to be true.
- **That is why I made the holdout test.** On new questions, v2 got 9/10 and the baseline got 8/10.
  That gap is too small to mean anything with only 10 questions.
- **Chatting with the bot found two bugs the test sets did not.** English questions sometimes got
  Hinglish answers ("Arey yaar"), and "can I drink coffee with diabetes" got "I am not sure"
  instead of "ask your doctor". v3 fixes both. The first medical fix did not work because two
  prompt rules fought each other, so I had to make the medical rule override the others.
- **v3 costs a little more than v2** (about Rs 0.17 more per 1,000 questions on the main test),
  because the longer prompt adds input tokens. I think that is worth it for the two fixes.
- **Cost fell less than tokens.** Output tokens cost about 8 times more than input tokens, and
  retrieval only reduces input.
- **The baseline's weak spot:** for the IPL question it said "I am not sure" instead of saying it
  only helps with Daily Brew. The new prompt fixes this.

## Limits (what is not perfect)

- Only 15 + 10 questions. One question is 7 to 10 percentage points, so 14 vs 15 means nothing.
- The Hinglish list and the order-status pattern are written by hand and will miss things on a
  bigger set.
- The holdout questions were written after I saw the v1 failure, and v3 was tuned after chat
  testing, so none of the sets are fully blind for v3.
- "Where is my parcel? It's been 10 days!" goes to the shortcut, which is cheap and safe but does
  not say that 10 days is later than expected.
- The latency numbers come from single runs on a free tier and jump around (for example 3.27 s
  for one question), so I do not claim speed differences.
- The AI helped write the extra KB entries, the test questions, the expected answers and the
  holdout set. I used them as given.

## What I would do next with another week

1. Write 30 or more new questions (with more Hinglish) and use them only for testing, never for tuning.
2. Use embeddings so synonyms and Hinglish work without a hand-made list.
3. Make the cache match similar meaning, and clear it whenever the KB changes.
4. Use a small model for easy questions and a bigger one for hard ones, and limit the answer length.
5. Use an AI model as a second judge and compare it with my own marks.
6. Save which KB entries were used for every question so mistakes are easy to find.

## Bonus: how I would add Dubai

I would keep one code and move everything that is different per country into config files, like
`config/in.json` and `config/ae.json`. Each file would have the currency (Rs or AED), delivery
times, support hours, languages, and which KB folders to use. The KB would have a shared
`kb/common/` folder (brewing, storage, caffeine, health rules) and small `kb/in/` and `kb/ae/`
folders for prices, offers, delivery and payments, so only the differences are written twice. The
country would be picked when the chat starts, search would look in common plus that country's
folder, and the prompt would tell the bot to answer in the customer's language (English or
Arabic). Arabic needs a different search method because my keyword search only handles English and
Hinglish, so I would use embeddings.

## Part C: "Where is my order?" tool

`make_data.py` makes `orders.csv` (1,000 rows, with the 4 given rows first) and `tickets.csv`
(36 tickets, including 3 customers with 2 open tickets). `db.py` loads them into SQLite.
`app.py` is a Streamlit page with three tabs:

1. **Search:** type a phone number, order ID or AWB and see all of that customer's orders, newest
   first. Late orders are marked with a red dot.
2. **Open tickets:** each open ticket shows the customer's latest order and a suggested reply for
   packed, shipped, delivered or returned. The reply is in a box so support can edit it before
   sending.
3. **Flags:** orders shipped more than 7 days ago and not delivered (51 in my data), and customers
   with more than 1 open ticket.

**If we had 1 lakh orders, would search still be fast?** Yes. I use SQLite with indexes: one on
`customer_phone` (together with `created_at`, so newest-first needs no extra sorting), one on
`awb`, and `order_id` is the primary key. An index works like a sorted list, so the database jumps
straight to the match instead of reading every row. That takes about O(log n) steps. I checked
with `EXPLAIN QUERY PLAN`: phone and AWB searches say `SEARCH ... USING INDEX`, while a search on
an unindexed column says `SCAN orders`, which checks every row and gets slower as data grows. I did
not actually test with 1 lakh rows, so this is based on the query plan and how indexes work.

Limits of Part C:
- "Latest order" means the newest by date. If the newest order is packed but an older one is late,
  the reply is for the packed one (the late one still shows in Search and Flags).
- Replies are fixed templates, not written by an AI.
- The data is made up, and its dates depend on the day I ran `make_data.py`.

## How I used AI

I used Claude for planning, code and drafting. `CLAUDE.md` has the instructions I set up, `ai-logs/`
has the chat transcripts, and `AI_NOTES.md` has the mistakes I found and one decision of mine.