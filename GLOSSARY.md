# Zotero Paper Bridge

An end-to-end local system for compliant academic paper acquisition into Zotero 7 and verifiable, multimodal close reading by AI agents.

## Language

**Ingest**:
Fetching a paper's bibliographic metadata and primary PDF from an external source (such as arXiv, IEEE Xplore, or a manual inbox drop) and storing it in local Zotero 7 without bypassing publisher access controls.
_Avoid_: Scrape, sync, import

**Workspace Export**:
A deterministic, isolated local directory projection of one or more Zotero paper items—packaging their primary PDFs, supplementary attachments, and bibliographic manifest—for consumption by external literature pipelines.
_Avoid_: Raw copy, scrape dump, library backup

**Source Bundle**:
A local, version-hashed, multimodal structured representation of a Zotero paper item, indexing its sections, equations, appendices, extracted figures, and supplementary attachments for targeted reading.
_Avoid_: Full-text dump, cache blob, raw text

**Read Depth**:
The four-tier scale classifying how much of a paper was objectively read: `L0` (`metadata`), `L1` (`outline`: abstract + table of contents, equation list, appendix list, figure inventory, and supplement inventory), `L2` (`targeted`: named sections, equations, figures, supplements, or pages), and `L3` (`full_closeread`: comprehensive body, appendix, and core multimodal evidence coverage).
_Avoid_: Summary level, confidence score

**Read Ledger**:
An append-only server-side record of which sections, equations, appendices, figures, supplements, and rendered pages of a paper an agent actually opened via reading tools, bound to the Source Bundle's cryptographic hash.
_Avoid_: Reading log, agent self-report, history

**Anchor**:
A verifiable dual-track provenance pointer into a specific Source Bundle, pairing a verbatim source excerpt or figure/table cell locator (with normalized page or sheet coordinates) alongside the grounded claim or normalized value.
_Avoid_: Citation link, fuzzy reference, ungrounded value

**Entailment Audit**:
An optional secondary semantic check evaluating whether the source evidence referenced by an Anchor logically supports, contradicts, or leaves inconclusive its attributed claim in a Reading Note.
_Avoid_: Hallucination score, auto-grade

**Reading Note**:
A structured close-reading artifact authored for a Zotero paper item, containing grounded analysis with Anchors and a verified Read Receipt, archived back to the item as a Zotero Child Note.
_Avoid_: Summary, chat reply, scratchpad

**Read Receipt**:
A deterministic, human- and machine-readable attestation generated from the Read Ledger and Anchor checks, stating the source fidelity, observed Read Depth, verified anchor coverage, and any optional Entailment Audit outcome backing a Reading Note.
_Avoid_: Verification score, LLM grade, summary badge
