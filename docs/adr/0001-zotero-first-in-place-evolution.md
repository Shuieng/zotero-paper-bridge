# Zotero-First In-Place Evolution and External Pipeline Boundary

Status: accepted

We are evolving `zotero-paper-bridge` in place from a paper-ingestion bridge into an end-to-end "acquire → structure → close-read → verify → archive" platform for AI agents, with local Zotero 7 as the mandatory library backbone for v1. Rather than reimplementing multi-paper dataset curation or full-manuscript citation auditing inside this repository, `zotero-paper-bridge` exposes an isolated Workspace Export bridge so campus-fetched Zotero items (such as IEEE Xplore PDFs and supplements) feed seamlessly into specialized external skills (such as Antigravity's `scientific-literature` suite) as well as CLI/MCP coding agents.

## Considered Options

- **New standalone Local-First monorepo bundling `paper_bridge`**: Broader initial audience outside Zotero, but splits repository history and increases upfront packaging scope before core deep-reading mechanics are proven.
- **Full-stack suite reimplementing multi-paper curation and manuscript citation checking**: Self-contained, but duplicates mature external skills and blurs the project's local Zotero backbone focus.
- **In-place Zotero-first evolution + Workspace Export bridge (chosen)**: Single repo and release train, solves local Zotero + campus IEEE/arXiv close reading deeply, and empowers external curation/citation-audit pipelines with local files they cannot fetch behind paywalls.

## Consequences

- Paper identity in v1 centers on Zotero items (while source parsing remains modular behind a source adapter so non-Zotero backends can plug in later).
- Scope stays strictly within acquisition, multimodal structuring, single-paper verifiable close reading, Zotero Child Note archiving, and isolated Workspace Export; multi-paper dataset curation, full-manuscript citation auditing, manuscript drafting/peer-review pipelines (ARS), and automated Paper2Code execution remain out of scope.
