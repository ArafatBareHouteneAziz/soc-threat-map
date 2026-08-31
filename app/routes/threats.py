from fastapi import APIRouter

from app.integrations import fetch_external_feeds
from app.models import ThreatFeedResponse
from app.store import count, list_incidents

router = APIRouter(tags=["threats"])


@router.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/api/threats/live", response_model=ThreatFeedResponse)
async def live_threats() -> ThreatFeedResponse:
    webhook_count = count()
    incidents = list_incidents(100)

    so_alerts, fsiem_data, external_status = await fetch_external_feeds()

    source_status = {
        "incident_count": str(webhook_count),
        "webhook_incidents": "ok" if webhook_count > 0 else "empty",
        **external_status,
    }

    has_data = (
        webhook_count > 0
        or external_status.get("security_onion") == "ok"
        or external_status.get("fortisiem") == "ok"
    )

    return ThreatFeedResponse(
        status="success" if has_data else "waiting",
        incidents=incidents,
        security_onion_alerts=so_alerts,
        fortisiem_incidents=fsiem_data,
        source_status=source_status,
    )
