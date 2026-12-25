# Autonomous B2B Lead Research & Outbound Agent

A deterministic, hallucination-resistant outbound research pipeline that ingests a CSV of target accounts, gathers live company intelligence via the Tavily Search API, infers operational bottlenecks using Gemini 3.5, and enforces strict JSON schema validation via Pydantic.

## Why This Exists
Standard LLM outbound workflows fail in production due to stale training data, unverified claims, and malformed JSON outputs that break downstream CRM/n8n nodes. This pipeline solves all three:
* **Grounded Live Context:** Queries real-time product launches, engineering hiring, and company news before drafting a single word.
* **Strict Schema Enforcement:** Uses Pydantic `BaseModel` validation to guarantee consistent, machine-readable fields across batch runs.
* **Fault-Tolerant Batch Execution:** Isolates per-row API failures and respects rate limits so large lead lists complete reliably.

## Architecture
`leads.csv` -> **Tavily Live Search** -> **Context Grounding Prompt** -> **Gemini 3.5 + Pydantic Schema** -> `enriched_outreach.csv`

## Quickstart
1. Clone the repository and install dependencies:
   ```bash
   pip install -r requirements.txt