import re
from typing import Any


def extract_incident_data(payload: dict[str, Any]) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}

    for attachment in payload.get("attachments", []):
        body = attachment.get("content", {}).get("body", [])
        current_section: str | None = None

        for item in body:
            text = item.get("text", "").strip()
            if not text:
                continue

            section_match = re.match(r"^\*\*(.+?)\*\*$", text)
            if section_match:
                current_section = section_match.group(1).strip()
                result[current_section] = {}
                continue

            kv_match = re.match(r"^\s*(.*?)\s*:\s*(.*)$", text)
            if kv_match and current_section:
                result[current_section][kv_match.group(1).strip()] = kv_match.group(2).strip()

    return result
