"""
Answers must be backed by real passages. A fake Claude makes these tests free, offline and repeatable.
"""

from types import SimpleNamespace

import pytest

from src.generation import RAGGenerationChain, grounded
from src.vectorstore import DocumentChunk

DOCS = [(DocumentChunk("Every request needs a YubiKey.", {"source": "security.md"}), 0.61),
        (DocumentChunk("Nodes have eight GPUs.", {"source": "gpu.md"}), 0.22)]


def chain_with_claude(reply="", stop_reason="end_turn", error=None):
    """A chain whose Claude always gives this reply. chain.requests records what was sent."""
    chain = RAGGenerationChain()
    chain.provider, chain.requests = "claude", []

    def create(**request):
        chain.requests.append(request)
        if error:
            raise error
        return SimpleNamespace(stop_reason=stop_reason, content=[SimpleNamespace(type="text", text=reply)])

    chain.client = SimpleNamespace(messages=SimpleNamespace(create=create))
    return chain


def test_good_answer_keeps_its_citation():
    chain = chain_with_claude("Every request needs a YubiKey [S1].")
    result = chain.generate_rag_answer("What does a request need?", DOCS)

    assert result["answer"] == "Every request needs a YubiKey [S1]."
    assert [s["cited"] for s in result["sources"]] == [True, False]
    assert "[S1]\nEvery request needs a YubiKey." in chain.requests[0]["messages"][0]["content"]


@pytest.mark.parametrize("reply", [
    "You need a passport.",                      # no citation
    "You need a passport [S9].",                 # a passage that does not exist
    "You need a YubiKey [S1] and a badge [S9].", # one real, one made up
    grounded.REFUSAL,
])
def test_answers_we_cannot_trust_become_a_refusal(reply):
    result = chain_with_claude(reply).generate_rag_answer("What do I need?", DOCS)
    assert result["refused"]
    assert result["answer"] == grounded.REFUSAL
    assert not any(s["cited"] for s in result["sources"])


def test_no_passages_means_no_paid_call():
    chain = chain_with_claude("Anything [S1].")
    assert chain.generate_rag_answer("Hello?", [])["refused"]
    assert chain.requests == []


@pytest.mark.parametrize("problem", [{"error": ConnectionError()}, {"stop_reason": "max_tokens"}])
def test_a_failed_call_is_shown_as_an_error(problem):
    result = chain_with_claude("Half an ans", **problem).generate_rag_answer("What do I need?", DOCS)
    assert result["mode"] == "error"
    assert "could not answer" in result["answer"]


def test_offline_mode_says_so():
    chain = RAGGenerationChain()
    chain.provider = "offline"
    result = chain.generate_rag_answer("What does a request need?", DOCS)
    assert result["mode"] == "offline"
    assert "no AI model is connected" in result["answer"]
