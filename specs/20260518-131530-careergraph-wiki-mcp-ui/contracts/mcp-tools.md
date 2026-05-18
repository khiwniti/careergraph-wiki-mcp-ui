# MCP Contract: CareerGraph Wiki MCP UI

## Tools

### wiki_list_pages
Input: `{ "type"?: string, "tag"?: string, "query"?: string }`  
Output: `{ "pages": WikiPageSummary[] }`

### wiki_read_page
Input: `{ "slug": string }`  
Output: `{ "page": WikiPage }`

### wiki_create_page
Input: `{ "slug": string, "frontmatter": object, "body": string }`  
Output: `{ "page": WikiPage, "log_entry": string }`

### wiki_update_page
Input: `{ "slug": string, "frontmatter"?: object, "body"?: string, "expected_hash"?: string }`  
Output: `{ "page": WikiPage, "changed": boolean, "log_entry": string }`

### wiki_delete_page
Input: `{ "slug": string, "mode": "trash" | "permanent", "confirm_broken_links"?: boolean }`  
Output: `{ "deleted": boolean, "broken_links": string[], "log_entry": string }`

### wiki_search
Input: `{ "query": string, "types"?: string[], "limit"?: number }`  
Output: `{ "results": SearchResult[] }`

### wiki_get_graph
Input: `{ "types"?: string[], "tags"?: string[], "include_sources"?: boolean }`  
Output: `{ "nodes": GraphNode[], "edges": GraphEdge[] }`

### wiki_lint
Input: `{ "fix"?: boolean }`  
Output: `{ "issues": LintIssue[], "fixed": LintIssue[] }`

### wiki_reindex
Input: `{ "scope": "all" | "changed" }`  
Output: `{ "indexed_pages": number, "indexed_sources": number, "duration_ms": number }`

### wiki_ask
Input: `{ "question": string, "save"?: boolean, "mode"?: "general" | "career" | "opportunity" }`  
Output: `{ "answer": string, "citations": Citation[], "confidence": string, "saved_query_slug"?: string }`

### github_sync
Input: `{ "owner"?: string, "repo"?: string, "preview_only": boolean }`  
Output: `{ "sync_run": SyncRun, "proposed_changes": ProposedChange[] }`

### vercel_sync
Input: `{ "project_id"?: string, "preview_only": boolean }`  
Output: `{ "sync_run": SyncRun, "proposed_changes": ProposedChange[] }`

### cloudflare_sync
Input: `{ "zone_id"?: string, "preview_only": boolean }`  
Output: `{ "sync_run": SyncRun, "proposed_changes": ProposedChange[] }`

### sync_apply_changes
Input: `{ "change_ids": string[] }`  
Output: `{ "applied": ProposedChange[], "rejected": ProposedChange[], "errors": RedactedError[] }`

### career_analyze_skills
Input: `{ "focus"?: string }`  
Output: `{ "strongest": CareerClaim[], "weak": CareerClaim[], "gaps": CareerClaim[] }`

### career_match_opportunity
Input: `{ "description": string }`  
Output: `{ "analysis": OpportunityAnalysis }`

### career_generate_resume
Input: `{ "target_role"?: string, "evidence_only": true }`  
Output: `{ "summary": string, "bullets": CitedBullet[], "warnings": string[] }`

## Resources

- `wiki://schema`
- `wiki://index`
- `wiki://log`
- `wiki://pages/{slug}`
- `wiki://raw/github/{id}`
- `wiki://raw/vercel/{id}`
- `wiki://raw/cloudflare/{id}`
- `wiki://graph`
- `wiki://career/profile`
- `wiki://career/skills`
- `wiki://career/projects`

## Prompts

- `career_evidence_answer`: Answer only from cited evidence.
- `career_resume_writer`: Generate resume bullets from verified claims.
- `wiki_page_summarizer`: Summarize and cross-link wiki pages.
- `source_change_reviewer`: Explain proposed sync diffs and risks.
