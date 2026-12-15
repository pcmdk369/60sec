# short_automation_agent

Internal production coordinator for **Drama & Entertainment™** (PCMDK369™).

This module is designed to reduce repetitive work in the short-video workflow. It starts as a local-first, approval-gated orchestration layer; it does not replace the existing FRAMEFLOW video cutter or silently publish content.

## MVP capabilities

- Create and track short-video production jobs.
- Store story brief, target duration, aspect ratio and output platform metadata.
- Enforce a review gate before rendering/export approval.
- Enforce a separate human approval gate before publishing.
- Export a JSON job manifest for integration with the existing FastAPI/FFmpeg pipeline.
- Keep provider integrations optional; no paid API is called by default.

## Safety and cost controls

- Publishing is disabled by default.
- No credentials or API keys belong in source control.
- External generation, rendering, storage and publishing calls must be opt-in, budget-limited and logged.
- The agent must not claim that a video is generated unless a real render artifact exists.
- Preserve original source assets; no destructive cleanup in the MVP.
- Require explicit approval for publishing, spending, deletion and public-facing changes.

## Quick start

Requires Python 3.10+; standard library only.

```bash
python short_automation_agent/agent.py init
python short_automation_agent/agent.py create --title "The Mysterious Box" --duration 75 --story "A curious fox finds a box that whispers its name."
python short_automation_agent/agent.py list
```

The job store is created at `short_automation_agent/data/jobs.json` on first use. Do not commit real customer data or credentials.

## Job lifecycle

`IDEA → SCRIPT_DRAFT → SCRIPT_REVIEW → STORYBOARD → ASSET_PREP → RENDER_READY → RENDERED → QC_REVIEW → APPROVED → PUBLISH_READY → PUBLISHED`

Human approval is required to move from `SCRIPT_REVIEW` to production approval and from `PUBLISH_READY` to `PUBLISHED`. The current CLI intentionally does not publish to any platform.

## Planned integrations

1. FRAMEFLOW / existing FastAPI + FFmpeg processing pipeline.
2. Optional speech and caption providers behind adapter interfaces.
3. Platform-specific publishing adapters only after account authorization and explicit approval.
4. Analytics import and weekly performance reports.

## Current limitations

This is a workflow MVP, not an autonomous video generator. It does not generate scripts with an LLM, create 3D animation, render videos, upload files or publish posts. Those integrations require separate implementation, credentials, testing and budget controls.
