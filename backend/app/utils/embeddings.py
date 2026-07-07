"""DeepSeek Embedding API 封装"""

import httpx
from ..config import get_settings

settings = get_settings()


async def get_embedding(text: str) -> list[float]:
    """调用 DeepSeek Embedding API，返回向量"""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{settings.DEEPSEEK_BASE_URL}/v1/embeddings",
            headers={
                "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-embedding",
                "input": text,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        return data["data"][0]["embedding"]
