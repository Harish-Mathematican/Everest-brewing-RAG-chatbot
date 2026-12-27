"""
Exercise 2: send questions to the right place.   File: src/router/intent_router.py

Today "What is the capital of France?" gets a table of servers, because the router always
picks the closest route, even when nothing is close.
"""

import pytest

from evals.run import QUESTIONS
from src.router import SemanticIntentRouter

ROUTER = SemanticIntentRouter()


@pytest.mark.parametrize("question", [q["question"] for q in QUESTIONS])
def test_document_questions_go_to_document_search(question):
    assert ROUTER.route_query(question)[0] == "knowledge_retrieval"


@pytest.mark.parametrize("question, route", [
    ("List all GPU compute nodes and their hourly costs", "structured_sql"),
    ("How many compute nodes do we have in total?", "structured_sql"),
    ("Show the budget of all projects", "structured_sql"),
    ("Hello!", "small_talk"),
    ("Thanks a lot", "small_talk"),
    ("What is Gyan Labs?", "fast_faq"),
])
def test_other_routes_still_work(question, route):
    assert ROUTER.route_query(question)[0] == route
