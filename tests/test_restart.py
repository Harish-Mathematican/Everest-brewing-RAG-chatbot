"""
The search must work after the app restarts.

The older tests build the index and search it in one run of Python, so they could not see the
bug: each run of Python gave words different positions. Here a second Python does the search.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from src.vectorstore import DenseSemanticEmbeddings, HybridVectorStore

ROOT = Path(__file__).resolve().parent.parent

SCRIPT = """
import sys
from src.vectorstore import DenseSemanticEmbeddings, DocumentChunk, HybridVectorStore

store = HybridVectorStore("restart", DenseSemanticEmbeddings(), persist_directory=sys.argv[2])
if sys.argv[1] == "build":
    store.add_documents([DocumentChunk("Every request needs a YubiKey hardware token."),
                         DocumentChunk("Nodes have eight H100 GPUs joined by InfiniBand.")])
else:
    chunk, score = store.similarity_search("Which hardware token does a request need?", k=1)[0]
    print(round(score, 6), chunk.page_content)
"""


def run(step, folder, seed):
    # A different PYTHONHASHSEED each time is what a restart does to Python's hash()
    env = {**os.environ, "PYTHONHASHSEED": str(seed)}
    done = subprocess.run([sys.executable, "-c", SCRIPT, step, str(folder)], cwd=ROOT, env=env,
                          capture_output=True, text=True, check=True)
    return done.stdout


def test_search_gives_the_same_result_after_a_restart(tmp_path):
    run("build", tmp_path, seed=1)
    results = {run("search", tmp_path, seed=s) for s in (1, 2, 3)}
    assert len(results) == 1
    assert "YubiKey" in results.pop()


def test_index_saved_by_the_old_version_is_repaired(tmp_path):
    old = [{"doc_id": "1", "content": "Refunds take five days.", "embedding": [1.0] + [0.0] * 383, "metadata": {}}]
    path = tmp_path / "old_store.json"
    path.write_text(json.dumps(old), encoding="utf-8")

    store = HybridVectorStore("old", DenseSemanticEmbeddings(), persist_directory=str(tmp_path))
    _, score = store.similarity_search("Refunds take five days.", k=1)[0]

    assert score > 0.99
    assert json.loads(path.read_text(encoding="utf-8"))["signature"] == "word-hash-md5-384"
