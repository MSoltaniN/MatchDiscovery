import httpx
from .config import Settings

class ModelGateway:
    def __init__(self, settings: Settings, transport=None):
        self.settings = settings
        self.transport = transport

    async def complete(self, messages: list[dict[str, str]], max_tokens: int = 128) -> str:
        if not self.settings.model_name or not self.settings.model_api_key.get_secret_value():
            raise ValueError("Model name and API key are required")
        async with httpx.AsyncClient(
            base_url=self.settings.model_base_url.rstrip("/") + "/",
            headers={"Authorization": "Bearer " + self.settings.model_api_key.get_secret_value()},
            timeout=30, transport=self.transport,
        ) as client:
            response = await client.post("chat/completions", json={
                "model": self.settings.model_name, "messages": messages,
                "max_tokens": max_tokens,
            })
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
