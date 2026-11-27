import asyncio
import random

from google import genai
from google.genai import types

from .config import settings


class LLMError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code, self.message = code, message


class GeminiClient:
    """The only file that imports Gemini. Swap providers here."""

    def __init__(self, api_key: str, model: str, max_requests: int, base_url: str | None = None):
        if not api_key:
            raise LLMError("llm_config", "GEMINI_API_KEY is missing in backend/.env")
        # attempts=1 switches off the SDK's own retries (default: 5 requests per call)
        self.client = genai.Client(api_key=api_key, http_options=types.HttpOptions(
            base_url=base_url, timeout=60_000,
            retry_options=types.HttpRetryOptions(attempts=1)))
        self.model, self.max_requests, self.requests = model, max_requests, 0
        self.retry_base = 20.0  # waits ~20 s then ~40 s, enough for a per-minute limit

    async def create(self, **kwargs):
        for attempt in range(3):
            if self.requests >= self.max_requests:
                raise LLMError("llm_budget", "Model request budget for this run is used up.")
            self.requests += 1
            try:
                return await self.client.aio.interactions.create(
                    model=self.model, generation_config={"thinking_level": "low"}, **kwargs)
            except Exception as e:  # SDK classes carry status_code
                status, text = getattr(e, "status_code", None), str(e).lower()
                daily = status == 429 and ("perday" in text or "per day" in text)
                transient = status in (429, 500, 502, 503, 504) and not daily
                if transient and attempt < 2:
                    await asyncio.sleep(self.retry_base * (attempt + 1) * random.uniform(1, 1.3))
                    continue
                raise self._translate(status, daily, e) from e

    def _translate(self, status, daily, e) -> LLMError:
        if status == 429:
            msg = ("Daily Gemini quota used up for this model." if daily
                   else "Gemini rate limit hit. Wait a minute and retry.")
            return LLMError("llm_quota", msg)
        if status in (401, 403):
            return LLMError("llm_auth", "Gemini rejected the API key. Check GEMINI_API_KEY.")
        if status == 404:
            return LLMError("llm_model", f"Model '{self.model}' is unavailable. Check GEMINI_MODEL.")
        if status == 400:
            return LLMError("llm_bad_request", "Gemini rejected the request (check key and model).")
        return LLMError("llm_unavailable", f"Gemini request failed ({type(e).__name__}).")
