"""Fetching stock tickers and actual organization names."""

import requests
import os

fmp_api_key = os.getenv("FMP_API_KEY")
base_url = "https://financialmodelingprep.com/api/v3"


def search_ticker(url: str):
    try:
        resp = requests.get(url, timeout=5)
        if resp.status_code != 200:
            print("FMP ERROR:", resp.status_code, resp.text[:200])
            return []
        return resp.json()
    except Exception as e:
        print("FMP REQUEST FAILED:", e)
        return []


def matching_possible_tickers(query: str, api_key=None, limit: int = 1):
    if not query:
        return None

    cleaned = query.strip().upper()

    if len(cleaned) > 5:
        return None

    return {
        "ticker": cleaned,
        "name": cleaned,
    }