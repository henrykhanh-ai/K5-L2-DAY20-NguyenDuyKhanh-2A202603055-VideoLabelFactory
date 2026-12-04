#!/usr/bin/env python3
"""Create CVAT tasks from local clips, optionally using an assignment plan."""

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


def load_assignment_plan(path: Path) -> tuple[str, list[dict[str, Any]]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read assignment plan {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Assignment plan must be a JSON object: {path}")
    round_name = data.get("round")
    assignments = data.get("assignments")
    if not isinstance(round_name, str) or not round_name.strip():
        raise ValueError("Assignment plan needs a non-empty 'round'")
    if not isinstance(assignments, list) or not assignments:
        raise ValueError("Assignment plan needs a non-empty 'assignments' list")

    normalized = []
    seen: set[tuple[str, str]] = set()
    for index, assignment in enumerate(assignments, start=1):
        if not isinstance(assignment, dict):
            raise ValueError(f"Assignment {index} must be an object")
        member = assignment.get("member")
        role = assignment.get("role")
        clip = assignment.get("clip")
        independent = assignment.get("independent", False)
        if not all(isinstance(value, str) and value.strip() for value in (member, role, clip)):
            raise ValueError(f"Assignment {index} needs non-empty member, role, and clip")
        if not isinstance(independent, bool):
            raise ValueError(f"Assignment {index} 'independent' must be a boolean")
        key = (member.casefold(), clip.casefold())
        if key in seen:
            raise ValueError(f"Duplicate assignment for {member} and {clip}")
        seen.add(key)
        normalized.append({
            "member": member.strip(),
            "role": role.strip(),
            "clip": clip.strip(),
            "independent": independent,
        })
    return round_name.strip(), normalized


def load_assignee_ids(path: Path) -> dict[str, int]:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read assignee ID map {path}: {exc}") from exc
    if not isinstance(data, dict) or not data:
        raise ValueError("Assignee ID map must be a non-empty JSON object")
    result = {}
    for member, user_id in data.items():
        if not isinstance(member, str) or not member.strip():
            raise ValueError("Assignee ID map keys must be non-empty member names")
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id < 1:
            raise ValueError(f"CVAT user ID for {member!r} must be a positive integer")
        result[member.casefold()] = user_id
    return result


def build_plan(
    videos: list[Path],
    name_prefix: str,
    assignments: list[dict[str, Any]] | None = None,
    assignee_ids: dict[str, int] | None = None,
    round_name: str = "Round 1",
) -> list[dict[str, Any]]:
    if assignments is not None:
        videos_by_stem = {video.stem.casefold(): video for video in videos}
        if len(videos_by_stem) != len(videos):
            raise ValueError("Input videos contain duplicate filenames with different extensions")
        assigned_clips = {item["clip"].casefold() for item in assignments}
        unknown_videos = [
            video.stem for video in videos
            if video.stem.casefold() not in assigned_clips
        ]
        if unknown_videos:
            raise ValueError(
                "No assignment found for input video(s): " + ", ".join(unknown_videos)
            )
        plan = []
        for assignment in assignments:
            video = videos_by_stem.get(assignment["clip"].casefold())
            if video is None:
                continue
            member = assignment["member"]
            clip = assignment["clip"]
            name = f"{round_name} - {member} - {clip}"
            if assignment["independent"]:
                name += " (independent)"
            if name_prefix.strip():
                name = f"{name_prefix.strip()} {name}"
            item = {
                "name": name,
                "input_file": str(video),
                "clip": clip,
                "member": member,
                "role": assignment["role"],
                "independent": assignment["independent"],
            }
            assignee_id = (assignee_ids or {}).get(member.casefold())
            if assignee_id is not None:
                item["assignee_id"] = assignee_id
            plan.append(item)
        return plan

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
        task_args = {"name": item["name"], "project_id": project_id}
        if "assignee_id" in item:
            task_args["assignee_id"] = item["assignee_id"]
        task = client.tasks.create_from_data(
            spec=task_write_request(**task_args),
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
    parser.add_argument(
        "--assignment-plan", type=Path,
        help="JSON member/clip assignment plan; repeated clips become separate tasks",
    )
    parser.add_argument(
        "--assignee-ids", type=Path,
        help="JSON mapping from member names to numeric CVAT user IDs (required to execute an assignment plan)",
    )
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
    assignments = None
    assignee_ids = None
    round_name = "Round 1"
    try:
        if args.assignment_plan is not None:
            round_name, assignments = load_assignment_plan(args.assignment_plan)
        if args.assignee_ids is not None:
            assignee_ids = load_assignee_ids(args.assignee_ids)
        plan = build_plan(
            videos, args.name_prefix, assignments, assignee_ids, round_name,
        )
    except ValueError as exc:
        parser.error(str(exc))

    if args.execute and assignments is not None:
        missing_members = sorted({
            item["member"] for item in plan if "assignee_id" not in item
        })
        if missing_members:
            parser.error(
                "Assignment plan execution needs CVAT user IDs for: "
                + ", ".join(missing_members)
                + "; supply them with --assignee-ids"
            )

    if not args.execute:
        write_report(args.report, args.host, args.project_id, "preview", plan)
        print(f"Preview: {len(plan)} task(s) would be created in project {args.project_id}:")
        for item in plan:
            assignment = (
                f" | {item['member']} ({item['role']})"
                if "member" in item else ""
            )
            print(f"  {item['name']}: {item['input_file']}{assignment}")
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
