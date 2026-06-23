"""Configuration settings for the Icebreaker Bot."""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Google Gemini API settings
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")

# Model settings
LLM_MODEL_ID = "gemini-2.5-flash"
EMBEDDING_MODEL_ID = "gemini-embedding-001"

# Tavily Search API (primary extraction method)
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY", "")

# ProxyCurl API settings (legacy fallback)
PROXYCURL_API_KEY = os.environ.get("PROXYCURL_API_KEY", "")

# Mock data configuration
MOCK_DATA_PATH = os.path.join(os.path.dirname(__file__), "mock_data.json")

# Query settings
SIMILARITY_TOP_K = 5
TEMPERATURE = 0.0
MAX_NEW_TOKENS = 500

# Node settings
CHUNK_SIZE = 500

# LLM prompt templates
INITIAL_FACTS_TEMPLATE = """
You are an AI assistant that provides detailed answers based on the provided context.

Context information is below:

{context_str}

Based on the context provided, list 3 interesting facts about this person's career or education.

Answer in detail, using only the information provided in the context.
"""

USER_QUESTION_TEMPLATE = """
You are an AI assistant that provides detailed answers to questions based on the provided context.

Context information is below:

{context_str}

Question: {query_str}

Answer in full details, using only the information provided in the context. If the answer is not available in the context, say "I don't know. The information is not available on the LinkedIn page."
"""
