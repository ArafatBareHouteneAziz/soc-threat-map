# SOC Threat Map

Clean FastAPI app for FortiSIEM incident ingestion and live threat-map visualization.

## Structure

```
soc-threat-map/
  app/
    main.py          # FastAPI entry point
    config.py        # Settings
    models.py        # Pydantic schemas
    parser.py        # FortiSIEM payload parser
    geo.py           # GeoIP lookup
    store.py         # In-memory incident store
    routes/
      incidents.py   # Webhook + form routes
      threats.py     # Live feed API
  static/
    dashboard.html   # Landing / overview page (served at "/")
    map.html         # Threat map UI
    globe.html       # 3D threat globe UI
    submit.html      # Manual incident form
    shell.js         # Shared app-shell (nav, theme persistence, clock, sparklines)
    soc-ui.css       # Shared design-token system
  requirements.txt
```

## Install

```powershell
cd soc-threat-map
python -m pip install -r requirements.txt
```

## Run

```powershell
cd soc-threat-map
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## URLs

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/ | Dashboard / overview landing page |
| http://127.0.0.1:8000/map | Live threat map |
| http://127.0.0.1:8000/globe | 3D threat globe |
| http://127.0.0.1:8000/submit | Submit incident via textarea form |
| http://127.0.0.1:8000/docs | Swagger API docs |
| POST /api/incident | FortiSIEM webhook endpoint |
| POST /api/webhook | Alias for webhook |
| GET /api/threats/live | Live incident feed (webhook push + optional SO pull) |

## FortiSIEM webhook (push)

FortiSIEM should **push** incidents to this app (you do not log into FortiSIEM from here):

```
http://<server-ip>:8000/api/incident
```

Also works: `POST /api/webhook` or the `/submit` form.

Outbound polling of FortiSIEM / Security Onion is **off by default**. Enable only if needed:

```powershell
$env:FSIEM_PULL="1"   # poll FortiSIEM REST API
$env:SO_PULL="1"      # pull Security Onion Elasticsearch alerts
```
