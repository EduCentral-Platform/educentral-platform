"""Limitador de tasa en memoria para intentos fallidos de inicio de sesión."""

import math
import threading
import time
from collections import deque


class LoginRateLimiter:
    """Ventana deslizante por par (ip, email) para proteger POST /auth/login."""

    def __init__(self, *, max_attempts: int = 5, window_seconds: int = 300) -> None:
        self._max_attempts = max(1, max_attempts)
        self._window_seconds = max(1, window_seconds)
        self._buckets: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def _key(self, client_ip: str, email: str) -> str:
        return f"{client_ip.strip().lower()}:{email.strip().lower()}"

    def _prune(self, timestamps: deque[float], now: float) -> None:
        cutoff = now - self._window_seconds
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

    def check(self, client_ip: str, email: str) -> int | None:
        """Devuelve segundos de espera (Retry-After) si excede el límite, o None."""

        now = time.monotonic()
        key = self._key(client_ip, email)
        with self._lock:
            bucket = self._buckets.get(key)
            if not bucket:
                return None
            self._prune(bucket, now)
            if not bucket:
                self._buckets.pop(key, None)
                return None
            if len(bucket) >= self._max_attempts:
                retry_after = math.ceil((bucket[0] + self._window_seconds) - now)
                return max(1, retry_after)
            return None

    def record_failure(self, client_ip: str, email: str) -> None:
        """Registra un intento fallido de autenticación."""

        now = time.monotonic()
        key = self._key(client_ip, email)
        with self._lock:
            bucket = self._buckets.setdefault(key, deque())
            self._prune(bucket, now)
            bucket.append(now)

    def reset(self, client_ip: str, email: str) -> None:
        """Limpia el contador tras un inicio de sesión exitoso."""

        key = self._key(client_ip, email)
        with self._lock:
            self._buckets.pop(key, None)

    def clear(self) -> None:
        """Reinicia todos los contadores (útil en pruebas)."""

        with self._lock:
            self._buckets.clear()
