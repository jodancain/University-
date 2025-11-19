from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from fastapi import Form

from .auth import require_basic_auth
from .config import Settings, get_settings
from .workspace import safe_join_workspace

router = APIRouter(prefix="/api", tags=["files"])


@router.get("/test-connection")
async def test_connection(_: str = Depends(require_basic_auth)) -> dict[str, object]:
    return {"ok": True, "message": "connection ok"}


@router.post("/files/upload")
async def upload_file(
    remotePath: str = Form(...),
    file: UploadFile = File(...),
    sessionId: str | None = Form(None),
    _: str = Depends(require_basic_auth),
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    destination = safe_join_workspace(remotePath, settings)

    # Determine final path
    is_directory = remotePath.endswith("/") or destination.is_dir()
    final_path: Path
    if is_directory:
        final_path = destination / file.filename
    else:
        final_path = destination

    final_path.parent.mkdir(parents=True, exist_ok=True)

    size = 0
    with final_path.open("wb") as buffer:
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            buffer.write(chunk)

    file_id = f"file-{uuid.uuid4().hex}"
    return {
        "remotePath": str(final_path),
        "fileId": file_id,
        "fileName": file.filename,
        "fileSize": size,
        "sessionId": sessionId,
    }


@router.get("/files/download")
async def download_file(
    path: str,
    _: str = Depends(require_basic_auth),
    settings: Settings = Depends(get_settings),
):
    file_path = safe_join_workspace(path, settings)
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    return FileResponse(
        path=file_path,
        media_type="application/octet-stream",
        filename=file_path.name,
    )
