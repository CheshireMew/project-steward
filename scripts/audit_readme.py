#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 oil-oil
# SPDX-License-Identifier: MIT
#
# Migrated from oil-oil/beautify-github-readme. See THIRD_PARTY_NOTICES.md.
"""Audit README structure, prose, explicit public-term exclusions, and assets."""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

from readme_header import (
    HeaderProfileError,
    load_profile,
    parse_navigation_targets,
    parse_repository,
    verify_readme_header,
)


MARKDOWN_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+[^)]*)?\)")
HTML_IMAGE = re.compile(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"'][^>]*>", re.I)
HTML_ALT = re.compile(r"\balt=[\"']([^\"']*)[\"']", re.I)
UNSAFE_SVG_TAGS = {"script", "foreignObject"}
SCOPE_MESSAGE = (
    "Scope: structural and prose-density checks, plus Star History and public-term "
    "checks when supplied; source currency, factual accuracy, "
    "remote endpoint availability, visual relevance, and rendered quality "
    "are not evaluated."
)
STRUCTURAL_BLOCK = re.compile(
    r"^(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||<|!\[|```|~~~)"
)
MARKDOWN_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
STAR_HISTORY_HEADING = re.compile(r"\bstar\s+history\b", re.I)
LEGAL_HEADING = re.compile(
    r"(?:licen[cs](?:e|ing)|许可|許可證|授[權权]|ライセンス|"
    r"third[\s-]*party|acknowledg|attribution|credits?|notices?|"
    r"第三方|第三者|致谢|謝辞)",
    re.I,
)


def local_target(src: str, base: Path) -> Path | None:
    if src.startswith(("http://", "https://", "data:", "#")):
        return None
    clean = src.split("#", 1)[0].split("?", 1)[0]
    return (base / clean).resolve()


def audit_svg(path: Path) -> list[str]:
    issues: list[str] = []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return [f"invalid SVG XML: {exc}"]

    if "viewBox" not in root.attrib:
        issues.append("missing viewBox")

    title_found = False
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag == "title":
            title_found = True
        if tag in UNSAFE_SVG_TAGS:
            issues.append(f"contains unsupported <{tag}>")
    if not title_found:
        issues.append("missing <title>")
    return issues


def content_blocks(text: str) -> list[tuple[int, str]]:
    blocks: list[tuple[int, str]] = []
    current: list[str] = []
    current_line = 0
    in_fence = False

    def flush() -> None:
        nonlocal current, current_line
        if current:
            blocks.append((current_line, " ".join(part.strip() for part in current)))
            current = []
            current_line = 0

    for line_number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            flush()
            blocks.append((line_number, stripped))
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not stripped:
            flush()
            continue
        if not current:
            current_line = line_number
        current.append(stripped)
    flush()
    return blocks


def is_prose_block(block: str) -> bool:
    return not STRUCTURAL_BLOCK.match(block)


def visible_character_count(block: str) -> int:
    without_links = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", block)
    without_markup = re.sub(r"[`*_~]", "", without_links)
    return len(without_markup)


def audit_prose_density(
    text: str,
    *,
    max_characters: int,
    max_consecutive: int,
) -> tuple[int, list[str]]:
    issues: list[str] = []
    prose_count = 0
    run: list[tuple[int, str]] = []

    def flush_run() -> None:
        nonlocal run
        if len(run) > max_consecutive:
            start = run[0][0]
            end = run[-1][0]
            issues.append(
                "prose wall from lines {}-{}: {} consecutive paragraphs "
                "(maximum {})".format(start, end, len(run), max_consecutive)
            )
        run = []

    for line_number, block in content_blocks(text):
        if not is_prose_block(block):
            flush_run()
            continue
        prose_count += 1
        run.append((line_number, block))
        length = visible_character_count(block)
        if length > max_characters:
            issues.append(
                "prose paragraph at line {} has {} characters (maximum {})".format(
                    line_number,
                    length,
                    max_characters,
                )
            )
    flush_run()
    return prose_count, issues


def visible_lines(text: str) -> list[str]:
    """Skip fenced examples and HTML comments while preserving source line numbers."""
    lines = []
    fence = ""
    in_comment = False
    for line in text.splitlines():
        lines.append("")
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
            continue
        opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if opening and not in_comment:
            fence = opening.group(1)
            continue
        while line:
            if in_comment:
                _, end, line = line.partition("-->")
                in_comment = not end
            else:
                segment, start, line = line.partition("<!--")
                lines[-1] += segment
                in_comment = bool(start)
    return lines


