# ⚡ #GyanLabs-Enterprise-RAG: Advanced Multi-Source Retrieval-Augmented Generation Platform

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit UI](https://img.shields.io/badge/Streamlit-Interactive%20UI-FF4B4B.svg)](https://streamlit.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-REST%20Endpoints-009688.svg)](https://fastapi.tiangolo.com/)
[![Vector Search](https://img.shields.io/badge/Vector%20Search-MMR%20%2B%20Cosine-8A2BE2.svg)](https://github.com/langchain-ai/langchain)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

> [!NOTE]
> **Educational & Research Demonstration Disclaimer:**  
> This project, including the fictitious enterprise identity ("#Gyan Labs / HashGyan Technologies"), simulated technical whitepapers, and sample telemetry datasets, is created strictly for **educational, open-source portfolio demonstration, and technical RAG research**. All architectural benchmarks, server node identifiers, and company datasets are entirely synthetic. Any resemblance to real organizations is purely coincidental.

**#GyanLabs-Enterprise-RAG** is a modular **Retrieval-Augmented Generation (RAG)** learning project for asking questions about company documents. It combines **multi-source document ingestion** (Web URLs, PDFs, Markdown, CSV, JSON), **semantic intent query routing**, **vector search with Maximal Marginal Relevance (MMR)**, and **Natural Language Text-to-SQL analytics**.

---

## 🌟 Key Architectural Innovations

```mermaid
flowchart TD
    subgraph Ingestion ["1. Multi-Source Ingestion Engine"]
        URLs["Web URLs & Articles"]
        PDFs["PDF Documents & Whitepapers"]
        Docs["Markdown & Technical Specs"]
        CSVData["Tabular CSV Datasets"]
    end

    subgraph CoreEngine ["2. RAG Core Pipeline (src/)"]
        Chunker["Recursive Semantic Text Splitter"]
        Embedder["Dense Sentence & Vector Embeddings"]
        VectorDB["Hybrid Vector Store (MMR & Cosine)"]
        Router["Semantic Intent Router (4 Routes)"]
        SQLAgent["Natural Language Text-to-SQL Agent"]
        FastFAQ["Cached Enterprise FAQ"]
        SmallTalk["Conversational Agent"]
    end

    subgraph Synthesis ["3. Grounding & Synthesis"]
        Grounding["Source-Grounded Prompt Engine"]
        LLM["Claude / Groq / OpenAI / Offline"]
        Citations["Grounded Citation & Latency Tracker"]
    end

    subgraph Interfaces ["4. Production Delivery Interfaces"]
        StreamlitUI["Interactive Streamlit Dashboard (app.py)"]
        RESTAPI["FastAPI REST Endpoints (api.py)"]
    end

    Ingestion --> Chunker
    Chunker --> Embedder
    Embedder --> VectorDB

    StreamlitUI <--> Router
    RESTAPI <--> Router

    Router --> VectorDB
    Router --> SQLAgent
    Router --> FastFAQ
    Router --> SmallTalk

    VectorDB --> Grounding
    Grounding --> LLM
    LLM --> Citations
    Citations --> StreamlitUI
```

---

## 🚀 Feature Matrix & Capabilities

| Feature | Technical Implementation | Benefit |
| :--- | :--- | :--- |
| **🌐 Multi-Source Ingestion** | `WebURLLoader`, `UniversalDocumentLoader` | Scrapes live URLs, parses PDFs, Markdown, JSON, Text, and CSV files in real-time. |
| **✂️ Semantic Recursive Chunking** | `RecursiveTextSplitter` | Splits long documents with sliding window overlap while preserving section context and metadata. |
| **🎯 Semantic Intent Routing** | `SemanticIntentRouter` | Classifies queries into Knowledge Retrieval, Text-to-SQL, Fast FAQ, or Conversational chat with confidence scores. |
| **🔍 Hybrid Vector Search + MMR** | `HybridVectorStore` | Maximal Marginal Relevance (MMR) re-ranking balances semantic relevance with informational diversity. |
| **📊 Database Questions** | `SQLAnalyticsAgent` | Picks one of four prepared SQL queries from keywords in the question. |
| **🛡️ Checked Citations** | `grounded.py`, `RAGGenerationChain` | Answers only from the passages found. An answer with no citation, or a made-up one, becomes "I can't find that". |
| **⚡ Offline Mode** | `DenseSemanticEmbeddings` | Works without an API key. It shows the closest passages and says that no AI model is connected. |

---

## 📁 Repository Structure

```text
Project HashGyan/RAG/
├── data/                            # Sample enterprise documents & SQLite analytics
│   ├── enterprise_docs/             # Technical whitepapers and architecture specs
│   │   ├── 01_agentic_ai_orchestration.md
│   │   ├── 02_hybrid_vector_retrieval_and_mmr.md
│   │   ├── 03_zero_trust_security_and_governance.md
│   │   └── 04_high_performance_gpu_clusters.md
│   └── enterprise_analytics.db      # SQLite relational analytics database
├── src/                             # Core Python Engine
│   ├── __init__.py
│   ├── config.py                    # Global configuration & environment settings
│   ├── ingestion/                   # Document loaders & semantic text splitters
│   │   ├── __init__.py
│   │   ├── text_splitter.py         # Recursive character text chunker
│   │   ├── document_loader.py       # Universal document loader (PDF, MD, CSV, JSON)
│   │   └── url_loader.py            # Clean web article scraper
│   ├── vectorstore/                 # Vector embeddings & database
│   │   ├── __init__.py
│   │   ├── embeddings.py            # SentenceTransformers & Dense vectorizer
│   │   └── chroma_store.py          # Vector store with MMR re-ranking
│   ├── router/                      # Semantic intent query routing
│   │   ├── __init__.py
│   │   └── intent_router.py         # Query classifier (4 routes)
│   ├── generation/                  # Grounded synthesis & Text-to-SQL
│   │   ├── __init__.py
│   │   ├── grounded.py              # Prompt with numbered passages & citation check
│   │   ├── prompts.py               # Small talk & SQL prompts
│   │   ├── rag_chain.py             # LLM inference & citation tracking
│   │   └── sql_agent.py             # NL-to-SQL query engine
│   └── pipeline.py                  # Central enterprise RAG coordinator
├── tests/
│   ├── __init__.py
│   └── test_*.py                    # Free tests, no key needed
├── evals/                           # 15 test questions and the score
├── exercises/                       # Tests for you to make pass
├── docs/UPGRADE_GUIDE.md            # What changed and why
├── app.py                           # Interactive Streamlit Web UI
├── api.py                           # FastAPI REST API endpoints
├── run_app.bat                      # Windows launcher
├── pyproject.toml                   # Project packaging specification
├── requirements.txt                 # Frozen dependencies
├── .env.example                     # Environment variables sample
├── LICENSE                          # MIT License
└── README.md                        # Project documentation
```

---

## ⚡ Quickstart & Installation

### 1. Clone & Set Up Virtual Environment

```bash
git clone https://github.com/Harish-Mathematican/Everest-brewing-RAG-chatbot.git
cd Everest-brewing-RAG-chatbot

python3 -m venv .venv      # Windows: python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment (Optional)

Create a `.env` file (or copy `.env.example`):
```ini
ANTHROPIC_API_KEY=
CLAUDE_MODEL=claude-opus-5-6
```
Get a key at https://platform.claude.com and never put `.env` on GitHub. For practice, `claude-haiku-5-5` costs much less.
Groq and OpenAI keys work too, after `pip install groq` or `pip install openai`. With no key, the app runs in offline mode.

---

## 🖥️ Launching the Application

### Option A: Launch Interactive Streamlit Dashboard
```bash
streamlit run app.py
```
*(Or run `./run_app.sh` on Linux and Mac, or double-click `run_app.bat` on Windows.)*

👉 Open **`http://localhost:8501`** in your browser.

### Option B: Launch FastAPI REST Microservice
```bash
python api.py
```
👉 Open Swagger API Docs at **`http://localhost:8000/docs`**.

---

## 🧪 Testing & Verification

Score the search on 15 test questions (free, no key needed):
```bash
python -m evals.run
```
The steps behind this version, the scores and four exercises are in [docs/UPGRADE_GUIDE.md](docs/UPGRADE_GUIDE.md).

Run the automated Pytest test suite:
```bash
python -m pytest tests/ -v
```

---

## ⚖️ Legal & Educational Notice

This project and its associated datasets, documentation, and simulated company structures ("#Gyan Labs / HashGyan Technologies") are developed strictly for **educational, instructional, research, and non-commercial portfolio demonstrations**. All data records and technical whitepapers are synthetically generated.

---

## 📜 License

Distributed under the [MIT License](LICENSE).  
Developed by **Harish Dhakal** (#Gyan Labs AI Systems Demo).
