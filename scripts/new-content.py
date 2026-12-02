#!/usr/bin/env python3
"""Create a Markdown entry for the site's Astro content collections."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CONTENT_ROOT = ROOT / "src" / "content"
CONTENT_TYPES = ("blog", "research", "project")
PROJECT_STATUSES = ("active", "archived", "wip")
PROJECT_ICONS = ("github", "gitlab", "npm", "web", "terminal")


def prompt(label: str, default: str | None = None, required: bool = True) -> str:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        value = input(f"{label}{suffix}: ").strip()
        if value:
            return value
        if default is not None:
            return default
        if not required:
            return ""
        print("This value is required.")


def prompt_choice(label: str, choices: tuple[str, ...], default: str | None = None) -> str:
    options = "/".join(choices)
    while True:
        value = prompt(f"{label} ({options})", default).lower()
        if value in choices:
            return value
        print(f"Choose one of: {', '.join(choices)}")


def prompt_bool(label: str, default: bool = False) -> bool:
    default_text = "y" if default else "n"
    while True:
        value = prompt(f"{label} (y/n)", default_text).lower()
        if value in {"y", "yes"}:
            return True
        if value in {"n", "no"}:
            return False
        print("Enter y or n.")


def slugify(value: str) -> str:
    slug = value.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def validate_date(value: str) -> str:
    try:
        date.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("date must use YYYY-MM-DD format") from error
    return value


def validate_url(value: str) -> str:
    if not value:
        return value
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL must start with http:// or https://")
    return value


def yaml_string(value: str) -> str:
    # JSON strings are valid YAML strings and safely escape punctuation.
    return json.dumps(value, ensure_ascii=False)


def build_frontmatter(
    collection: str,
    title: str,
    description: str,
    published: str,
    tags: list[str],
    draft: bool,
    project: dict[str, str] | None = None,
) -> str:
    lines = [
        "---",
        f"title: {yaml_string(title)}",
        f"description: {yaml_string(description)}",
        f"date: {published}",
        "tags:",
    ]

    if tags:
        lines.extend(f"  - {yaml_string(tag)}" for tag in tags)
    else:
        lines[-1] = "tags: []"

    lines.append(f"draft: {'true' if draft else 'false'}")

    if collection == "projects" and project is not None:
        lines.extend(
            [
                f"status: {project['status']}",
                f"icon: {project['icon']}",
            ]
        )
        if project.get("github"):
            lines.append(f"github: {yaml_string(project['github'])}")
        if project.get("url"):
            lines.append(f"url: {yaml_string(project['url'])}")

    lines.extend(["---", ""])
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", nargs="?", choices=CONTENT_TYPES)
    parser.add_argument("--title")
    parser.add_argument("--description")
    parser.add_argument("--slug")
    parser.add_argument("--date", dest="published", type=validate_date)
    parser.add_argument("--tags", help="Comma-separated tags")
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing file")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    content_type = args.collection or prompt_choice("Content type", CONTENT_TYPES)
    collection = "projects" if content_type == "project" else content_type
    title = args.title or prompt("Title")
    description = args.description or prompt("Description")

    default_slug = slugify(title)
    slug = slugify(args.slug) if args.slug else slugify(prompt("Slug", default_slug))
    if not slug:
        print("Could not create a valid slug.", file=sys.stderr)
        return 1

    published = args.published or prompt("Date", date.today().isoformat())
    try:
        published = validate_date(published)
    except argparse.ArgumentTypeError as error:
        print(error, file=sys.stderr)
        return 1

    tags_text = args.tags if args.tags is not None else prompt("Tags (comma-separated)", "", required=False)
    tags = [tag.strip() for tag in tags_text.split(",") if tag.strip()]
    draft = args.draft or prompt_bool("Draft", default=False)

    project = None
    if collection == "projects":
        status = prompt_choice("Status", PROJECT_STATUSES, "active")
        icon = prompt_choice("Icon", PROJECT_ICONS, "github")
        github = prompt("GitHub URL", "", required=False)
        url = prompt("Project URL", "", required=False)
        try:
            github = validate_url(github)
            url = validate_url(url)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 1
        project = {"status": status, "icon": icon, "github": github, "url": url}

    target = CONTENT_ROOT / collection / f"{slug}.md"
    if target.exists() and not args.force:
        print(f"Refusing to overwrite existing file: {target.relative_to(ROOT)}", file=sys.stderr)
        return 1

    frontmatter = build_frontmatter(
        collection, title, description, published, tags, draft, project
    )
    section_title = "Overview" if collection == "projects" else "Introduction"
    body = f"## {section_title}\n\nWrite your content here.\n"

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(frontmatter + body, encoding="utf-8")

    print(f"Created {target.relative_to(ROOT)}")
    print(f"URL: /{collection}/{slug}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
