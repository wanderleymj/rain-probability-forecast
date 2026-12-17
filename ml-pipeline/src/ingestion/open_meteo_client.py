from typing import Any
import requests


def fetch_open_meteo_json(
    url: str,
    params: dict[str, Any],
    timeout: int = 60,
) -> dict[str, Any]:
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()