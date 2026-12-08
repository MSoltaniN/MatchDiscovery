import hashlib
from urllib.parse import urlparse
import httpx
from sqlalchemy import select
from .models import DiscoveryResult

async def search_web(settings, topic, transport=None):
    key = settings.model_api_key.get_secret_value()
    model = settings.web_search_model or settings.model_name
    if not key or not model:
        raise ValueError("Configure Google API key and search model")
    async with httpx.AsyncClient(base_url="https://generativelanguage.googleapis.com/v1beta/", headers={"x-goog-api-key": key}, timeout=60, transport=transport) as client:
        response = await client.post("models/" + model.removeprefix("models/") + ":generateContent", json={
            "contents": [{"parts": [{"text": "Find public community or organization websites relevant to this topic. Do not search for individual profiles, personal posts or infer personal beliefs. Topic: " + topic}]}],
            "tools": [{"google_search": {}}]
        })
        response.raise_for_status()
    candidates = response.json().get("candidates", [])
    hits = {}
    for candidate in candidates:
        for chunk in candidate.get("groundingMetadata", {}).get("groundingChunks", []):
            web = chunk.get("web", {})
            url, title = web.get("uri", ""), web.get("title", "")
            if title and urlparse(url).scheme == "https":
                hits[url] = title
    return hits

def save_web_hits(session, hits):
    count = 0
    for url, title in hits.items():
        if session.scalar(select(DiscoveryResult.id).where(DiscoveryResult.source_url == url)) is not None:
            continue
        session.add(DiscoveryResult(source_url=url, summary=title, evidence=title, kind="web_candidate", content_hash=hashlib.sha256(title.encode()).hexdigest()))
        count += 1
    session.commit()
    return count
