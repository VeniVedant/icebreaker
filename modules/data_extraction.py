"""Module for extracting LinkedIn profile data using Tavily Search."""

import time
import json
import requests
import logging
from typing import Dict, Optional, Any

from tavily import TavilyClient

import config

logger = logging.getLogger(__name__)


def extract_linkedin_profile(
    linkedin_profile_url: str,
    api_key: Optional[str] = None,
    mock: bool = False,
) -> Dict[str, Any]:
    """Extract LinkedIn profile data using Tavily Search or loads mock data.

    Supports three modes:
    1. mock=True  → fetch static JSON from local mock_data.json (for testing)
    2. Tavily     → search + extract LinkedIn profile using Tavily API
    3. ProxyCurl  → legacy fallback using ProxyCurl API

    Args:
        linkedin_profile_url: LinkedIn profile URL or person name to search.
        api_key: ProxyCurl API key (legacy fallback). Not needed for Tavily.
        mock: If True, loads mock data from a premade JSON file.

    Returns:
        Dictionary containing the LinkedIn profile data.
    """
    start_time = time.time()

    try:
        if mock:
            return _fetch_mock_data(start_time)

        # Primary: Use Tavily Search
        if config.TAVILY_API_KEY:
            return _extract_with_tavily(linkedin_profile_url, start_time)

        # Fallback: Use ProxyCurl
        if api_key:
            return _extract_with_proxycurl(linkedin_profile_url, api_key, start_time)

        raise ValueError(
            "No extraction method available. Provide either a Tavily API key "
            "(in config.py) or a ProxyCurl API key."
        )

    except Exception as e:
        logger.error(f"Error in extract_linkedin_profile: {e}")
        return {}


# ─── Tavily Search ────────────────────────────────────────────────────────────

def _extract_with_tavily(
    linkedin_url_or_name: str,
    start_time: float,
) -> Dict[str, Any]:
    """Search for a LinkedIn profile using Tavily and return structured data.

    Uses Tavily Search with raw_content to get LinkedIn profile data.
    Input can be a LinkedIn URL or a person's name.
    """
    client = TavilyClient(api_key=config.TAVILY_API_KEY)

    # Determine if input is a URL or a name
    is_url = "linkedin.com" in linkedin_url_or_name.lower()

    if is_url:
        query = f"site:linkedin.com {linkedin_url_or_name}"
        logger.info(f"Searching for LinkedIn profile URL: {linkedin_url_or_name}")
    else:
        query = f"{linkedin_url_or_name} LinkedIn profile site:linkedin.com/in"
        logger.info(f"Searching for '{linkedin_url_or_name}' on LinkedIn via Tavily...")

    search_results = client.search(
        query=query,
        max_results=5,
        include_raw_content=True,
    )

    # Find the best LinkedIn result (most content)
    best_result = None
    best_content_len = 0

    for result in search_results.get("results", []):
        url = result.get("url", "")
        raw_content = result.get("raw_content", "") or ""
        content = result.get("content", "") or ""
        total_len = len(raw_content) + len(content)

        # Prefer linkedin.com/in/ URLs with the most content
        if "linkedin.com/in/" in url and total_len > best_content_len:
            best_result = result
            best_content_len = total_len

    if best_result and best_content_len > 100:
        raw = best_result.get("raw_content", "") or best_result.get("content", "")
        url = best_result.get("url", "")
        logger.info(
            f"Found LinkedIn profile: {url} "
            f"({len(raw)} chars) in {time.time() - start_time:.2f}s"
        )
        return _parse_tavily_content_to_profile(raw, url)

    # Fallback: combine all search results
    logger.warning("No strong LinkedIn result found. Building profile from all search results.")
    return _build_profile_from_search(search_results, linkedin_url_or_name, start_time)


def _parse_tavily_content_to_profile(raw_content: str, url: str) -> Dict[str, Any]:
    """Parse raw extracted content into a structured profile dictionary."""
    profile = {
        "public_identifier": url.rstrip("/").split("/")[-1] if url else "",
        "linkedin_url": url,
        "source": "tavily_search",
        "raw_profile_text": raw_content,
    }

    # Remove empty values
    return {k: v for k, v in profile.items() if v not in ([], "", None)}


def _build_profile_from_search(
    search_results: dict,
    query: str,
    start_time: float,
) -> Dict[str, Any]:
    """Build a profile dictionary from Tavily search results."""
    combined_content = []

    for result in search_results.get("results", []):
        title = result.get("title", "")
        content = result.get("content", "")
        raw = result.get("raw_content", "")
        url = result.get("url", "")

        text = f"Source: {url}\nTitle: {title}\n{raw or content}"
        combined_content.append(text)

    full_text = "\n\n---\n\n".join(combined_content)

    logger.info(
        f"Built profile from {len(combined_content)} search results "
        f"({len(full_text)} chars) in {time.time() - start_time:.2f}s"
    )

    profile = {
        "search_query": query,
        "source": "tavily_search",
        "raw_profile_text": full_text,
    }

    return {k: v for k, v in profile.items() if v not in ([], "", None)}


# ─── Mock Data ────────────────────────────────────────────────────────────────

def _fetch_mock_data(start_time: float) -> Dict[str, Any]:
    """Fetch mock profile data from the local JSON file."""
    logger.info("Using mock data from the local mock_data.json file...")
    try:
        with open(config.MOCK_DATA_PATH, "r") as f:
            data = json.load(f)
            
        data = {
            k: v
            for k, v in data.items()
            if v not in ([], "", None) and k not in ["people_also_viewed", "certifications"]
        }
        if data.get("groups"):
            for group_dict in data.get("groups"):
                group_dict.pop("profile_pic_url", None)
        return data
    except Exception as e:
        logger.error(f"Error reading mock data from {config.MOCK_DATA_PATH}: {e}")
        return {}


# ─── ProxyCurl (Legacy Fallback) ──────────────────────────────────────────────

def _extract_with_proxycurl(
    linkedin_profile_url: str,
    api_key: str,
    start_time: float,
) -> Dict[str, Any]:
    """Extract LinkedIn profile via ProxyCurl API (legacy fallback)."""
    logger.info("Falling back to ProxyCurl API...")

    api_endpoint = "https://nubela.co/proxycurl/api/v2/linkedin"
    headers = {"Authorization": f"Bearer {api_key}"}
    params = {
        "url": linkedin_profile_url,
        "fallback_to_cache": "on-error",
        "use_cache": "if-present",
        "skills": "include",
        "inferred_salary": "include",
        "personal_email": "include",
        "personal_contact_number": "include",
    }

    logger.info(f"Sending API request to ProxyCurl at {time.time() - start_time:.2f}s...")
    response = requests.get(api_endpoint, headers=headers, params=params, timeout=10)

    logger.info(f"Received response at {time.time() - start_time:.2f}s...")

    if response.status_code == 200:
        try:
            data = response.json()
            data = {
                k: v
                for k, v in data.items()
                if v not in ([], "", None) and k not in ["people_also_viewed", "certifications"]
            }
            if data.get("groups"):
                for group_dict in data.get("groups"):
                    group_dict.pop("profile_pic_url", None)
            return data
        except ValueError as e:
            logger.error(f"Error parsing ProxyCurl JSON: {e}")
            return {}
    else:
        logger.error(f"ProxyCurl failed. Status: {response.status_code}")
        return {}