from __future__ import annotations

from pathlib import Path

from fastapi import HTTPException, status

from .config import Settings


def safe_join_workspace(remote_path: str, settings: Settings) -> Path:
    """Return a path within the workspace root for the provided remote path."""

    if not remote_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Missing path"
        )

    requested_path = Path(remote_path)
    if requested_path.is_absolute():
        candidate = requested_path.resolve()
    else:
        candidate = (settings.workspace_root / requested_path).resolve()

    if settings.workspace_root == candidate or settings.workspace_root in candidate.parents:
        return candidate
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN, detail="Path outside workspace"
    )
