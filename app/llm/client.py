"""LLM client wrapper with fallback for offline/mock mode."""
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class LLMClient:
    """Wrapper around OpenAI-compatible LLM API."""

    def __init__(self, api_key: str = "", base_url: str = "", model: str = "gpt-4o-mini", temperature: float = 0):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.temperature = temperature
        self._client = None

    def _get_client(self):
        if self._client is not None:
            return self._client
        if not self.api_key:
            logger.warning("No API key configured. LLM calls will use fallback mode.")
            return None
        try:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url or None)
            return self._client
        except ImportError:
            logger.warning("openai package not installed")
            return None

    def generate(self, system_prompt: str, user_prompt: str, max_tokens: int = 2000) -> str:
        """Generate a response from the LLM."""
        client = self._get_client()
        if client is None:
            return self._fallback_response(user_prompt)

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=self.temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error("LLM call failed: %s", e)
            return self._fallback_response(user_prompt)

    def generate_json(self, system_prompt: str, user_prompt: str, max_tokens: int = 2000) -> dict:
        """Generate and parse a JSON response from the LLM."""
        client = self._get_client()
        if client is None:
            return self._fallback_json(user_prompt)

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=self.temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception as e:
            logger.error("LLM JSON call failed: %s", e)
            return self._fallback_json(user_prompt)

    def _fallback_response(self, user_prompt: str) -> str:
        """Fallback response when LLM is unavailable."""
        return (
            "I apologize, but I'm unable to process this request at the moment "
            "because the LLM service is not configured. Please set the LLM_API_KEY "
            "environment variable to enable AI-powered analysis."
        )

    def _fallback_json(self, user_prompt: str) -> dict:
        """Fallback JSON response when LLM is unavailable."""
        return {
            "error": "LLM service not configured",
            "message": "Please set LLM_API_KEY environment variable",
        }


def get_llm_client() -> LLMClient:
    """Get a configured LLM client instance."""
    from app.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TEMPERATURE
    return LLMClient(
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL,
        model=LLM_MODEL,
        temperature=LLM_TEMPERATURE,
    )
