"""Tests for llm_interface module - Gemini model creation."""

import config
from modules.llm_interface import create_gemini_llm, create_gemini_embedding, change_llm_model


def test_create_gemini_embedding():
    embedding = create_gemini_embedding()

    # Verify the actual properties of the created object
    assert embedding.model_name == config.EMBEDDING_MODEL_ID


def test_create_gemini_llm():
    llm = create_gemini_llm(temperature=0.7)

    assert llm.model == config.LLM_MODEL_ID
    assert llm.temperature == 0.7


def test_change_llm_model():
    original_model = config.LLM_MODEL_ID
    new_model = "gemini-1.5-pro"

    change_llm_model(new_model)

    assert config.LLM_MODEL_ID == new_model

    # Cleanup config state
    config.LLM_MODEL_ID = original_model
