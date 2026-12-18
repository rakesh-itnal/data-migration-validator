"""Fetch target-system customer records from a configurable REST endpoint."""

import os

import pandas as pd
import requests


def fetch_api_data(api_url: str | None = None) -> pd.DataFrame:
    """Fetch target records; use the demo fixture only when the request fails."""
    selected_url = api_url or os.getenv(
        "TARGET_API_URL",
        "https://jsonplaceholder.typicode.com/users",
    )

    try:
        response = requests.get(selected_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            raise ValueError("Target API response must be a JSON array of records.")
        if any(not isinstance(record, dict) for record in data):
            raise ValueError("Every target API record must be a JSON object.")

        print("API data fetched successfully.")
        return pd.DataFrame(data)

    except requests.exceptions.RequestException as exc:
        print(f"Error fetching API data: {exc}")
        print("Using fallback sample API data because the target API is unavailable.")
        fallback_data = [
            {"id": 1, "name": "John Doe"},
            {"id": 2, "name": "Alice Smith"},
            {"id": 3, "name": "Bob Brown"},
            {"id": 4, "name": "Emma Wilson"},
        ]
        return pd.DataFrame(fallback_data)
