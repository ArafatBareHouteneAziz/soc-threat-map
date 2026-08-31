import json
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.models import IncidentResponse
from app.store import ingest_payload

router = APIRouter(tags=["incidents"])


@router.post("/api/incident", response_model=IncidentResponse)
@router.post("/api/webhook", response_model=IncidentResponse)
async def receive_incident(request: Request) -> IncidentResponse:
    try:
        payload: dict[str, Any] = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {exc}") from exc

    record = await ingest_payload(payload)
    return IncidentResponse(success=True, incident=record)


@router.get("/submit", response_class=HTMLResponse)
async def submit_form_page() -> HTMLResponse:
    from app.config import STATIC_DIR

    html = (STATIC_DIR / "submit.html").read_text(encoding="utf-8")
    return HTMLResponse(html)


@router.post("/submit")
async def submit_form(request: Request):
    form = await request.form()
    raw = str(form.get("payload", "")).strip()

    if not raw:
        raise HTTPException(status_code=400, detail="Payload is required")

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Payload must be a JSON object")

    record = await ingest_payload(payload)

    accept = request.headers.get("accept", "")
    if "application/json" in accept:
        return IncidentResponse(success=True, incident=record)

    return RedirectResponse(url=f"/submit?ok=1&id={record.id}", status_code=303)
