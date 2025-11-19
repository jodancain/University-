from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Awaitable, Callable


async def run_shell_command(
    cmd: str,
    cwd: Path,
    on_stdout_chunk: Callable[[str], Awaitable[None]],
    on_stderr_chunk: Callable[[str], Awaitable[None]],
) -> int:
    """Run a shell command and stream stdout/stderr to callbacks."""

    process = await asyncio.create_subprocess_exec(
        "/bin/bash",
        "-lc",
        cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(cwd),
    )

    async def _stream(reader: asyncio.StreamReader, callback: Callable[[str], Awaitable[None]]):
        while True:
            chunk = await reader.read(1024)
            if not chunk:
                break
            await callback(chunk.decode(errors="replace"))

    await asyncio.gather(
        _stream(process.stdout, on_stdout_chunk),
        _stream(process.stderr, on_stderr_chunk),
    )

    return await process.wait()