def markdown_headings(text: str) -> list[tuple[int, int, str]]:
    headings: list[tuple[int, int, str]] = []
    for line_number, line in enumerate(visible_lines(text), start=1):
        if line.startswith(("    ", "\t")):
            continue
        match = MARKDOWN_HEADING.match(line.strip())
        if match:
            headings.append((line_number, len(match.group(1)), match.group(2)))
    return headings


def audit_terminal_section_order(text: str) -> list[str]:
    headings = markdown_headings(text)
    star_sections = [
        (line, level, heading)
        for line, level, heading in headings
        if STAR_HISTORY_HEADING.search(heading)
    ]
    legal_sections = [
        (line, level, heading)
        for line, level, heading in headings
        if LEGAL_HEADING.search(heading)
    ]
    if not star_sections or not legal_sections:
        return []

    first_star = min(star_sections, key=lambda item: item[0])
    first_legal = min(legal_sections, key=lambda item: item[0])
    if first_star[0] < first_legal[0]:
        return []
    return [
        "Star History section must appear before license and third-party "
        "acknowledgements: Star History is at line {} and the first legal "
        "section is at line {}".format(first_star[0], first_legal[0])
    ]


class ChartMarkup(HTMLParser):
    """Collect actual picture elements, without merging sources across images."""

    def __init__(self) -> None:
        super().__init__()
        self.pictures: list[list[tuple[str, dict]]] = []
        self.current: list[tuple[str, dict]] | None = None

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "picture":
            self.current = []
        elif self.current is not None and tag in {"img", "source"}:
            self.current.append((tag, dict(attrs)))

    def handle_endtag(self, tag: str) -> None:
        if tag == "picture" and self.current is not None:
            self.pictures.append(self.current)
            self.current = None


def audit_chart(text: str, repository: str) -> list[str]:
    lines = visible_lines(text)
    headings = markdown_headings(text)
    sections = [(n, level) for n, level, title in headings if STAR_HISTORY_HEADING.search(title)]
    if len(sections) != 1:
        return ["expected one Star History section, found {}".format(len(sections))]
    start, level = sections[0]
    end = next((n - 1 for n, depth, _ in headings if n > start and depth <= level), len(lines))
    markup = ChartMarkup()
    body = "\n".join(lines[start:end])
    # Do not accept a picture shown as example code in place of the chart.
    body = re.sub(r"<(pre|code)\b[^>]*>.*?</\1\s*>", "", body, flags=re.I | re.S)
    body = re.sub(r"`+[^`]*`+", "", body)
    body = re.sub(r"^(?: {4}|\t).*?(?=<picture\b).*?$", "", body, flags=re.M | re.I)
    markup.feed(body)
    markup.close()
    if len(markup.pictures) != 1:
        return ["Star History needs one visible <picture> in its own section"]
    tags = markup.pictures[0]
    if [tag for tag, _ in tags] != ["source", "source", "img"]:
        return ["Star History needs dark and light <source> tags followed by a fallback <img>"]
    base = f"https://raw.githubusercontent.com/{repository}/star-history/"
    light = base + "star-history.svg"
    expected = {"dark": base + "star-history-dark.svg", "light": light}
    issues = []
    for theme, url in expected.items():
        media = rf"\(\s*prefers-color-scheme\s*:\s*{theme}\s*\)"
        matches = [a for _, a in tags[:2] if re.fullmatch(media, (a.get("media") or "").strip(), re.I)]
        if len(matches) != 1 or matches[0].get("srcset") != url:
            issues.append(f"Star History {theme} source must use {url}")
    image = tags[-1][1]
    if image.get("src") != light or "srcset" in image or not (image.get("alt") or "").strip():
        issues.append(f"Star History fallback needs alt text and src={light}")
    return issues


