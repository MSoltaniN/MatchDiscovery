import os
import asyncio
import httpx

async def main():
    key = os.environ.get("MATCH_MODEL_API_KEY")
    if not key:
        raise SystemExit("Missing repository secret")
    async with httpx.AsyncClient(base_url="https://generativelanguage.googleapis.com/v1beta/", headers={"x-goog-api-key": key}, timeout=30) as client:
        response = await client.get("models")
        if response.status_code != 200:
            raise SystemExit(f"Model listing failed: HTTP {response.status_code}")
        models = [m["name"] for m in response.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in m["name"] and "preview" not in m["name"] and "image" not in m["name"] and "audio" not in m["name"]]
        print("Available Flash models:", ", ".join(models))
        preferred = os.getenv("MATCH_MODEL_NAME", "")
        model = ("models/" + preferred.removeprefix("models/")) if preferred else next((m for m in models if "flash-lite" in m), next(iter(models), None))
        if not model:
            raise SystemExit("No eligible model")
        response = await client.post(model + ":generateContent", json={"contents":[{"parts":[{"text":"Reply with the single word OK."}]}], "generationConfig":{"maxOutputTokens":128}})
        if response.status_code != 200:
            raise SystemExit(f"Generation failed: HTTP {response.status_code}")
        if not response.json().get("candidates"):
            raise SystemExit("No candidate returned")
        print("Generation request succeeded for", model)

asyncio.run(main())
