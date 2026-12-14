"""Server-side lease state for a Strata adapter backend.

The backend callbacks must synchronously switch generation at an idle boundary and
invalidate incompatible KV/GDN state. They must raise if this cannot be guaranteed.
"""
import secrets
import threading
import time


class LeaseConflict(RuntimeError):
    pass


class AdapterLease:
    def __init__(self, activate, deactivate, max_ttl=10):
        self._activate = activate
        self._deactivate = deactivate
        self._max_ttl = max_ttl
        self._lock = threading.RLock()
        self._timer = None
        self._token = None
        self._deadline = 0.0
        self._fault = None

    def _ttl(self, value):
        if type(value) is not int or not 1 <= value <= self._max_ttl:
            raise ValueError(f"TTL must be in [1, {self._max_ttl}].")
        return value

    def _drop(self):
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None
        try:
            self._deactivate()
        except Exception as exc:
            self._fault = exc
            raise
        self._token = None
        self._deadline = 0.0

    def _expire_if_due(self):
        if self._fault is not None:
            raise LeaseConflict("Adapter backend reset failed. Refuse inference until isolated recovery.")
        if self._token is not None and time.monotonic() >= self._deadline:
            self._drop()

    def _expire(self, token, deadline):
        with self._lock:
            if token == self._token and deadline == self._deadline:
                self._expire_if_due()

    def _arm(self, ttl):
        if self._timer is not None:
            self._timer.cancel()
        self._deadline = time.monotonic() + ttl
        self._timer = threading.Timer(ttl, self._expire, (self._token, self._deadline))
        self._timer.daemon = True
        self._timer.start()

    def acquire(self, stack, ttl):
        ttl = self._ttl(ttl)
        with self._lock:
            self._expire_if_due()
            if self._token is not None:
                raise LeaseConflict("An adapter is already leased.")
            try:
                self._activate(stack)
            except Exception:
                self._drop()
                raise
            self._token = secrets.token_urlsafe(32)
            self._arm(ttl)
            return self._token

    def _require_owner(self, token):
        if not isinstance(token, str) or self._token is None or not secrets.compare_digest(token, self._token):
            raise LeaseConflict("Adapter lease expired or belongs to another holder.")

    def renew(self, token, ttl):
        ttl = self._ttl(ttl)
        with self._lock:
            self._expire_if_due()
            self._require_owner(token)
            self._arm(ttl)

    def release(self, token):
        with self._lock:
            self._expire_if_due()
            self._require_owner(token)
            self._drop()

    def before_inference(self):
        with self._lock:
            self._expire_if_due()

    def active(self):
        """True while a lease token is held (expiry is applied first, as before_inference does)."""
        with self._lock:
            self._expire_if_due()
            return self._token is not None