def audit_caller(root: Path, repository: str) -> list[str]:
    """Inspect the dedicated caller locally. This does not execute a workflow."""
    owner = "CheshireMew/project-steward"
    local = repository.casefold() == owner.casefold()
    caller = "update-star-history.yml" if local else "star-history.yml"
    path = root / ".github" / "workflows" / caller
    reusable = ".github/workflows/star-history.yml"
    expected = f"./{reusable}" if local else f"{owner}/{reusable}@main"
    if not path.is_file():
        return [f"missing Star History workflow: {path}"]
    if local and not (root / reusable).is_file():
        return [f"missing reusable workflow: {reusable}"]
    try:
        import yaml
    except ImportError:
        return ["Star History workflow validation requires PyYAML in this Python environment"]

    # Preserve the literal key 'on' and reject ambiguous duplicate mappings.
    class WorkflowLoader(yaml.BaseLoader):
        def construct_mapping(self, node, deep=False):
            values = super().construct_mapping(node, deep=deep)
            if len(values) != len(node.value):
                raise yaml.YAMLError("duplicate workflow key")
            return values

    try:
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=WorkflowLoader)
    except (OSError, ValueError, yaml.YAMLError):
        return [f"invalid Star History workflow YAML: {path}"]
    if not isinstance(data, dict):
        return [f"expected a workflow mapping: {path}"]
    events = data.get("on")
    if not isinstance(events, dict) or set(events) != {"schedule", "workflow_dispatch"}:
        return [f"{caller}: expected only schedule and workflow_dispatch triggers"]
    schedule = events["schedule"]
    if not isinstance(schedule, list) or not schedule or not all(
        isinstance(entry, dict) and isinstance(entry.get("cron"), str)
        and len(entry["cron"].split()) == 5 for entry in schedule
    ):
        return [f"{caller}: missing or malformed cron schedule"]
    if events["workflow_dispatch"] not in ("", {}):
        return [f"{caller}: expected workflow_dispatch without inputs"]
    jobs = data.get("jobs")
    if not isinstance(jobs, dict) or len(jobs) != 1:
        return [f"{caller}: expected a single Star History job"]
    job = next(iter(jobs.values()))
    if not isinstance(job, dict) or job.get("uses") != expected:
        return [f"{caller}: expected a job using {expected}"]
    if set(job) - {"name", "uses", "permissions"}:
        return [f"{caller}: expected an unconditional caller with default chart outputs"]
    permissions = data.get("permissions")
    if permissions != {"contents": "write"} or job.get("permissions", permissions) != permissions:
        return [f"{caller}: expected contents: write permissions only"]
    return []


def audit_star_history(readme: Path, repository: str, profile: dict | None) -> list[str]:
    root = readme.parent
    pages = {readme}
    if profile:
        pages.update(root / lang["path"] for lang in profile["languages"])
    else:
        pages.add(root / "README.md")
        pages.update(
            p for p in root.glob("README.*.md")
            if re.fullmatch(r"README\.[a-z]{2}(?:[-_][a-z0-9]+)*\.md", p.name, re.I)
        )
    issues = audit_caller(root, repository)
    for page in sorted(pages):
        try:
            text = page.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            issues.append(f"missing or unreadable language README: {page}")
            continue
        errors = audit_terminal_section_order(text) + audit_chart(text, repository)
        issues.extend(f"{page.name}: {message}" for message in errors)
    print(f"Star History: {repository}, local workflow and {len(pages)} README(s) checked")
    return issues


