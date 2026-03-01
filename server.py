"""
Google Docs MCP Server
Exposes Google Docs operations as MCP tools for AI agents.
Compatible with mcp>=1.0.0
"""

import asyncio
import os
from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import Tool, TextContent
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.requests import Request
from starlette.responses import JSONResponse
import uvicorn

from auth.google_auth import get_google_services
from tools.read import read_document
from tools.create import create_document
from tools.edit import edit_document
from tools.search import list_documents, search_documents

# Initialize the MCP server
app = Server("google-docs-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """Register all available tools with the MCP server."""
    return [
        Tool(
            name="read_document",
            description="Read the full content of a Google Doc by its document ID or URL.",
            inputSchema={
                "type": "object",
                "properties": {
                    "document_id": {
                        "type": "string",
                        "description": "The Google Doc ID or full URL"
                    }
                },
                "required": ["document_id"]
            }
        ),
        Tool(
            name="create_document",
            description="Create a new Google Doc with a title and optional initial content.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title of the new document"
                    },
                    "content": {
                        "type": "string",
                        "description": "Optional initial text content for the document"
                    }
                },
                "required": ["title"]
            }
        ),
        Tool(
            name="edit_document",
            description="Append or replace text content in an existing Google Doc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "document_id": {
                        "type": "string",
                        "description": "The Google Doc ID or full URL"
                    },
                    "content": {
                        "type": "string",
                        "description": "The text content to insert"
                    },
                    "mode": {
                        "type": "string",
                        "enum": ["append", "replace"],
                        "description": "Whether to append or replace content. Default: append"
                    }
                },
                "required": ["document_id", "content"]
            }
        ),
        Tool(
            name="list_documents",
            description="List recent Google Docs in your Google Drive.",
            inputSchema={
                "type": "object",
                "properties": {
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of documents to return (default: 10, max: 50)"
                    }
                }
            }
        ),
        Tool(
            name="search_documents",
            description="Search for Google Docs by name or content keyword.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query to find documents"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results to return (default: 10)"
                    }
                },
                "required": ["query"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Route tool calls to the appropriate handler."""
    try:
        docs_service, drive_service = get_google_services()

        if name == "read_document":
            result = read_document(docs_service, arguments["document_id"])

        elif name == "create_document":
            result = create_document(
                docs_service,
                drive_service,
                title=arguments["title"],
                content=arguments.get("content", "")
            )

        elif name == "edit_document":
            result = edit_document(
                docs_service,
                document_id=arguments["document_id"],
                content=arguments["content"],
                mode=arguments.get("mode", "append")
            )

        elif name == "list_documents":
            result = list_documents(
                drive_service,
                max_results=arguments.get("max_results", 10)
            )

        elif name == "search_documents":
            result = search_documents(
                drive_service,
                query=arguments["query"],
                max_results=arguments.get("max_results", 10)
            )

        else:
            result = f"Unknown tool: {name}"

    except Exception as e:
        result = f"Error executing tool '{name}': {str(e)}"

    return [TextContent(type="text", text=str(result))]


# ─── SSE Transport ────────────────────────────────────────────────────────────

sse = SseServerTransport("/messages/")


async def handle_sse(request: Request):
    async with sse.connect_sse(
        request.scope, request.receive, request._send
    ) as streams:
        await app.run(
            streams[0], streams[1], app.create_initialization_options()
        )


async def health(request: Request):
    return JSONResponse({"status": "ok", "server": "google-docs-mcp"})


starlette_app = Starlette(
    routes=[
        Route("/sse", endpoint=handle_sse),
        Route("/messages/", endpoint=sse.handle_post_message, methods=["POST"]),
        Route("/health", endpoint=health),
    ]
)


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    print(f"🚀 Google Docs MCP Server starting on port {port}")
    print(f"📡 SSE endpoint: /sse")
    print(f"❤️  Health check: /health")
    uvicorn.run(starlette_app, host="0.0.0.0", port=port)