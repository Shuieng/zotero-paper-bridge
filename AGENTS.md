# Repository Rules

- Never bypass paywalls, CAPTCHAs, institutional logins, or anti-bot gates; hand off gated papers to the user's browser (`needs_manual`).
- Prefer canonical DOIs, IEEE document URLs, or arXiv IDs over bare titles; use Zotero MCP tools directly for read-only queries.
- Keep scope within local Zotero 7 acquisition, verifiable close reading, and archiving (zero mandatory external LLM calls).
- Run `pytest && ruff check . && mypy paper_bridge` before finishing.
