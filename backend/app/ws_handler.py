from __future__ import annotations

import json
import time
import urllib.parse
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect

from .auth import check_ws_basic_auth
from .config import Settings, get_settings
from .shell_executor import run_shell_command
from .workspace import safe_join_workspace

router = APIRouter()


@router.websocket("/api/ws")
async def websocket_endpoint(
    websocket: WebSocket, settings: Settings = Depends(get_settings)
) -> None:
    try:
        check_ws_basic_auth(websocket.headers, settings)
    except HTTPException as exc:
        await websocket.close(code=exc.status_code, reason=exc.detail)
        return

    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            await handle_client_message(websocket, message, settings)
    except WebSocketDisconnect:
        return
async def handle_client_message(websocket: WebSocket, message: dict[str, Any], settings: Settings) -> None:
    payload = message.get("data", {}).get("payload", {})
    command_type = payload.get("commandType")
    client_message_id = message.get("data", {}).get("clientMessageId")
    session_id = message.get("data", {}).get("sessionId")

    try:
        if command_type == "terminal":
            await handle_terminal_command(
                websocket, payload, client_message_id, session_id, settings
            )
        elif command_type == "download":
            await handle_download_command(
                websocket, payload, client_message_id, session_id, settings
            )
        elif command_type == "upload_notify":
            await handle_upload_notify(websocket, payload, session_id, client_message_id)
        elif command_type == "ai_qa":
            await handle_ai_qa(websocket, payload, session_id, client_message_id)
        elif command_type == "ai_agent":
            await handle_ai_agent(websocket, payload, session_id, client_message_id)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown command type: {command_type}")
    except HTTPException as exc:
        await websocket.send_json(
            {
                "type": "tool_log",
                "data": {
                    "sessionId": session_id,
                    "message": exc.detail,
                    "level": "error",
                    "timestamp": int(time.time() * 1000),
                    "relatedClientMessageId": client_message_id,
                },
            }
        )


async def handle_terminal_command(
    websocket: WebSocket,
    payload: dict[str, Any],
    client_message_id: str,
    session_id: str | None,
    settings: Settings,
) -> None:
    command = payload.get("commandText", "")

    async def send_stdout(chunk: str) -> None:
        await websocket.send_json(
            {
                "type": "terminal_output",
                "data": {
                    "sessionId": session_id,
                    "relatedClientMessageId": client_message_id,
                    "output": chunk,
                    "isError": False,
                },
            }
        )

    async def send_stderr(chunk: str) -> None:
        await websocket.send_json(
            {
                "type": "terminal_output",
                "data": {
                    "sessionId": session_id,
                    "relatedClientMessageId": client_message_id,
                    "output": chunk,
                    "isError": True,
                },
            }
        )

    await run_shell_command(
        cmd=command,
        cwd=settings.workspace_root,
        on_stdout_chunk=send_stdout,
        on_stderr_chunk=send_stderr,
    )


async def handle_download_command(
    websocket: WebSocket,
    payload: dict[str, Any],
    client_message_id: str,
    session_id: str | None,
    settings: Settings,
) -> None:
    remote_path = payload.get("remotePath")
    file_path = safe_join_workspace(remote_path, settings)
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    download_url = (
        f"http://{settings.app_host}:{settings.app_port}/api/files/download?"
        + urllib.parse.urlencode({"path": str(file_path)})
    )

    await websocket.send_json(
        {
            "type": "download_ready",
            "data": {
                "sessionId": session_id,
                "clientMessageIdRef": client_message_id,
                "remotePath": str(file_path),
                "fileName": file_path.name,
                "fileSize": file_path.stat().st_size,
                "downloadUrl": download_url,
            },
        }
    )


async def handle_upload_notify(
    websocket: WebSocket,
    payload: dict[str, Any],
    session_id: str | None,
    client_message_id: str,
) -> None:
    remote_path = payload.get("remotePath")
    message = f"File uploaded: {remote_path}"
    await websocket.send_json(
        {
            "type": "tool_log",
            "data": {
                "sessionId": session_id,
                "agentRunId": None,
                "message": message,
                "level": "info",
                "timestamp": int(time.time() * 1000),
                "clientMessageIdRef": client_message_id,
            },
        }
    )


async def handle_ai_qa(
    websocket: WebSocket,
    payload: dict[str, Any],
    session_id: str | None,
    client_message_id: str,
) -> None:
    prompt = payload.get("prompt", "")
    message_id = f"msg-{uuid.uuid4().hex}"

    await websocket.send_json(
        {
            "type": "assistant_delta",
            "data": {
                "sessionId": session_id,
                "messageId": message_id,
                "clientMessageIdRef": client_message_id,
                "delta": "AI QA stub: ",
            },
        }
    )

    await websocket.send_json(
        {
            "type": "assistant_message_done",
            "data": {
                "sessionId": session_id,
                "messageId": message_id,
                "clientMessageIdRef": client_message_id,
                "content": f"AI QA stub: {prompt}",
                "role": "assistant",
            },
        }
    )


async def handle_ai_agent(
    websocket: WebSocket,
    payload: dict[str, Any],
    session_id: str | None,
    client_message_id: str,
) -> None:
    goal = payload.get("goal", "")
    message_id = f"msg-{uuid.uuid4().hex}"
    await websocket.send_json(
        {
            "type": "assistant_message_done",
            "data": {
                "sessionId": session_id,
                "messageId": message_id,
                "clientMessageIdRef": client_message_id,
                "content": f"Agent stub: 收到目标 => {goal}",
                "role": "assistant",
            },
        }
    )
