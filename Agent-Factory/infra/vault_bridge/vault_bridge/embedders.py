"""Agent-side embedding adapter. NOT imported by the bridge's read path.

Agents that want hybrid search embed the query themselves, under their own time
budget, and hand the vector to SearchQuery. If the model is slow or down, the
agent drops the vector and the bridge answers with keyword search, so the vault
never waits on a model.

    emb = OllamaEmbedder("nomic-embed-text", timeout=3)
    try:
        q = SearchQuery(text, query_vector=emb.embed(text), vector_model=emb.version())
    except EmbedderUnavailable:
        q = SearchQuery(text)
"""

from __future__ import annotations

import json
from functools import lru_cache
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

OLLAMA = "http://127.0.0.1:11434/api/"


class EmbedderUnavailable(RuntimeError):
    pass


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class OllamaEmbedder:
    def __init__(self, model: str, timeout: float = 3.0):
        self.model = model if ":" in model else model + ":latest"
        self.timeout = timeout

    def _call(self, endpoint: str, body: dict | None = None) -> dict:
        opener = build_opener(ProxyHandler({}), _NoRedirect())
        req = Request(OLLAMA + endpoint, data=None if body is None else json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
        try:
            with opener.open(req, timeout=self.timeout) as resp:
                return json.load(resp)
        except OSError as error:
            raise EmbedderUnavailable(f"Ollama {endpoint}: {error}") from error

    @lru_cache(maxsize=1)
    def version(self) -> str:
        """Model key in the same form context_index stores: name:tag@digest."""
        for m in self._call("tags").get("models", []):
            if self.model in (m.get("name"), m.get("model")):
                return self.model + "@" + m["digest"]
        raise EmbedderUnavailable(f"{self.model} is not installed in Ollama")

    def embed(self, text: str) -> tuple[float, ...]:
        out = self._call("embed", {"model": self.model, "input": [text], "truncate": False}).get("embeddings", [])
        if len(out) != 1:
            raise EmbedderUnavailable("unexpected embedding response")
        return tuple(out[0])
