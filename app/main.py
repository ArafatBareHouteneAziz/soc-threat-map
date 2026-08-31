from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.config import STATIC_DIR
from app.integrations import close_es_client, create_es_client
from app.routes import incidents, threats


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_es_client()
    yield
    await close_es_client()


app = FastAPI(title="SOC Threat Map", version="1.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(incidents.router)
app.include_router(threats.router)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def dashboard() -> HTMLResponse:
    return HTMLResponse((STATIC_DIR / "dashboard.html").read_text(encoding="utf-8"))


@app.get("/map")
async def threat_map() -> HTMLResponse:
    return HTMLResponse((STATIC_DIR / "map.html").read_text(encoding="utf-8"))


@app.get("/globe")
async def threat_globe() -> HTMLResponse:
    return HTMLResponse((STATIC_DIR / "globe.html").read_text(encoding="utf-8"))
