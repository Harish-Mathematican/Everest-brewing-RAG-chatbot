"""The score itself needs a test, and search must not get worse than it is today."""

import re

from evals.run import QUESTIONS, score
from src.generation import grounded
from src.pipeline import EnterpriseRAGPipeline


def test_search_does_not_get_worse(tmp_path):
    pipeline = EnterpriseRAGPipeline(str(tmp_path), str(tmp_path / "eval.db"))
    results = score(pipeline, QUESTIONS)
    # Raise these numbers when you improve the search
    assert sum(results["right document first"]) >= 6
    assert sum(results["right document in top 4"]) >= 10


def test_answers_are_scored(tmp_path):
    pipeline = EnterpriseRAGPipeline(str(tmp_path), str(tmp_path / "eval.db"))
    chain = pipeline.rag_chain
    chain.provider = "claude"

    def fake_model(system, prompt):
        """Cites the passage that mentions YubiKey, and otherwise says it can't find the answer."""
        for number, text in re.findall(r"\[S(\d+)\]\n(.*?)(?=\n\n\[S\d+\]\n|\n\nQuestion:)", prompt, re.S):
            if "YubiKey" in text:
                return f"A YubiKey [S{number}]."
        return grounded.REFUSAL

    chain._call_llm = fake_model
    questions = [QUESTIONS[0], {"question": "How is faithfulness calculated?", "document": "06_x.md"}]
    results = score(pipeline, questions, with_answers=True)
    assert results["answer cites the right document"] == [True, False]
