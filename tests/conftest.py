"""
Tests never use a real key, even if your .env has one, so running them is always free.
This file runs before the app is imported, and load_dotenv() does not replace values already set.
"""

import os

for name in ("ANTHROPIC_API_KEY", "GROQ_API_KEY", "OPENAI_API_KEY"):
    os.environ[name] = ""
