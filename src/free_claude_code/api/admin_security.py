"""Shared local-only security boundary for Admin product surfaces."""

import ipaddress
import os
from urllib.parse import urlsplit

from fastapi import HTTPException, Request


def _is_loopback_host(host: str | None) -> bool:
    if host is None:
        return False
    normalized = host.strip().strip("[]").lower()
    if normalized == "localhost":
        return True
    try:
        return ipaddress.ip_address(normalized).is_loopback
    except ValueError:
        return False


def _origin_is_local(origin: str | None) -> bool:
    if origin in (None, ""):
        return True
    try:
        parsed = urlsplit(origin)
        _ = parsed.port
    except ValueError:
        return False
    return (
        parsed.scheme in {"http", "https"}
        and parsed.username is None
        and parsed.password is None
        and parsed.path == ""
        and parsed.query == ""
        and parsed.fragment == ""
        and _is_loopback_host(parsed.hostname)
    )


def _authority_is_local(authority: str | None) -> bool:
    if authority in (None, ""):
        return False
    try:
        parsed = urlsplit(f"//{authority}")
        _ = parsed.port
    except ValueError:
        return False
    return (
        parsed.username is None
        and parsed.password is None
        and parsed.path == ""
        and parsed.query == ""
        and parsed.fragment == ""
        and _is_loopback_host(parsed.hostname)
    )


def _codespaces_domain() -> str | None:
    """Return the trusted Codespaces forwarding domain only after explicit opt-in."""
    if (
        os.environ.get("CODESPACES") != "true"
        or os.environ.get("FCC_ALLOW_CODESPACES_ADMIN") != "true"
    ):
        return None
    domain = os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "")
    domain = domain.strip().strip(".").lower()
    return domain or None


def _is_codespaces_authority(authority: str | None) -> bool:
    """Accept only hostnames under the Codespaces forwarding domain on HTTPS."""
    domain = _codespaces_domain()
    if domain is None or authority in (None, ""):
        return False
    try:
        parsed = urlsplit(f"//{authority}")
        port = parsed.port
    except ValueError:
        return False
    hostname = parsed.hostname
    if (
        parsed.username is not None
        or parsed.password is not None
        or parsed.path != ""
        or parsed.query != ""
        or parsed.fragment != ""
        or port not in (None, 443)
        or hostname is None
    ):
        return False
    hostname = hostname.lower()
    suffix = f".{domain}"
    if not hostname.endswith(suffix):
        return False
    codespace_label = hostname[: -len(suffix)]
    return bool(codespace_label) and all(
        character.isalnum() or character == "-" for character in codespace_label
    )


def _codespaces_origin_matches(origin: str | None, authority: str | None) -> bool:
    """Reject cross-origin browser requests to the forwarded Admin interface."""
    if origin in (None, ""):
        return True
    try:
        parsed = urlsplit(origin)
        _ = parsed.port
        host = urlsplit(f"//{authority}")
    except ValueError:
        return False
    return (
        parsed.scheme == "https"
        and parsed.username is None
        and parsed.password is None
        and parsed.path == ""
        and parsed.query == ""
        and parsed.fragment == ""
        and _is_codespaces_authority(parsed.netloc)
        and parsed.hostname is not None
        and host.hostname is not None
        and parsed.hostname.lower() == host.hostname.lower()
    )


def _is_allowed_codespaces_request(request: Request) -> bool:
    authority = request.headers.get("host")
    return _is_codespaces_authority(authority) and _codespaces_origin_matches(
        request.headers.get("origin"), authority
    )


def require_loopback_admin(request: Request) -> None:
    """Allow Admin only locally, or through explicitly enabled private Codespaces."""
    client_host = request.client.host if request.client is not None else None
    if (
        _is_loopback_host(client_host)
        and _authority_is_local(request.headers.get("host"))
        and _origin_is_local(request.headers.get("origin"))
    ):
        return
    if _is_allowed_codespaces_request(request):
        return
    raise HTTPException(status_code=403, detail="Admin UI is local-only")
