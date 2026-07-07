"""Redis 连接"""

import redis.asyncio as aioredis
from .config import get_settings

settings = get_settings()

redis_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)


async def get_redis():
    """FastAPI 依赖注入：获取 Redis 客户端"""
    return redis_client
