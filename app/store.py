import asyncio
import uuid
from datetime import UTC, datetime
from typing import Any

from app.config import MAX_INCIDENTS
from app.geo import enrich_source, enrich_target
from app.models import IncidentRecord
from app.parser import extract_incident_data

_incidents: list[dict[str, Any]] = []


def list_incidents(limit: int = 100) -> list[IncidentRecord]:
    return [IncidentRecord(**item) for item in _incidents[-limit:]]


def count() -> int:
    return len(_incidents)


def _build_record(structured: dict[str, dict[str, str]]) -> IncidentRecord:
    general = structured.get("General Information", {})
    source = structured.get("Incident Source", {})
    target = structured.get("Incident Target", {})
    detail = structured.get("Incident Detail", {})

    return IncidentRecord(
        id=str(uuid.uuid4()),
        timestamp=datetime.now(UTC).isoformat(),
        source_ip=source.get("Source IP"),
        target_ip=target.get("Target IP"),
        severity=general.get("Severity"),
        title=general.get("Incident Title"),
        attack_name=detail.get("Attack Name"),
        signature_id=detail.get("Signature Id"),
    )


async def ingest_payload(payload: dict[str, Any]) -> IncidentRecord:
    structured = extract_incident_data(payload)
    record = _build_record(structured)

    origin, target = await asyncio.gather(
        enrich_source(record.source_ip),
        enrich_target(record.target_ip),
    )
    record.origin = origin
    record.target = target

    _incidents.append(record.model_dump())
    if len(_incidents) > MAX_INCIDENTS:
        del _incidents[: len(_incidents) - MAX_INCIDENTS]

    return record
