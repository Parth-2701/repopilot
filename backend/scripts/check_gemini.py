"""Uses 1 model request. Proves your key, model name and function calling work."""
import asyncio

from app.config import settings
from app.llm import GeminiClient

TOOL = {"type": "function", "name": "ping", "description": "Check the connection.",
        "parameters": {"type": "object", "properties": {}}}


async def main():
    llm = GeminiClient(settings.gemini_api_key, settings.gemini_model, 3)
    reply = await llm.create(input="Call the ping tool.", tools=[TOOL])
    print(settings.gemini_model, reply.status, [s.type for s in reply.steps])


asyncio.run(main())
