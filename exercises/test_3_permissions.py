"""
Exercise 3: people only find documents they may read.   File: src/vectorstore/chroma_store.py

Give similarity_search() and mmr_search() a new argument, groups=None.
- groups=None: search everything, as today
- groups=["sales"]: only chunks whose metadata["groups"] contains "sales" or "all"
- a chunk with no "groups" is private, so nobody finds it when groups is given
Filter BEFORE scoring. Then a private text can never reach the AI model.
"""

import pytest

from src.vectorstore import DenseSemanticEmbeddings, DocumentChunk, HybridVectorStore


@pytest.fixture
def store():
    store = HybridVectorStore("permissions", DenseSemanticEmbeddings())
    store.add_documents([
        DocumentChunk("Salary band E4 pays 120,000 dollars.", {"source": "salary", "groups": ["hr"]}),
        DocumentChunk("Salary band E5 pays 150,000 dollars.", {"source": "salary-2", "groups": ["hr"]}),
        DocumentChunk("Salary questions go to the people team.", {"source": "contact", "groups": ["all"]}),
        DocumentChunk("Salary draft, not labelled yet.", {"source": "draft"}),
    ])
    return store


@pytest.mark.parametrize("search", ["similarity_search", "mmr_search"])
@pytest.mark.parametrize("groups, expected", [
    (["sales"], {"contact"}),
    (["hr"], {"salary", "salary-2", "contact"}),
    ([], {"contact"}),
    (None, {"salary", "salary-2", "contact", "draft"}),
])
def test_search_respects_groups(store, search, groups, expected):
    results = getattr(store, search)("What does salary band E4 pay?", k=4, groups=groups)
    assert {chunk.metadata["source"] for chunk, _ in results} == expected


def test_private_chunks_do_not_use_up_the_results(store):
    # Filtering after the search would return nothing here, because "hr" chunks score higher
    results = store.similarity_search("What does salary band E4 pay?", k=1, groups=["sales"])
    assert [chunk.metadata["source"] for chunk, _ in results] == ["contact"]
