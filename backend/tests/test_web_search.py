import asyncio
import httpx
from backend.app.config import Settings
from backend.app.web_search import search_web

def test_grounded_sources_only():
    def handler(request):
        assert request.headers["x-goog-api-key"] == "test"
        return httpx.Response(200, json={"candidates":[{"content":{"parts":[{"text":"unverified link"}]},"groundingMetadata":{"groundingChunks":[{"web":{"uri":"https://example.org","title":"Community"}},{"web":{"uri":"javascript:bad","title":"bad"}}]}}]})
    settings = Settings(model_api_key="test", model_name="test-model")
    assert asyncio.run(search_web(settings, "public community", httpx.MockTransport(handler))) == {"https://example.org":"Community"}