def audit_forbidden_public_terms(text: str, terms: list[str]) -> list[str]:
    issues: list[str] = []
    seen: set[str] = set()
    lines = text.splitlines()
    for raw_term in terms:
        term = raw_term.strip()
        folded = term.casefold()
        if not term or folded in seen:
            continue
        seen.add(folded)
        matches = [
            str(line_number)
            for line_number, line in enumerate(lines, start=1)
            if folded in line.casefold()
        ]
        if matches:
            issues.append(
                "forbidden public term {!r} appears at line{} {}".format(
                    term,
                    "s" if len(matches) > 1 else "",
                    ", ".join(matches),
                )
            )
    return issues


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme", type=Path)
    parser.add_argument("--header-profile", type=Path)
    parser.add_argument("--repository", help="OWNER/REPOSITORY")
    parser.add_argument(
        "--require-star-history",
        action="store_true",
        help="check the public repository's chart in all language pages and its caller workflow",
    )
    parser.add_argument("--language", help="current README language code")
    parser.add_argument("--project-name")
    parser.add_argument("--tagline")
    parser.add_argument("--identity-image")
    parser.add_argument("--identity-image-width", default="160")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--license-path", default="LICENSE")
    parser.add_argument("--allow-missing-languages", action="store_true")
    parser.add_argument(
        "--navigation-target",
        action="append",
        default=[],
        metavar="LINK_ID=PATH",
        help="resolve one project_path link to an existing Markdown file",
    )
    parser.add_argument("--max-prose-characters", type=int, default=360)
    parser.add_argument("--max-consecutive-prose", type=int, default=3)
    parser.add_argument(
        "--forbid-public-term",
        action="append",
        default=[],
        metavar="TERM",
        help="fail when TERM appears anywhere in the public README (repeatable)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    readme = args.readme.expanduser().resolve()
    if not readme.is_file():
        print(f"ERROR: README not found: {readme}")
        return 2

    if args.require_star_history:
        if not args.repository or args.allow_missing_languages:
            print("ERROR: --require-star-history requires --repository and all languages", file=sys.stderr)
            return 2
        try:
            parse_repository(args.repository)
        except HeaderProfileError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
    if args.header_profile and (
        not args.repository
        or not args.language
        or not args.project_name
        or not args.tagline
        or not args.identity_image
    ):
        print(
            "ERROR: --header-profile requires --repository, --language, "
            "--project-name, --tagline and --identity-image",
            file=sys.stderr,
        )
        return 2
    if not args.header_profile and (
        (args.repository and not args.require_star_history)
        or args.language
        or args.project_name
        or args.tagline
        or args.identity_image
        or args.navigation_target
    ):
        print(
            "ERROR: header identity, repository, language and navigation options "
            "require --header-profile",
            file=sys.stderr,
        )
        return 2
    if args.max_prose_characters < 1 or args.max_consecutive_prose < 1:
        print(
            "ERROR: prose density limits must be positive integers",
            file=sys.stderr,
        )
        return 2
    if any(not term.strip() for term in args.forbid_public_term):
        print(
            "ERROR: --forbid-public-term values must not be empty",
            file=sys.stderr,
        )
        return 2

    text = readme.read_text(encoding="utf-8")
    markdown_images = MARKDOWN_IMAGE.findall(text)
    sources = [src for _, src in markdown_images]
    html_tags = re.findall(r"<img\b[^>]*>", text, flags=re.I)
    sources.extend(HTML_IMAGE.findall(text))

    warnings: list[str] = []
    if not args.require_star_history:
        warnings.extend(audit_terminal_section_order(text))
    warnings.extend(
        audit_forbidden_public_terms(text, args.forbid_public_term)
    )
    prose_checked, prose_issues = audit_prose_density(
        text,
        max_characters=args.max_prose_characters,
        max_consecutive=args.max_consecutive_prose,
    )
    warnings.extend(prose_issues)
    for alt, src in markdown_images:
        if not alt.strip():
            warnings.append(f"Markdown image missing useful alt text: {src}")
    for tag in html_tags:
        match = HTML_ALT.search(tag)
        if not match or not match.group(1).strip():
            warnings.append(f"HTML image missing useful alt text: {tag[:100]}")

    checked = 0
    for src in dict.fromkeys(sources):
        target = local_target(src, readme.parent)
        if target is None:
            continue
        checked += 1
        if not target.is_file():
            warnings.append(f"missing image: {src}")
            continue
        if target.suffix.lower() == ".svg":
            for issue in audit_svg(target):
                warnings.append(f"{src}: {issue}")

    profile = None
    header_checked = False
    if args.header_profile:
        header_checked = True
        try:
            profile = load_profile(args.header_profile.expanduser().resolve())
            navigation_targets = parse_navigation_targets(args.navigation_target)
            verify_readme_header(
                readme,
                profile,
                repository=args.repository,
                current_language=args.language,
                project_name=args.project_name,
                tagline=args.tagline,
                identity_image=args.identity_image,
                identity_image_width=args.identity_image_width,
                branch=args.branch,
                license_path=args.license_path,
                allow_missing_languages=args.allow_missing_languages,
                navigation_targets=navigation_targets,
            )
        except HeaderProfileError as exc:
            warnings.append(f"managed README header: {exc}")

    if args.require_star_history:
        warnings.extend(audit_star_history(readme, args.repository, profile))

    print(f"README: {readme}")
    print(f"Local images checked: {checked}")
    print(f"Prose blocks checked: {prose_checked}")
    print(f"Managed header checked: {'yes' if header_checked else 'no'}")
    if not args.require_star_history:
        print("Star History presence and workflow not checked (use --require-star-history)")
    print(
        "Forbidden public terms checked: {}".format(
            len({term.strip().casefold() for term in args.forbid_public_term})
        )
    )
    print(SCOPE_MESSAGE)
    if warnings:
        print("Issues:")
        for warning in warnings:
            print(f"- {warning}")
        return 1
    print("OK: structural README checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
