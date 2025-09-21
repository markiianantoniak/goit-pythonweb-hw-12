import os
import redis.asyncio as redis
import json
from app import models
from sqlalchemy.orm import Session

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

redis_client = redis.from_url(REDIS_URL, decode_responses=True)


async def get_user_from_cache(user_id: int):
    """Отримати користувача з кешу (якщо є)"""
    data = await redis_client.get(f"user:{user_id}")
    if data:
        return json.loads(data)
    return None


async def set_user_to_cache(user: models.User, expire: int = 300):
    """Записати користувача у кеш"""
    user_dict = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "verified": user.verified,
    }
    await redis_client.set(f"user:{user.id}", json.dumps(user_dict), ex=expire)


async def invalidate_user_cache(user_id: int):
    """Видалити кеш при зміні даних"""
    await redis_client.delete(f"user:{user_id}")
