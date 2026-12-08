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
