#!/usr/bin/env python3
"""Local-first production job tracker for Drama & Entertainment™.

Standard-library-only MVP. It does not generate, render, upload or publish media.
"""
from __future__ import annotations

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STORE = ROOT / "data" / "jobs.json"
STATES = [
    "IDEA", "SCRIPT_DRAFT", "SCRIPT_REVIEW", "STORYBOARD", "ASSET_PREP",
    "RENDER_READY", "RENDERED", "QC_REVIEW", "APPROVED",
    "PUBLISH_READY", "PUBLISHED",
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_jobs() -> list[dict]:
    if not STORE.exists():
        return []
    return json.loads(STORE.read_text(encoding="utf-8"))


def save_jobs(jobs: list[dict]) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    temp = STORE.with_suffix(".tmp")
    temp.write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(STORE)


def init_store() -> None:
    save_jobs(load_jobs())
    print(f"Initialized local job store: {STORE}")


def create_job(title: str, duration: int, story: str) -> None:
    if not 60 <= duration <= 90:
        raise SystemExit("Duration must be between 60 and 90 seconds.")
    jobs = load_jobs()
    job = {
        "id": str(uuid.uuid4()),
        "title": title,
        "story_brief": story,
        "duration_seconds": duration,
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "status": "IDEA",
        "created_at": now(),
        "updated_at": now(),
        "approval_log": [],
        "artifacts": [],
    }
    jobs.append(job)
    save_jobs(jobs)
    print(json.dumps(job, indent=2, ensure_ascii=False))


def list_jobs() -> None:
    jobs = load_jobs()
    for job in jobs:
        print(f'{job["id"][:8]}  {job["status"]:<14}  {job["duration_seconds"]:>2}s  {job["title"]}')
    if not jobs:
        print("No production jobs yet.")


def advance_job(job_id: str, approve: bool) -> None:
    jobs = load_jobs()
    job = next((item for item in jobs if item["id"].startswith(job_id)), None)
    if job is None:
        raise SystemExit("Job not found. Use 'list' to view job IDs.")
    current = job["status"]
    if current in {"PUBLISHED", "PUBLISH_READY"}:
        raise SystemExit("Publishing is not implemented. The agent will not publish content.")
    index = STATES.index(current)
    if index >= STATES.index("PUBLISH_READY"):
        raise SystemExit("Job cannot advance further.")
    next_state = STATES[index + 1]
    approval_states = {"SCRIPT_REVIEW", "QC_REVIEW"}
    if current in approval_states and not approve:
        raise SystemExit(f"Human approval required to move from {current}. Re-run with --approve.")
    if current == "RENDER_READY":
        raise SystemExit("A real render integration is required; manual status advancement is disabled.")
    if current == "RENDERED":
        raise SystemExit("Attach and verify a real rendered artifact before QC; artifact verification is not implemented yet.")
    job["status"] = next_state
    job["updated_at"] = now()
    if current in approval_states:
        job["approval_log"].append({"stage": current, "approved_at": now(), "approved_by": "local_operator"})
    save_jobs(jobs)
    print(f'{job["id"][:8]}: {current} -> {next_state}')


def main() -> None:
    parser = argparse.ArgumentParser(description="Drama & Entertainment short-video workflow agent")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    create = sub.add_parser("create")
    create.add_argument("--title", required=True)
    create.add_argument("--duration", type=int, default=75)
    create.add_argument("--story", required=True)
    sub.add_parser("list")
    advance = sub.add_parser("advance", help="Advance one workflow stage")
    advance.add_argument("--id", required=True, help="Full or unique job ID prefix")
    advance.add_argument("--approve", action="store_true", help="Record explicit human approval at review gates")
    args = parser.parse_args()

    if args.command == "init":
        init_store()
    elif args.command == "create":
        create_job(args.title, args.duration, args.story)
    elif args.command == "list":
        list_jobs()
    elif args.command == "advance":
        advance_job(args.id, args.approve)


if __name__ == "__main__":
    main()
