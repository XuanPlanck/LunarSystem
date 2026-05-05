# app/utils/redis.py
import redis.asyncio as aioredis
from app.core.setting import settings

class RedisManager:
    """Redis连接管理器"""
    _redis_pool = None

    @classmethod
    async def get_redis(cls):
        """获取 Redis 连接"""
        if cls._redis_pool is None:
            cls._redis_pool = aioredis.ConnectionPool.from_url(settings.REDIS_URL, decode_responses=True)
        return aioredis.Redis(connection_pool=cls._redis_pool)