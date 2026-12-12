"""Sliding windows and renewable per-user socket slots.

Valkey uses a single sorted set per scope. All decisions, including expiry,
are made atomically with the server clock. Local dev has one process.
"""
import threading
import time
from uuid import uuid4

from django.core.cache import caches
from django.core.cache.backends.locmem import LocMemCache

TRANSPORT = (30, 180)
MUTATION = (10, 60)
MAX_SOCKETS = 6
LEASE_MS = 120_000
_lock = threading.Lock()

_WINDOW = """
local key, token = KEYS[1], ARGV[1]
local ttl, burst, limit = tonumber(ARGV[2]), tonumber(ARGV[3]), tonumber(ARGV[4])
local clock = redis.call('TIME')
local now = clock[1] * 1000 + math.floor(clock[2] / 1000)
redis.call('ZREMRANGEBYSCORE', key, '-inf', now - ttl)
if burst == 0 then
    redis.call('ZREM', key, token)
    if limit == 0 then return 0 end
end
local size = redis.call('ZCARD', key)
local function wait_for(index, interval)
    local first = redis.call('ZRANGE', key, index, index, 'WITHSCORES')
    return tonumber(first[2]) + interval - now
end
if size >= limit then return wait_for(0, ttl) end
if burst > 0 and size >= burst then
    local wait = wait_for(size - burst, 10000)
    if wait > 0 then return wait end
end
redis.call('ZADD', key, now, token)
redis.call('PEXPIRE', key, ttl)
return 0
"""


class Unavailable(Exception):
    pass


def delay_ms(times, now, burst, limit, ttl=60000):
    if len(times) >= limit:
        return max(0, times[0] + ttl - now)
    if burst and len(times) >= burst:
        return max(0, times[-burst] + 10000 - now)
    return 0


class ConnectionBudget:
    def __init__(self):
        self.times = []

    def consume(self):
        now = time.monotonic_ns() // 1_000_000
        self.times = [at for at in self.times if at > now - 60000]
        wait = delay_ms(self.times, now, *TRANSPORT)
        if not wait:
            self.times.append(now)
        return wait


def _consume(scope, token, ttl, burst, limit):
    key = f"realtime:v1:{scope}"
    try:
        cache = caches["default"]
        if isinstance(cache, LocMemCache):
            with _lock:
                now = time.monotonic_ns() // 1_000_000
                entries = [(at, name) for at, name in cache.get(key, ())
                           if at > now - ttl and name != token]
                if limit:
                    wait = delay_ms([at for at, _ in entries], now, burst, limit, ttl)
                    if wait:
                        return wait
                    entries.append((now, token))
                cache.set(key, entries, timeout=ttl // 1000)
                return 0
        client = cache.client.get_client(write=True)
        return int(client.eval(_WINDOW, 1, cache.make_key(key), token, ttl, burst, limit))
    except Exception:
        raise Unavailable() from None


def transport_delay(user_id):
    return _consume(f"frames:{user_id}", uuid4().hex, 60000, *TRANSPORT)


def mutation_delay(user_id, room_id):
    return _consume(f"changes:{user_id}:{room_id}", uuid4().hex, 60000, *MUTATION)


def socket_slot(user_id, token, *, release=False):
    return _consume(f"connections:{user_id}", token, LEASE_MS, 0, 0 if release else MAX_SOCKETS)
