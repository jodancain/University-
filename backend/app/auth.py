from __future__ import annotations

import base64
from typing import Tuple

from fastapi import Depends, HTTPException, Request, status
from starlette.datastructures import Headers

from .config import Settings, get_settings


WWW_AUTHENTICATE_HEADER = {"WWW-Authenticate": "Basic"}


def _decode_basic_header(auth_header: str) -> Tuple[str, str]:
    if not auth_header.lower().startswith("basic "):
        raise ValueError("Invalid authorization header")
    encoded = auth_header.split(" ", 1)[1].strip()
    try:
        decoded = base64.b64decode(encoded).decode()
    except Exception as exc:  # pragma: no cover - defensive
        raise ValueError("Invalid base64 for basic auth") from exc
    if ":" not in decoded:
        raise ValueError("Malformed basic auth payload")
    username, password = decoded.split(":", 1)
    return username, password


async def require_basic_auth(
    request: Request, settings: Settings = Depends(get_settings)
) -> str:
    """FastAPI dependency that enforces HTTP basic auth."""

    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization header",
            headers=WWW_AUTHENTICATE_HEADER,
        )
    try:
        username, password = _decode_basic_header(auth_header)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers=WWW_AUTHENTICATE_HEADER,
        ) from exc

    if username != settings.basic_user or password != settings.basic_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers=WWW_AUTHENTICATE_HEADER,
        )
    return username


def check_ws_basic_auth(headers: Headers, settings: Settings) -> None:
    """Validate basic auth for WebSocket connections."""

    auth_header = headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=4401, detail="Missing Authorization header")
    try:
        username, password = _decode_basic_header(auth_header)
    except ValueError as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=4401, detail=str(exc)) from exc

    if username != settings.basic_user or password != settings.basic_password:
        raise HTTPException(status_code=4401, detail="Invalid credentials")
