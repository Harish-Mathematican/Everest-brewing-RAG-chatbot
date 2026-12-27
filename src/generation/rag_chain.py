"""
#Gyan Labs - RAG Synthesis Chain & Grounded Generation Engine
=============================================================
Sends the retrieved passages to an AI model (Claude, Groq or OpenAI) and returns an answer
whose citations have been checked. Without a key it shows the closest passages instead.
"""

from typing import List, Dict, Any, Tuple
import re
import time
from src.ingestion.text_splitter import DocumentChunk
from src.generation import grounded
from src.generation.prompts import SMALL_TALK_PROMPT
from src.config import (
    ANTHROPIC_API_KEY, CLAUDE_MODEL, CLAUDE_MAX_TOKENS,
    GROQ_API_KEY, OPENAI_API_KEY, DEFAULT_LLM_MODEL, TEMPERATURE, MAX_TOKENS
)

OPENAI_MODEL = "gpt-4o-mini"
SMALL_TALK_OFFLINE = (
    "Hello! I am the #Gyan Labs Knowledge Assistant. How can I assist you with our AI "
    "architectures, documentation, or infrastructure analytics?"
)


def plain(text: str, length: int) -> str:
    """The start of a passage without Markdown marks, so a heading does not fill the screen."""
    return " ".join(re.sub(r"[#*`]", "", text).split())[:length]


class RAGGenerationChain:
    def __init__(self, model_name: str = DEFAULT_LLM_MODEL):
        """
        Uses the first provider that has a key. A key without its package raises ImportError
        here, so you see the problem at once instead of quietly getting offline answers.
        """
        self.model_name = model_name
        self.provider = "offline"
        self.client = None

        if ANTHROPIC_API_KEY:
            import anthropic
            self.provider, self.client = "claude", anthropic.Anthropic(api_key=ANTHROPIC_API_KEY, timeout=60.0)
        elif GROQ_API_KEY:
            from groq import Groq
            self.provider, self.client = "groq", Groq(api_key=GROQ_API_KEY)
        elif OPENAI_API_KEY:
            from openai import OpenAI
            self.provider, self.client = "openai", OpenAI(api_key=OPENAI_API_KEY)

    def _call_llm(self, system: str, prompt: str) -> str:
        if self.provider == "claude":
            response = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=CLAUDE_MAX_TOKENS,
                system=system,
                messages=[{"role": "user", "content": prompt}]
            )
            if response.stop_reason != "end_turn":  # cut off or declined: not a full answer
                raise RuntimeError(f"Claude stopped early: {response.stop_reason}")
            return "".join(block.text for block in response.content if block.type == "text").strip()

        # Groq and OpenAI share the same request shape
        response = self.client.chat.completions.create(
            model=self.model_name if self.provider == "groq" else OPENAI_MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS
        )
        return response.choices[0].message.content.strip()

    def generate_rag_answer(
        self,
        query: str,
        retrieved_docs: List[Tuple[DocumentChunk, float]]
    ) -> Dict[str, Any]:
        """
        Answers from the retrieved passages. "mode" tells the reader what they are looking at:
        a provider name, "offline" (no model, just the closest passages) or "error".
        """
        start_time = time.time()
        passages = [chunk.page_content.strip() for chunk, _ in retrieved_docs]
        mode = self.provider

        if not passages:
            result = {"answer": grounded.REFUSAL, "cited": [], "refused": True}
        elif self.provider == "offline":
            result = self._closest_passages(passages)
        else:
            try:
                text = self._call_llm(grounded.SYSTEM, grounded.build_prompt(query, passages))
                result = grounded.check_answer(text, len(passages))
            except Exception as e:
                print(f"Warning: {self.provider} call failed: {e}")
                mode = "error"
                result = {
                    "answer": f"The AI model could not answer ({type(e).__name__}). Check your API key and try again.",
                    "cited": [], "refused": False
                }

        sources = [
            {
                "label": f"S{n}",
                "source": chunk.metadata.get("source", f"Doc-{n}"),
                "title": chunk.metadata.get("title", chunk.metadata.get("source", f"Doc-{n}")),
                "score": round(score, 3),
                "cited": n in result["cited"],
                "preview": plain(chunk.page_content, 160) + "..."
            }
            for n, (chunk, score) in enumerate(retrieved_docs, start=1)
        ]
        return {
            "answer": result["answer"],
            "refused": result["refused"],
            "mode": mode,
            "sources": sources,
            # How close the best passage is to the question. It is not a chance of being right.
            "confidence_score": max((s["score"] for s in sources), default=0.0),
            "latency_seconds": round(time.time() - start_time, 3)
        }

    def _closest_passages(self, passages: List[str]) -> Dict[str, Any]:
        shown = [plain(text, 400) for text in passages[:2]]
        quotes = "\n\n".join(f"> {text} [S{n}]" for n, text in enumerate(shown, start=1))
        return {
            "answer": f"**Offline mode: no AI model is connected.** These are the closest passages:\n\n{quotes}",
            "cited": list(range(1, len(shown) + 1)), "refused": False
        }

    def generate_small_talk_answer(self, query: str) -> str:
        if self.provider == "offline":
            return SMALL_TALK_OFFLINE
        try:
            return self._call_llm("You are a friendly assistant.", SMALL_TALK_PROMPT.format(question=query))
        except Exception as e:
            print(f"Warning: {self.provider} call failed: {e}")
            return SMALL_TALK_OFFLINE
