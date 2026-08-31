import httpx

from app.config import CAMEROON_LAT, CAMEROON_LNG
from app.models import GeoLocation

_cache: dict[str, dict[str, str | float | None] | None] = {}


def _is_private_ip(ip: str | None) -> bool:
    if not ip:
        return True
    parts = ip.split(".")
    if len(parts) != 4:
        return True
    try:
        a, b = int(parts[0]), int(parts[1])
    except ValueError:
        return True
    return a == 10 or (a == 172 and 16 <= b <= 31) or (a == 192 and b == 168) or a == 127


async def lookup_ip(
    ip: str | None,
    fallback_lat: float,
    fallback_lng: float,
    fallback_country: str,
) -> GeoLocation:
    if not ip or _is_private_ip(ip):
        return GeoLocation(lat=fallback_lat, lng=fallback_lng, country=fallback_country)

    if ip in _cache:
        cached = _cache[ip]
        if cached is None:
            return GeoLocation(lat=fallback_lat, lng=fallback_lng, country=fallback_country)
        return GeoLocation(**cached)

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                f"http://ip-api.com/json/{ip}?fields=status,lat,lon,country,city"
            )
            data = resp.json()
            if data.get("status") != "success":
                _cache[ip] = None
                return GeoLocation(lat=fallback_lat, lng=fallback_lng, country=fallback_country)

            result = {
                "lat": data.get("lat"),
                "lng": data.get("lon"),
                "country": data.get("country"),
                "city": data.get("city"),
            }
            _cache[ip] = result
            return GeoLocation(**result)
    except Exception:
        _cache[ip] = None
        return GeoLocation(lat=fallback_lat, lng=fallback_lng, country=fallback_country)


async def enrich_target(ip: str | None) -> GeoLocation:
    return await lookup_ip(ip, CAMEROON_LAT, CAMEROON_LNG, "Cameroon")


async def enrich_source(ip: str | None) -> GeoLocation:
    return await lookup_ip(ip, 39.9, 116.4, "Unknown")
