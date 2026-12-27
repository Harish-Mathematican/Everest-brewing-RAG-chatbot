# Document assistant (RAG)

[![tests](https://github.com/Harish-Mathematican/Everest-brewing-RAG-chatbot/actions/workflows/tests.yml/badge.svg)](https://github.com/Harish-Mathematican/Everest-brewing-RAG-chatbot/actions/workflows/tests.yml)

Ask a question in plain English. The app finds the right passages in your documents and answers from them, with sources. If the documents don't hold the answer, it says "I can't find that in the documents."

> **This is a practice project.** The company, documents and numbers are made up.

![The app answering a security question, with the passages it used listed below](docs/screenshot.png)

*The screenshot shows offline mode, which needs no key: the app shows the closest passages instead of a written answer.*

## How it works

```mermaid
flowchart LR
    Q[Question] --> R{Where to look?}
    R -->|Documents| S[Find the closest passages]
    R -->|Numbers| D[(Database)]
    R -->|Common question| F[Saved answer]
    S --> M[AI model writes an answer with sources]
    M --> C{Are the sources real?}
    C -->|Yes| A[Show the answer]
    C -->|No| N["I can't find that"]
```

| Part | File | What it does |
|---|---|---|
| Reading documents | `src/ingestion/` | Loads PDF, Markdown, CSV, JSON and web pages, and splits them into passages |
| Search | `src/vectorstore/` | Turns words into numbers with a stable hash and avoids near-duplicate passages (MMR) |
| Choosing a route | `src/router/` | Keyword rules |
| Answering | `src/generation/grounded.py` | Numbers the passages, asks the model to cite them, and checks each citation |
| Database questions | `src/generation/sql_agent.py` | Picks one of four prepared SQL queries |

## Run it on Linux

```bash
git clone https://github.com/Harish-Mathematican/Everest-brewing-RAG-chatbot.git
cd Everest-brewing-RAG-chatbot
./run_app.sh
```

Open http://localhost:8501. The first start takes a few minutes, because it installs the packages. On Ubuntu, if it stops at `venv`, run `sudo apt install python3-venv` first. The same commands work on macOS. On Windows, use `run_app.bat`.

To use the API instead:

```bash
source .venv/bin/activate
python api.py
```

Then open http://localhost:8000/docs.

## Connect an AI model (optional)

```bash
cp .env.example .env
```

Put your [Claude API key](https://platform.claude.com) after `ANTHROPIC_API_KEY=` in `.env`. Never put that file on GitHub. Calls cost money. For practice, set `CLAUDE_MODEL=claude-haiku-5-5`, which costs much less. Groq and OpenAI keys work too, after `pip install groq` or `pip install openai`.

## How good is it?

`python -m evals.run` asks 15 test questions. It is free and needs no key.

| Check | Score |
|---|---|
| Sent to the right place | 9 of 15 |
| Right document first | 6 of 12 |
| Right document in the top 4 | 10 of 12 |

These scores are the starting point. [The upgrade guide](docs/UPGRADE_GUIDE.md) explains what was fixed so far and the four improvements that come next, each with tests in `exercises/`.

```bash
python -m pytest tests -q
```

## Limits

- Search matches words, not meaning. "Holiday" does not find "vacation".
- The database part does not yet open its file as read-only. That is the first exercise.
- There are no user accounts, so everyone sees every document. That is the third exercise.
- A checked citation proves that the passage exists, not that it supports the sentence.

## License

[MIT](LICENSE)
