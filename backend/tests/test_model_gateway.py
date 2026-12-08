import asyncio
import json
import httpx
from backend.app.config import Settings
from backend.app.model_gateway import ModelGateway

def test_gateway_uses_configured_model():
    def handler(request):
        assert request.url.path.endswith("/chat/completions")
        assert request.headers["Authorization"] == "Bearer fake-key"
        assert json.loads(request.content)["model"] == "test-model"
        return httpx.Response(200, json={"choices": [{"message": {"content": "OK"}}]})
    settings = Settings(model_name="test-model", model_api_key="fake-key")
    gateway = ModelGateway(settings, httpx.MockTransport(handler))
    assert asyncio.run(gateway.complete([{"role": "user", "content": "Say OK"}])) == "OK"
