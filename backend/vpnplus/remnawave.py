"""Narrow Remnawave 3.4.8 REST adapter, independently implemented from API contracts.

Caller MUST serialize latest desired-state projection in its durable billing outbox.
This client does not implement distributed ordering, leases or node delivery ACKs.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import socket
import ssl
from typing import Protocol
from urllib import error, parse, request
from uuid import UUID


class PanelError(RuntimeError):
    def __init__(self, status: int | None = None):
        self.status = status
        super().__init__(f"Panel request failed ({status if status else 'transport'})")


class RetryablePanelError(PanelError):
    """Outbox may retry within its own budget; no credentials/body in the error."""


class ContractError(RuntimeError):
    pass


class Transport(Protocol):
    def send(self, method: str, path: str, payload: dict | None = None) -> dict: ...


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class UrllibTransport:
    def __init__(self, base_url: str, token: str | None, *, ca_file=None, timeout=5.0):
        url = parse.urlsplit(base_url)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("Panel origin must be HTTPS without embedded credentials")
        if url.path not in ("", "/") or url.query or url.fragment:
            raise ValueError("Panel origin must not contain a path, query or fragment")
        if not 0 < timeout <= 30:
            raise ValueError("Timeout must be bounded")
        self.origin = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        # No ambient proxy credentials, no redirects of a bearer token.
        self.opener = request.build_opener(
            request.ProxyHandler({}), NoRedirect(),
            request.HTTPSHandler(context=ssl.create_default_context(cafile=ca_file)),
        )

    def send(self, method, path, payload=None):
        if not path.startswith("/api/") or "//" in path or ".." in path:
            raise ValueError("Only explicit panel API paths are allowed")
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        data = None if payload is None else json.dumps(payload, allow_nan=False).encode()
        req = request.Request(self.origin + path, data=data, headers=headers, method=method)
        try:
            with self.opener.open(req, timeout=self.timeout) as response:
                body = response.read(1_048_577)
        except error.HTTPError as exc:
            status = exc.code
            exc.close()
            if status == 429 or status >= 500:
                raise RetryablePanelError(status) from None
            raise PanelError(status) from None
        except (error.URLError, TimeoutError, socket.timeout, ConnectionError, OSError):
            raise RetryablePanelError() from None
        if len(body) > 1_048_576:
            raise ContractError("Panel response exceeds size limit")
        try:
            value = json.loads(body, parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
        except (ValueError, UnicodeDecodeError):
            raise ContractError("Panel returned invalid JSON") from None
        if not isinstance(value, dict):
            raise ContractError("Panel response must be an object")
        return value


def utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("UTC-aware timestamp required")
    return value.astimezone(timezone.utc)


def timestamp(value: datetime) -> str:
    return utc(value).isoformat(timespec="seconds").replace("+00:00", "Z")


@dataclass(frozen=True)
class DesiredUser:
    subscription_id: UUID
    credential_id: UUID
    vless_uuid: UUID = field(repr=False)
    revision: int
    paid_until: datetime
    squads: tuple[UUID, ...]
    revoked: bool = False

    def __post_init__(self):
        if (not isinstance(self.subscription_id, UUID) or not isinstance(self.credential_id, UUID)
                or not isinstance(self.vless_uuid, UUID)):
            raise ValueError("Stable billing identifiers required")
        if type(self.revision) is not int or self.revision < 1:
            raise ValueError("Positive desired revision required")
        utc(self.paid_until)
        if not self.squads or any(not isinstance(s, UUID) for s in self.squads):
            raise ValueError("Configured squad UUIDs required")
        if len(set(self.squads)) != len(self.squads):
            raise ValueError("Duplicate squad")
        if type(self.revoked) is not bool:
            raise ValueError("Revoked must be boolean")

    @property
    def username(self):
        # One remote account per credential, allowing device credentials and rotation
        # without overwriting another account belonging to the same subscription.
        public_id = hashlib.sha256(b"vpnplus-panel-credential-v1\x00" + self.credential_id.bytes).hexdigest()[:32]
        return "vp_" + public_id  # 35 characters; no raw record ID or VPN credential.


@dataclass(frozen=True)
class ProjectionReceipt:
    panel_user_id: int | None
    desired_revision: int
    state: str = field(default="awaiting_node_evidence", init=False)
    node_acknowledged: bool = field(default=False, init=False)


class RemnawaveClient:
    def __init__(self, transport: Transport):
        self.transport = transport

    def _get(self, username):
        try:
            return self._body(self.transport.send("GET", "/api/users/by-username/" + username))
        except PanelError as exc:
            if exc.status == 404:
                return None
            raise

    @staticmethod
    def _body(envelope):
        body = envelope.get("response") if isinstance(envelope, dict) else None
        if not isinstance(body, dict):
            raise ContractError("Expected response object")
        return body

    @staticmethod
    def _owned(body, desired):
        if (type(body.get("id")) is not int or body["id"] < 1
                or body.get("username") != desired.username
                or body.get("vlessUuid") != str(desired.vless_uuid)):
            raise ContractError("Remote identity does not match the billing credential")

    @staticmethod
    def _projected(body, payload, enabled):
        status = body.get("status")
        if enabled:
            if status != "ACTIVE" or type(body.get("trafficLimitBytes")) is not int or body["trafficLimitBytes"] != 0:
                raise ContractError("Panel did not confirm requested active state")
            try:
                actual = utc(datetime.fromisoformat(body["expireAt"].replace("Z", "+00:00")))
                expected = utc(datetime.fromisoformat(payload["expireAt"].replace("Z", "+00:00")))
            except (KeyError, TypeError, ValueError, AttributeError):
                raise ContractError("Panel expiry is missing or invalid") from None
            if actual != expected:
                raise ContractError("Panel expiry differs from the absolute paid deadline")
        elif not isinstance(status, str) or status not in {"DISABLED", "EXPIRED", "LIMITED"}:
            # Upstream can keep EXPIRED/LIMITED on PATCH DISABLED. This is not a tombstone.
            raise ContractError("Panel still reports an active/unknown account")
        groups = body.get("activeInternalSquads")
        if not isinstance(groups, list):
            raise ContractError("Panel squad projection missing")
        ids = [s.get("uuid") if isinstance(s, dict) else s for s in groups]
        if any(not isinstance(s, str) for s in ids) or sorted(ids) != payload["activeInternalSquads"]:
            raise ContractError("Panel squads differ from desired projection")

    def project(self, desired: DesiredUser, *, now: datetime) -> ProjectionReceipt:
        """Absolute state only; never relative extend/reset or node restart commands.

        A receipt means the PANEL accepted/contains the projection, never node apply.
        Missing revoked users do not get recreated. Durable tombstones are caller-owned.
        """
        enabled = not desired.revoked and utc(desired.paid_until) > utc(now)
        body = self._get(desired.username)
        if body is None and not enabled:
            return ProjectionReceipt(None, desired.revision)
        payload = {
            "username": desired.username,
            "status": "ACTIVE" if enabled else "DISABLED",
            "activeInternalSquads": sorted(str(s) for s in desired.squads),
        }
        if enabled:
            payload.update(expireAt=timestamp(desired.paid_until), trafficLimitBytes=0)
        if body is None:
            create = dict(payload, vlessUuid=str(desired.vless_uuid), trafficLimitStrategy="NO_RESET")
            try:
                body = self._body(self.transport.send("POST", "/api/users", create))
                self._owned(body, desired)
                self._projected(body, payload, enabled)
                return ProjectionReceipt(body["id"], desired.revision)
            except (RetryablePanelError, PanelError) as exc:
                # An unknown POST outcome must first be read back. No second POST here.
                if not isinstance(exc, RetryablePanelError) and exc.status not in (400, 409):
                    raise
                body = self._get(desired.username)
                if body is None:
                    raise exc
        self._owned(body, desired)
        projected = self._body(self.transport.send("PATCH", "/api/users", payload))
        self._owned(projected, desired)
        self._projected(projected, payload, enabled)
        return ProjectionReceipt(projected["id"], desired.revision)
