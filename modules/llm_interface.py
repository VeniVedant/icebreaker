"""Module for interfacing with Google Gemini LLMs."""

import logging
from typing import Optional

from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

import config

logger = logging.getLogger(__name__)

def create_gemini_embedding() -> GoogleGenAIEmbedding:
    """Creates a Google Gemini Embedding model for vector representation.
    
    Returns:
        GoogleGenAIEmbedding model.
    """
    embedding = GoogleGenAIEmbedding(
        model_name=config.EMBEDDING_MODEL_ID,
        api_key=config.GOOGLE_API_KEY,
    )
    logger.info(f"Created Gemini Embedding model: {config.EMBEDDING_MODEL_ID}")
    return embedding

def create_gemini_llm(
    temperature: float = config.TEMPERATURE,
) -> GoogleGenAI:
    """Creates a Google Gemini LLM for generating responses.
    
    Args:
        temperature: Temperature for controlling randomness in generation (0.0 to 1.0).
        
    Returns:
        GoogleGenAI model.
    """
    llm = GoogleGenAI(
        model=config.LLM_MODEL_ID,
        api_key=config.GOOGLE_API_KEY,
        temperature=temperature,
    )
    
    logger.info(f"Created Gemini LLM model: {config.LLM_MODEL_ID}")
    return llm

def change_llm_model(new_model_id: str) -> None:
    """Change the LLM model to use.
    
    Args:
        new_model_id: New LLM model ID to use.
    """
    global config
    config.LLM_MODEL_ID = new_model_id
    logger.info(f"Changed LLM model to: {new_model_id}")