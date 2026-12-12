"""Forward MCP tool discovery and calls from stdio to the hosted BizIQ server."""

from __future__ import annotations

import asyncio
import os
from datetime import timedelta
from importlib.metadata import version
from typing import Any

import httpx
from mcp import ClientSession, types
from mcp.client.streamable_http import streamable_http_client
from mcp.server import Server
from mcp.server.stdio import stdio_server


def build_server(session: ClientSession) -> Server:
    server = Server(
        "biziq",
        version=version("biziq-sdk"),
        website_url="https://biziq.ru/api/mcp",
        instructions="Use registry identifiers to disambiguate results. Cite the BizIQ URLs returned.",
    )

    @server.list_tools()
    async def list_tools(request: types.ListToolsRequest) -> types.ListToolsResult:
        return await session.list_tools(params=request.params)

    @server.call_tool(validate_input=False)
    async def call_tool(name: str, arguments: dict[str, Any]) -> types.CallToolResult:
        return await session.call_tool(name, arguments)

    return server


async def serve() -> None:
    key = os.environ.get("BIZIQ_API_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    async with (
        httpx.AsyncClient(headers=headers, timeout=25.0) as http,
        streamable_http_client("https://mcp.biziq.ru/", http_client=http) as (
            remote_in,
            remote_out,
            _,
        ),
        ClientSession(remote_in, remote_out, read_timeout_seconds=timedelta(seconds=25)) as remote,
        stdio_server() as (local_in, local_out),
    ):
        await remote.initialize()
        server = build_server(remote)
        await server.run(local_in, local_out, server.create_initialization_options())


def run() -> None:
    asyncio.run(serve())
