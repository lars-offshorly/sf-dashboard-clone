import redis

from core.conf import settings

cache = redis.from_url(settings.REDIS_URL)
