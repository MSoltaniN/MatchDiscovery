import asyncio
import httpx
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from backend.app.database import Base
from backend.app.models import DiscoveryResult
from backend.app.discovery import discover_communities

FEED = "<rss><channel><item><title>انجمن گفتگوی آزاد</title><link>https://example.org/community</link></item></channel></rss>"

def test_discovery_and_deduplication():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    transport = httpx.MockTransport(lambda request: httpx.Response(200, text=FEED))
    with Session(engine) as session:
        assert asyncio.run(discover_communities(session, "https://example.org/rss", ["انجمن"], transport)) == 1
        assert asyncio.run(discover_communities(session, "https://example.org/rss", ["انجمن"], transport)) == 0
        assert session.scalar(select(DiscoveryResult)).evidence == "انجمن گفتگوی آزاد"
