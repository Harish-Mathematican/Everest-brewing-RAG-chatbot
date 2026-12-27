"""
Exercise 4: add keyword search and beat the score.   File: src/vectorstore/chroma_store.py

The word-hash search finds the right document first for only 6 of 12 questions. Rare words such
as "efConstruction" or "lambda" should count for more than common words such as "the" and "how".
BM25 does that. Write HybridVectorStore.keyword_search(query, k=4), which returns
[(chunk, score), ...] with the best first, like similarity_search().
"""

import pytest

from evals.run import QUESTIONS
from src.pipeline import EnterpriseRAGPipeline


@pytest.fixture
def store(tmp_path):
    return EnterpriseRAGPipeline(str(tmp_path), str(tmp_path / "eval.db")).vector_store


def test_a_rare_word_finds_its_document(store):
    chunk, _ = store.keyword_search("What is the efConstruction setting for HNSW?", k=1)[0]
    assert chunk.metadata["source"].startswith("05")


def test_no_matching_word_gives_no_results(store):
    assert store.keyword_search("zebra", k=4) == []


def test_keyword_search_beats_the_word_hash_search(store):
    answerable = [q for q in QUESTIONS if q["document"]]
    first = [store.keyword_search(q["question"], k=1)[0][0].metadata["source"] for q in answerable]
    assert sum(found == q["document"] for found, q in zip(first, answerable)) >= 9
