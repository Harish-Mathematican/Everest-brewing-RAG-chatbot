"""
Score the app on questions with known answers.

    python -m evals.run            free: checks routing and search only
    python -m evals.run --answers  also asks your AI model (about 15 paid calls)

"document" in questions.json is the file that holds the answer. null means that no document
does, so the app should say it can't find it.
"""

import json
import sys
import tempfile
from pathlib import Path

from src.pipeline import EnterpriseRAGPipeline

QUESTIONS = json.loads((Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))


def score(pipeline, questions, with_answers=False):
    """Returns {check name: [True or False for each question]}."""
    results = {"sent to document search": [], "right document first": [], "right document in top 4": []}
    if with_answers:
        results.update({"answer cites the right document": [], "refused when no document has it": []})

    for item in questions:
        expected = item["document"]
        route, _ = pipeline.router.route_query(item["question"])
        found = [c.metadata["source"] for c, _ in pipeline.vector_store.mmr_search(item["question"], k=4)]
        results["sent to document search"].append(route == "knowledge_retrieval")
        if expected:
            results["right document first"].append(found[0] == expected)
            results["right document in top 4"].append(expected in found)

        if with_answers:
            answer = pipeline.query(item["question"], force_route="knowledge_retrieval")
            if answer["mode"] in ("offline", "error"):
                raise SystemExit(f"--answers needs a working AI model. {answer['answer']}")
            if expected:
                cited = [s["source"] for s in answer["sources"] if s["cited"]]
                results["answer cites the right document"].append(expected in cited)
            else:
                results["refused when no document has it"].append(answer["refused"])
    return results


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:  # a fresh index, so your own uploads don't change the score
        app = EnterpriseRAGPipeline(vectorstore_dir=folder, db_path=f"{folder}/eval.db")
        for name, checks in score(app, QUESTIONS, "--answers" in sys.argv).items():
            print(f"{name:34} {sum(checks):2} of {len(checks)}")
