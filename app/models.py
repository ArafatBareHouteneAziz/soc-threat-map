from typing import Any

from pydantic import BaseModel, Field


class GeoLocation(BaseModel):
    lat: float | None = None
    lng: float | None = None
    country: str | None = None
    city: str | None = None


class IncidentRecord(BaseModel):
    id: str
    timestamp: str
    source_ip: str | None = None
    target_ip: str | None = None
    severity: str | None = None
    title: str | None = None
    attack_name: str | None = None
    signature_id: str | None = None
    origin: GeoLocation = Field(default_factory=GeoLocation)
    target: GeoLocation = Field(default_factory=GeoLocation)


class IncidentResponse(BaseModel):
    success: bool
    incident: IncidentRecord


class ThreatFeedResponse(BaseModel):
    status: str
    incidents: list[IncidentRecord]
    security_onion_alerts: list[dict[str, Any]] = []
    fortisiem_incidents: Any = []
    source_status: dict[str, str]
