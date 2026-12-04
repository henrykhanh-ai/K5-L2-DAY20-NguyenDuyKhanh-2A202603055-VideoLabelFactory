#!/usr/bin/env python3
"""Create one CVAT task per local video clip inside an existing project."""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any

VIDEO_SUFFIXES = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}


def natural_key(path: Path) -> list[Any]:
    return [
        int(part) if part.isdigit() else part.casefold()
        for part in re.split(r"(\d+)", path.name)
    ]


def discover_videos(input_path: Path) -> list[Path]:
    if not input_path.exists():
        raise ValueError(f"Input path does not exist: {input_path}")
    if input_path.is_file():
        candidates = [input_path]
    elif input_path.is_dir():
        candidates = [
            path for path in input_path.iterdir()
            if path.is_file() and path.suffix.casefold() in VIDEO_SUFFIXES
        ]
    else:
        raise ValueError(f"Input path is not a file or directory: {input_path}")

    unsupported = [path for path in candidates if path.suffix.casefold() not in VIDEO_SUFFIXES]
    if unsupported:
        raise ValueError(f"Unsupported video file: {unsupported[0]}")
    videos = sorted((path.resolve() for path in candidates), key=natural_key)
    if not videos:
        raise ValueError(f"No supported video files found in {input_path}")
    return videos


def build_plan(videos: list[Path], name_prefix: str) -> list[dict[str, str]]:
    return [
        {
            "name": f"{name_prefix} {video.stem}".strip(),
            "input_file": str(video),
        }
        for video in videos
    ]


def write_report(
    path: Path | None, host: str, project_id: int,
    status: str, tasks: list[dict[str, Any]],
) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "server": host,
        "project_id": project_id,
        "status": status,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "tasks": tasks,
    }
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def create_tasks(
    client,
    task_write_request,
    resource_type,
    host: str,
    project_id: int,
    plan: list[dict[str, str]],
    frame_step: int,
    report_path: Path | None,
) -> list[dict[str, Any]]:
    created = []
    write_report(report_path, host, project_id, "in_progress", created)
    for item in plan:
        task = client.tasks.create_from_data(
            spec=task_write_request(name=item["name"], project_id=project_id),
            resources=[item["input_file"]],
            resource_type=resource_type.LOCAL,
            data_params={"frame_step": frame_step},
        )
        result = {
            **item,
            "task_id": task.id,
            "frame_count": task.size,
            "url": f"{host.rstrip('/')}/tasks/{task.id}",
        }
        created.append(result)
        write_report(report_path, host, project_id, "in_progress", created)
        print(f"Created task {task.id}: {result['url']}")
    write_report(report_path, host, project_id, "completed", created)
    return created


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input", type=Path,
        help="one video file or a directory containing clips (one task per video)",
    )
    parser.add_argument(
        "--host", required=True,
        help="CVAT server URL, e.g. https://cvat.example.com",
    )
    parser.add_argument(
        "--project-id", type=int, required=True,
        help="existing CVAT project with the Lab v0 labels",
    )
    parser.add_argument(
        "--organization",
        help="CVAT organization slug when the project belongs to an organization",
    )
    parser.add_argument("--name-prefix", default="", help="optional prefix added to each filename")
    parser.add_argument("--frame-step", type=int, default=1, help="CVAT frame step (default: 1)")
    parser.add_argument("--token-env", default="CVAT_ACCESS_TOKEN", help="environment variable containing the CVAT PAT")
    parser.add_argument("--report", type=Path, help="write a JSON report, including partial progress")
    parser.add_argument(
        "--execute", action="store_true",
        help="upload videos and create tasks; without this flag, only preview the plan",
    )
    args = parser.parse_args(argv)

    parsed_host = urlsplit(args.host)
    if parsed_host.scheme not in {"http", "https"} or not parsed_host.netloc:
        parser.error("--host must be an absolute http:// or https:// URL")
    if args.project_id < 1:
        parser.error("--project-id must be a positive integer")
    if args.frame_step < 1:
        parser.error("--frame-step must be a positive integer")
    try:
        videos = discover_videos(args.input)
    except ValueError as exc:
        parser.error(str(exc))
    plan = build_plan(videos, args.name_prefix)

    if not args.execute:
        write_report(args.report, args.host, args.project_id, "preview", plan)
        print(f"Preview: {len(plan)} task(s) would be created in project {args.project_id}:")
        for item in plan:
            print(f"  {item['name']}: {item['input_file']}")
        print("Re-run with --execute to upload and create the tasks.")
        return 0

    token = os.environ.get(args.token_env, "").strip()
    if not token:
        parser.error(f"Set the CVAT personal access token in environment variable {args.token_env}")
    try:
        from cvat_sdk import make_client, models
        from cvat_sdk.core.proxies.tasks import ResourceType
    except ImportError:
        parser.error("CVAT task creation requires cvat-sdk; install requirements-cvat.txt")

    with make_client(args.host, access_token=token) as client:
        if args.organization is not None:
            client.organization_slug = args.organization
        create_tasks(
            client, models.TaskWriteRequest, ResourceType,
            args.host, args.project_id, plan, args.frame_step, args.report,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
