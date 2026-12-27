# How this app was upgraded

Each step below is one commit, so you can read the change with `git show`. Try to explain
each step aloud before you read the interview answer.

| | Before | After |
|---|---|---|
| Right document after a restart | changed at random | the same every time |
| Answer without a source | shown | replaced with "I can't find that in the documents." |
| Failed AI call | hidden behind a simpler answer | shown as an error |
| Score on test questions | none | `python -m evals.run` |
| Tests | 6 | 19 |

## Run it

```bash
./run_app.sh                       # Linux and Mac
source .venv/bin/activate          # turn on the environment for the commands below
python -m pytest tests -q          # free, uses no key
python -m evals.run                # free, scores routing and search
python -m evals.run --answers      # about 15 paid calls to your AI model
```

To use Claude, copy the settings file with `cp .env.example .env` and add your key to `.env`.

## Step 1: easy to run on Linux

**What changed:** a Linux launcher, two missing packages, a correct clone address, and tests that
run on GitHub for every pull request.

**Interview question:** "It works on your laptop. How do you know it works on mine?"
**Answer:** the packages are listed, and GitHub installs them on a clean Linux machine and runs the tests.

## Step 2: search that survives a restart

**The bug:** `embeddings.py` turns each word into a position with a hash. It used Python's `hash()`,
which gives different numbers each time Python starts. The saved index and a new question then
used different positions for the same word.

**The fix:** `stable_hash()` uses MD5, so a word always gets the same number. The index file also
records which embedding made it. If that changes, `_re_embed()` makes new vectors from the saved text.

**Why the tests missed it:** they built the index and searched it in one run of Python.
`tests/test_restart.py` searches from a second one.

**Interview question:** "Search was good yesterday and bad today, but no code changed. What do you check?"
**Answer:** what changed between saving the vectors and searching them. Compare the vector for one word
across two runs, then check the embedding model and its version.

## Step 3: answers you can check

**What changed:** `src/generation/grounded.py` does three small jobs.

1. `build_prompt()` numbers the passages: `[S1]`, `[S2]`.
2. `SYSTEM` tells the model to use only those passages and to cite them.
3. `check_answer()` reads the citations. If there are none, or one is made up, the user sees the refusal.

**The limit:** this proves that the cited passage exists. It does not prove that the passage supports
the sentence. Checking that needs people or a second model, on a sample of answers.

**Interview question:** "How do you stop the model from making things up?"
**Answer:** you can't stop it completely. Give it only relevant passages, let it say "I can't find that",
check the citations in code, and measure how often it is right.

## Step 4: a score

**What changed:** `evals/questions.json` holds 15 questions. Twelve have an answer in the documents and
three do not. `evals/run.py` scores the app on them.

The score today, before the exercises:

| Check | Score |
|---|---|
| Sent to document search | 9 of 15 |
| Right document first | 6 of 12 |
| Right document in the top 4 | 10 of 12 |

These are weak numbers, and that is useful: you now know what to fix, and you can prove that you fixed it.
Fifteen questions are enough to learn with. A real project needs more, written by the people who use it.

**Interview question:** "How do you know your change made the app better?"
**Answer:** I run the same questions before and after, and I keep a test that fails if the score drops.

## Your turn: four exercises

The tests are ready and fail today. Write the code until they pass, and commit after each one.

| Exercise | You learn | Run | Time (a guess) |
|---|---|---|---|
| 1. Read-only database | Limit what code can do, not only what it is asked to do | `python -m pytest exercises/test_1_read_only_database.py -q` | 45 min |
| 2. Router | A safe default when the app is not sure | `python -m pytest exercises/test_2_router.py -q` | 1.5 h |
| 3. Permissions | Filter before searching, so private text never reaches the model | `python -m pytest exercises/test_3_permissions.py -q` | 2 h |
| 4. Keyword search | BM25, and proving an improvement with numbers | `python -m pytest exercises/test_4_keyword_search.py -q` | 3 h |

After each exercise, run `python -m pytest tests -q` too, so that you know nothing else broke.

**Hints**

1. SQLite can open a file as read-only. Look up `mode=ro` and `uri=True` in the `sqlite3` documentation.
2. Decide what the database holds. Send a question there only if it asks about one of those things.
   When nothing matches, choose document search, because it can say "I can't find that".
3. Write one small function that says if a chunk is allowed, and use it in both searches.
4. For each word in the question: count it in the chunk, and give rare words more weight.
   Test it by hand on two short sentences first.

When exercise 4 passes, use `keyword_search()` in `pipeline.py`, run the score again, and raise the
numbers in `tests/test_evals.py`.
