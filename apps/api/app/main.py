"""
CareerGraph Wiki MCP API

FastAPI backend that provides:
- Wiki markdown file operations (CRUD, lint, reindex)
- Ask-anything with citations and confidence
- Graph generation from wiki content
- Source sync (GitHub, Vercel, Cloudflare)
- Career intelligence workflows
- MCP server integration
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import wiki, ask, sources, career
from app.mcp_server import create_mcp_server

app = FastAPI(
    title="CareerGraph Wiki MCP API",
    description="API for CareerGraph Wiki MCP UI",
    version="0.1.0",
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(wiki.router, prefix="/wiki", tags=["wiki"])
app.include_router(ask.router, prefix="/ask", tags=["ask"])
app.include_router(sources.router, prefix="/sources", tags=["sources"])
app.include_router(career.router, prefix="/career", tags=["career"])

# Create MCP server instance
mcp_server = create_mcp_server()


@app.on_event("startup")
async def startup_event():
    """Initialize wiki directory structure on startup."""
    import os
    from app.wiki.initializer import initialize_wiki
    wiki_root = os.getenv("WIKI_ROOT", "wiki")
    initialize_wiki(wiki_root)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
