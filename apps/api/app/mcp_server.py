# MCP Server module
from mcp.server.fastmcp import FastMCP

def create_mcp_server():
    """Create and configure the MCP server."""
    server = FastMCP("CareerGraph Wiki")
    
    # TODO: Register MCP tools per T035, T049, T079, T091
    # - wiki_list_pages, wiki_read_page, wiki_create_page, wiki_update_page, wiki_delete_page
    # - wiki_lint, wiki_reindex
    # - wiki_ask
    # - github_sync, vercel_sync, cloudflare_sync, sync_apply_changes
    # - career_analyze_skills, career_match_opportunity, career_generate_resume
    
    return server
