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
    for job in load_jobs():
        print(f'{job["id"][:8]}  {job["status"]:<14}  {job["duration_seconds"]:>2}s  {job["title"]}')
    if not STORE.exists() or not load_jobs():
        print("No production jobs yet.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Drama & Entertainment short-video workflow agent")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    create = sub.add_parser("create")
    create.add_argument("--title", required=True)
    create.add_argument("--duration", type=int, default=75)
    create.add_argument("--story", required=True)
    sub.add_parser("list")
    args = parser.parse_args()

    if args.command == "init":
        init_store()
    elif args.command == "create":
        create_job(args.title, args.duration, args.story)
    elif args.command == "list":
        list_jobs()


if __name__ == "__main__":
    main()
