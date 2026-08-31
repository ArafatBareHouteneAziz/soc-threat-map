import asyncio
import base64
import os
from typing import Any

import httpx

# Security Onion (optional pull). Set SO_PULL=1 to enable Elasticsearch polling.
SO_PULL = os.getenv("SO_PULL", "0").strip().lower() in {"1", "true", "yes", "on"}
SO_URL = os.getenv("SO_URL", "https://172.20.19.68:9200")
SO_USER = os.getenv("SO_USER", "admin@gmail.com")
SO_PASS = os.getenv("SO_PASS", "Admin1234*")

# FortiSIEM is push-only by default (webhook → /api/incident or /submit).
# Set FSIEM_PULL=1 only if you also want the app to poll FortiSIEM's REST API.
FSIEM_PULL = os.getenv("FSIEM_PULL", "0").strip().lower() in {"1", "true", "yes", "on"}
FSIEM_URL = os.getenv("FSIEM_URL", "https://165.210.33.240/phoenix/rest")
FSIEM_USER = os.getenv("FSIEM_USER", "SOC_MONITOR")
FSIEM_PASS = os.getenv("FSIEM_PASS", "Test@123")

_es_client = None


def _fortisiem_auth() -> str:
    return base64.b64encode(f"{FSIEM_USER}:{FSIEM_PASS}".encode()).decode()


def create_es_client():
    global _es_client
    if not SO_PULL:
        _es_client = None
        return
    try:
        from elasticsearch import AsyncElasticsearch

        _es_client = AsyncElasticsearch(
            [SO_URL], basic_auth=(SO_USER, SO_PASS), verify_certs=False
        )
    except Exception:
        _es_client = None


async def close_es_client() -> None:
    global _es_client
    if _es_client is not None:
        await _es_client.close()
        _es_client = None


async def fetch_security_onion() -> tuple[list[dict[str, Any]], str]:
    if not SO_PULL:
        return [], "disabled"
    if _es_client is None:
        return [], "disabled"

    query = {
        "size": 10,
        "sort": [{"@timestamp": "desc"}],
        "query": {"match_all": {}},
    }
    try:
        resp = await _es_client.search(index="so-alerts*", body=query)
        hits = resp.get("hits", {}).get("hits", [])
        return [hit.get("_source", {}) for hit in hits], "ok"
    except Exception as exc:
        return [], f"error: {exc}"


async def fetch_fortisiem() -> tuple[Any, str]:
    # Default: FortiSIEM pushes to us — do not call their API.
    if not FSIEM_PULL:
        return [], "push"

    try:
        async with httpx.AsyncClient(verify=False, timeout=12.0) as client:
            headers = {"Authorization": f"Basic {_fortisiem_auth()}"}
            resp = await client.get(f"{FSIEM_URL}/query/eventQuery", headers=headers)
            if resp.status_code != 200:
                return [], f"error: HTTP {resp.status_code}"
            return resp.json(), "ok"
    except Exception as exc:
        return [], f"error: {exc}"


async def fetch_external_feeds() -> tuple[list[dict[str, Any]], Any, dict[str, str]]:
    (so_alerts, so_state), (fsiem_data, fsiem_state) = await asyncio.gather(
        fetch_security_onion(),
        fetch_fortisiem(),
    )
    return so_alerts, fsiem_data, {
        "security_onion": so_state,
        "fortisiem": fsiem_state,
    }
