import hashlib
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlparse
import httpx
from sqlalchemy import select
from .models import DiscoveryResult

def normalize(text: str) -> str:
    return " ".join(text.replace("ي", "ی").replace("ك", "ک").split())

def parse_feed(xml: str, keywords: list[str]):
    root = ET.fromstring(xml)
    terms = [normalize(k).casefold() for k in keywords if k.strip()]
    for item in root.findall("./channel/item"):
        title = normalize(item.findtext("title", ""))
        url = item.findtext("link", "").strip()
        if urlparse(url).scheme not in ("https", "http"):
            continue
        # Community-level titles only; never ingest member profiles or posts.
        if terms and not any(term in title.casefold() for term in terms):
            continue
        if title:
            yield {"source_url": url, "summary": title, "evidence": title,
                   "kind": "community", "content_hash": hashlib.sha256(title.encode()).hexdigest()}

async def discover_communities(session, feed_url: str, keywords: list[str], transport=None):
    async with httpx.AsyncClient(timeout=20, transport=transport) as client:
        response = await client.get(feed_url)
        response.raise_for_status()
    count = 0
    for item in parse_feed(response.text, keywords):
        existing = session.scalar(select(DiscoveryResult.id).where(
            DiscoveryResult.source_url == item["source_url"],
            DiscoveryResult.content_hash == item["content_hash"]))
        if existing is None:
            session.add(DiscoveryResult(**item))
            session.flush()
            count += 1
    session.commit()
    return count
