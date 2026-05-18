# Data Model: CareerGraph Wiki MCP UI

## WikiPage

- `slug`: stable path-like identifier, e.g. `projects/ai-portfolio`
- `path`: file path under wiki root
- `title`: display title
- `type`: `person | project | repo | deployment | domain | skill | technology | career | opportunity | evidence | query | source | provider`
- `tags`: controlled taxonomy values from SCHEMA.md
- `sources`: raw source references or external URLs
- `confidence`: `high | medium | low | unknown`
- `visibility`: `public | private | sensitive | ignored`
- `created`, `updated`: dates
- `frontmatter`: parsed YAML object
- `body`: markdown body
- `outgoing_links`: wikilinks found in body/frontmatter
- `backlinks`: generated inbound links
- `hash`: content hash for change detection

## RawSource

- `id`: provider-specific unique ID or generated hash
- `provider`: `github | vercel | cloudflare | manual | import`
- `source_type`: e.g. `repo`, `readme`, `deployment`, `dns_record`, `worker`, `zone`
- `source_url`: URL when available
- `ingested_at`: timestamp
- `sha256`: hash of raw body
- `visibility`: `public | private | sensitive | ignored`
- `redaction_status`: `clean | redacted | blocked`
- `path`: raw archive path
- `metadata`: non-secret provider metadata

## GraphNode

- `id`: stable node ID, usually page slug or raw source ID
- `label`: display name
- `type`: derived from page/source type
- `tags`: filterable tags
- `confidence`: derived confidence
- `career_value`: `high | medium | low | unknown`
- `source_count`: number of supporting sources
- `page_slug`: optional linked page

## GraphEdge

- `id`: stable edge ID
- `source`: node ID
- `target`: node ID
- `relationship`: `links_to | uses_skill | deployed_on | hosted_by | sourced_from | proves | mentions | requires | missing`
- `confidence`: confidence score/label
- `evidence`: source/page references

## ConnectorAccount

- `provider`: `github | vercel | cloudflare`
- `display_name`: non-secret label
- `status`: `not_configured | connected | degraded | error`
- `last_checked_at`: timestamp
- `scopes`: visible scopes/permissions when available
- `warnings`: redacted warnings

## SyncRun

- `id`: run identifier
- `provider`: source provider
- `status`: `queued | running | preview_ready | applied | failed | cancelled`
- `started_at`, `finished_at`: timestamps
- `cursor`: resumable checkpoint
- `counts`: fetched/created/updated/skipped/redacted counts
- `errors`: redacted error records
- `proposed_changes`: linked ProposedChange IDs

## ProposedChange

- `id`: change identifier
- `operation`: `create | update | delete | merge | ignore`
- `target_path`: intended wiki/raw path
- `reason`: why this change is proposed
- `before`: current content hash/summary
- `after`: proposed content hash/summary
- `diff`: textual diff where safe
- `status`: `pending | approved | rejected | applied`

## AskSession

- `id`: query session ID
- `question`: user question
- `retrieved_pages`: WikiPage slugs
- `retrieved_sources`: RawSource IDs
- `answer`: generated response
- `citations`: page/source citations
- `confidence`: answer confidence
- `saved_query_slug`: optional query page created from answer

## CareerClaim

- `id`: claim identifier
- `claim`: natural-language statement
- `claim_type`: `skill | production_experience | project_outcome | infrastructure | leadership | gap`
- `evidence`: citations to pages/raw sources
- `confidence`: `high | medium | low`
- `last_verified_at`: timestamp

## OpportunityAnalysis

- `id`: analysis ID
- `input_summary`: job/opportunity summary
- `matched_claims`: CareerClaim IDs
- `partial_matches`: evidence that may need strengthening
- `gaps`: missing skills/evidence
- `recommended_actions`: project/wiki improvements
- `generated_resume_bullets`: cited bullets
