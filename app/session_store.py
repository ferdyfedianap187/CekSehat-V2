"""Penyimpanan percakapan di memori server (tidak ditulis ke disk atau log).

Cookie hanya berisi ID acak. Data hilang setelah 30 menit tidak aktif atau saat
server dimatikan. Untuk lebih dari satu proses server, ganti dengan Redis/database.
"""
import copy
import secrets
import threading
import time
from collections import OrderedDict

TTL_SECONDS = 30 * 60
MAX_SESSIONS = 2000

_data = OrderedDict()
_lock = threading.Lock()


def _purge(now):
    while _data:
        key, (stamp, _) = next(iter(_data.items()))
        if now - stamp <= TTL_SECONDS and len(_data) <= MAX_SESSIONS:
            break
        del _data[key]


def save(state, sid=None):
    sid = sid or secrets.token_urlsafe(24)
    with _lock:
        _data[sid] = (time.monotonic(), copy.deepcopy(state))
        _data.move_to_end(sid)
        _purge(time.monotonic())
    return sid


def load(sid):
    with _lock:
        _purge(time.monotonic())
        item = _data.get(sid)
        return copy.deepcopy(item[1]) if item else None


def delete(sid):
    with _lock:
        _data.pop(sid, None)
