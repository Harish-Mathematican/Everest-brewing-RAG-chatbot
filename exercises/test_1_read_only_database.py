"""
Exercise 1: make the SQL console truly read-only.   File: src/generation/sql_agent.py

execute_query() allows any SQL that starts with SELECT or WITH. But SQLite also accepts
"WITH ... DELETE", so the console can delete data today.
"""

import sqlite3

import pytest

from src.generation import SQLAnalyticsAgent


@pytest.fixture
def agent(tmp_path):
    return SQLAnalyticsAgent(db_path=str(tmp_path / "test.db"))


def test_with_delete_is_blocked(agent):
    with pytest.raises((sqlite3.Error, ValueError)):
        agent.execute_query("WITH x AS (SELECT 1) DELETE FROM ai_projects")
    assert agent.execute_query("SELECT COUNT(*) AS n FROM ai_projects")["rows"] == [{"n": 4}]


def test_normal_questions_still_work(agent):
    assert agent.execute_query("WITH x AS (SELECT 1 AS n) SELECT n FROM x")["rows"] == [{"n": 1}]
    assert agent.generate_and_execute("List all GPU nodes")["row_count"] == 6
