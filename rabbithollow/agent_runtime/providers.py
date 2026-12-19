import json
import os
from typing import Any

import httpx

from .schemas import ModelTurn


class OllamaAdapter:
    """Local Ollama adapter. The model emits JSON only; tools are never exposed."""
    def __init__(self, base_url: str | None = None, model: str | None = None,
                 timeout_seconds: float = 120):
        self.base_url = (base_url or os.getenv("RH_OLLAMA_URL", "http://127.0.0.1:11434")).rstrip("/")
        self.model = model or os.getenv("RH_AGENT_MODEL", "")
        self.timeout = httpx.Timeout(timeout_seconds, connect=5.0)
        if not self.model:
            raise ValueError("Není nastaven RH_AGENT_MODEL.")

    async def propose(self, *, objective: str, context: list[dict[str, Any]]) -> ModelTurn:
        system = (
            "Jsi plánovací komponenta autorizovaného bezpečnostního agenta RabbitHollow. "
            "Vrať pouze JSON objekt odpovídající schématu: "
            '{"plan":{"objective":"...","steps":[{"tool_id":"...","operation":"...",'
            '"target":"...","parameters":{},"rationale":"..."}]},"summary":"..."}. '
            "Nevymýšlej nástroje ani parametry. Navrhuj pouze nezničující metadata/recon kroky. "
            "Neprováděj akce, nepředstírej výsledky a nikdy nežádej o shell příkazy."
        )
        payload = {"model": self.model, "stream": False, "format": "json",
                   "messages": [{"role": "system", "content": system},
                                {"role": "user", "content": json.dumps(
                                    {"objective": objective, "context": context},
                                    ensure_ascii=False)}]}
        async with httpx.AsyncClient(timeout=self.timeout, trust_env=False) as client:
            response = await client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            body = response.json()
        content = body.get("message", {}).get("content")
        if not isinstance(content, str) or not content:
            raise ValueError("Ollama nevrátila obsah modelové odpovědi.")
        return ModelTurn.model_validate_json(content)
