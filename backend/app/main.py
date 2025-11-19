from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .file_routes import router as file_router
from .ws_handler import router as ws_router

app = FastAPI(title="AI Remote Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(file_router)
app.include_router(ws_router)


@app.on_event("startup")
def ensure_workspace() -> None:
    settings = get_settings()
    settings.workspace_root.mkdir(parents=True, exist_ok=True)
