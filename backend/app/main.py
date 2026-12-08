from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
from .database import Base, engine, Session
from .results import list_results
from .config import Settings
from .model_gateway import ModelGateway
from fastapi import HTTPException
import httpx

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title="MatchDiscovery", lifespan=lifespan)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/model/settings")
def model_settings():
    settings = Settings()
    return {"base_url": settings.model_base_url, "model": settings.model_name,
            "configured": bool(settings.model_api_key.get_secret_value())}

@app.get("/api/results")
def results(limit: int = Query(100, ge=1, le=500)):
    with Session() as session:
        return list_results(session, limit)

@app.post("/api/model/test")
async def test_model():
    try:
        await ModelGateway(Settings()).complete([{"role": "user", "content": "Reply OK"}])
        return {"status": "ok"}
    except ValueError:
        raise HTTPException(400, "Model configuration is incomplete")
    except (httpx.HTTPError, KeyError, IndexError, TypeError):
        raise HTTPException(502, "Model provider request failed")

from pydantic import BaseModel, HttpUrl
from .discovery import discover_communities
import xml.etree.ElementTree as ET

class CommunityFeedRequest(BaseModel):
    feed_url: HttpUrl
    keywords: list[str] = []
    authorized_community_directory: bool = False

@app.post("/api/discover/communities")
async def discover(request: CommunityFeedRequest):
    if not request.authorized_community_directory:
        raise HTTPException(400, "Confirm this is an authorized community directory feed, not a personal post feed")
    try:
        with Session() as session:
            count = await discover_communities(session, str(request.feed_url), request.keywords)
        return {"added": count}
    except (httpx.HTTPError, ET.ParseError):
        raise HTTPException(502, "Unable to read RSS feed")

from .analysis import analyze_community
from .models import DiscoveryResult
from fastapi.staticfiles import StaticFiles
from pathlib import Path

class AnalysisRequest(BaseModel):
    topic: str

@app.post("/api/results/{result_id}/analysis")
async def analyze(result_id: int, request: AnalysisRequest):
    with Session() as session:
        result = session.get(DiscoveryResult, result_id)
        if not result or result.kind != "community":
            raise HTTPException(404, "Community not found")
        title = result.evidence
    try:
        return await analyze_community(ModelGateway(Settings()), title, request.topic)
    except (ValueError, httpx.HTTPError, KeyError, IndexError, TypeError):
        raise HTTPException(502, "Model analysis failed or returned invalid data")

from typing import Literal
from fastapi.responses import Response
from sqlalchemy import select
from .export import export_results

class ReviewRequest(BaseModel):
    review_status: Literal["new", "reviewed", "saved", "archived"]
    note: str = ""

@app.post("/api/results/{result_id}/review")
def review(result_id: int, request: ReviewRequest):
    with Session() as session:
        result = session.get(DiscoveryResult, result_id)
        if not result:
            raise HTTPException(404, "Result not found")
        result.review_status = request.review_status
        result.note = request.note
        session.commit()
    return {"status": "ok"}

@app.delete("/api/results/{result_id}")
def delete_result(result_id: int):
    with Session() as session:
        result = session.get(DiscoveryResult, result_id)
        if not result:
            raise HTTPException(404, "Result not found")
        session.delete(result)
        session.commit()
    return {"status": "ok"}

@app.get("/api/export.xlsx")
def export():
    with Session() as session:
        data = export_results(session.scalars(select(DiscoveryResult).order_by(DiscoveryResult.id)))
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=matchdiscovery.xlsx"})

from .web_search import search_web, save_web_hits
from .independent_search import independent_search

async def configured_search(topic):
    settings = Settings()
    if settings.search_provider == "google":
        return await search_web(settings, topic)
    if settings.search_provider != "independent":
        raise HTTPException(400, "Unknown search provider")
    try:
        return await independent_search(settings, topic)
    except RuntimeError as exc:
        raise HTTPException(502, str(exc)) from None

from pydantic import Field

class WebSearchRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=500)

@app.post("/api/discover/web")
async def discover_web(request: WebSearchRequest):
    try:
        hits = await configured_search(request.topic)
    except ValueError:
        raise HTTPException(400, "Configure Google search model and key")
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code
        hints = {400: "Invalid request or unsupported Google Search tool", 401: "Authentication failed", 403: "Permission or region restriction", 404: "Model not found", 429: "Quota or rate limit exceeded"}
        try:
            provider_status = exc.response.json().get("error", {}).get("status", "")
        except (ValueError, AttributeError):
            provider_status = ""
        if provider_status not in {"INVALID_ARGUMENT", "FAILED_PRECONDITION", "PERMISSION_DENIED", "UNAUTHENTICATED", "NOT_FOUND", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "INTERNAL"}:
            provider_status = ""
        raise HTTPException(502, f"Google HTTP {code}: {hints.get(code, 'Provider error')} {provider_status}") from None
    except httpx.RequestError as exc:
        raise HTTPException(502, f"Google network error: {type(exc).__name__}") from None
    with Session() as session:
        return {"added": save_web_hits(session, hits), "found": len(hits)}

from .profile import SearchProfile, load_profile, save_profile, community_topic

profile_path = Path("data/search-profile.json")

@app.get("/api/profile")
def get_profile():
    return load_profile(profile_path)

@app.post("/api/profile")
def put_profile(profile: SearchProfile):
    save_profile(profile_path, profile)
    return profile

@app.post("/api/discover/profile")
async def discover_profile():
    profile = load_profile(profile_path)
    if not profile.goal.strip():
        raise HTTPException(400, "Save a search profile first")
    try:
        hits = await configured_search(community_topic(profile))
    except ValueError:
        raise HTTPException(400, "Configure Google search model and key")
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code
        hints = {400: "Invalid request or unsupported Google Search tool", 401: "Authentication failed", 403: "Permission or region restriction", 404: "Model not found", 429: "Quota or rate limit exceeded"}
        try:
            provider_status = exc.response.json().get("error", {}).get("status", "")
        except (ValueError, AttributeError):
            provider_status = ""
        if provider_status not in {"INVALID_ARGUMENT", "FAILED_PRECONDITION", "PERMISSION_DENIED", "UNAUTHENTICATED", "NOT_FOUND", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "INTERNAL"}:
            provider_status = ""
        raise HTTPException(502, f"Google HTTP {code}: {hints.get(code, 'Provider error')} {provider_status}") from None
    except httpx.RequestError as exc:
        raise HTTPException(502, f"Google network error: {type(exc).__name__}") from None
    with Session() as session:
        return {"added": save_web_hits(session, hits), "found": len(hits)}

ui = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if ui.is_dir():
    app.mount("/", StaticFiles(directory=ui, html=True), name="dashboard")
