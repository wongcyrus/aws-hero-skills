#!/usr/bin/env python3
"""
Lint Markdown files for AWS Builder Center (builder.aws.com) readiness.

Checks:
  - Unescaped MDX-breaking angle brackets (<...>) or curly braces ({...}) outside code
  - GFM single-tilde strikethrough hazards (2+ '~' outside code on one line)
  - Relative image/doc links that will break when pasted into Builder Center
  - External non-AWS image hosts (e.g. raw.githubusercontent.com -> HTTP 422 INVALID_ASSET_DOMAIN)
  - Unbalanced <SimpleTabs> / <SimpleTab> tags
  - Duplicate top-level '# H1' headings (Builder Center uses a separate Title field)
  - Optional forbidden PII/private-domain regex matches (--forbid-regex)

Exit code: 0 if no errors, 1 if any error is found.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLOWED_JSX = re.compile(r"^<(?:SimpleTabs|/SimpleTabs|SimpleTab\s+name=\"[^\"]+\"|/SimpleTab|Youtube\s+id=\"[^\"]+\"\s*/?)>$")
INLINE_CODE = re.compile(r"`[^`]*`")
MD_IMAGE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
MD_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
HEADER_H1 = re.compile(r"^#\s+\S")
TABLE_COLON_DIV = re.compile(r"^\|\s*:?-{2,}:?\s*\|")


def strip_inline_code(line: str) -> str:
    return INLINE_CODE.sub("", line)


def lint_file(path: Path, forbid_re: re.Pattern[str] | None, allow_external_images: bool) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    in_code = False
    tabs_depth = 0
    tab_open = False

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()

        if forbid_re and forbid_re.search(line):
            errors.append(f"{path}:{idx}: forbidden pattern matched (potential PII or private identifier)")

        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if HEADER_H1.match(stripped):
            warnings.append(f"{path}:{idx}: top-level '# H1' found (omit from Builder Center body; put in Title field)")

        if stripped.startswith("<SimpleTabs"):
            if not ALLOWED_JSX.match(stripped):
                errors.append(f"{path}:{idx}: malformed <SimpleTabs> tag")
            tabs_depth += 1
            continue
        if stripped == "</SimpleTabs>":
            if tabs_depth <= 0 or tab_open:
                errors.append(f"{path}:{idx}: unexpected </SimpleTabs>")
            else:
                tabs_depth -= 1
            continue
        if stripped.startswith("<SimpleTab"):
            if not ALLOWED_JSX.match(stripped) or tabs_depth <= 0 or tab_open:
                errors.append(f"{path}:{idx}: malformed or misplaced <SimpleTab> tag")
            else:
                tab_open = True
            continue
        if stripped == "</SimpleTab>":
            if not tab_open:
                errors.append(f"{path}:{idx}: unexpected </SimpleTab>")
            else:
                tab_open = False
            continue
        if stripped.startswith("<Youtube"):
            if not ALLOWED_JSX.match(stripped):
                errors.append(f"{path}:{idx}: malformed <Youtube id=\"...\" /> embed")
            continue

        # Check images
        for img_url in MD_IMAGE.findall(line):
            url = img_url.strip()
            if not url.startswith(("http://", "https://")):
                errors.append(f"{path}:{idx}: relative image path '{url}' (must upload via Builder Center editor)")
            elif not url.startswith("https://prod-assets.cosmic.aws.dev/"):
                msg = (
                    f"{path}:{idx}: external image URL '{url}' will fail Builder Center save "
                    f"(HTTP 422 INVALID_ASSET_DOMAIN) — upload via editor before saving"
                )
                if allow_external_images:
                    warnings.append(msg)
                else:
                    errors.append(msg)

        # Check links
        for link_url in MD_LINK.findall(line):
            url = link_url.strip()
            if not url.startswith(("http://", "https://", "#")):
                errors.append(f"{path}:{idx}: relative link '{url}' will 404 on Builder Center (use full https:// URL)")

        # Check table separator style
        if TABLE_COLON_DIV.match(stripped) and ":" in stripped:
            warnings.append(f"{path}:{idx}: table divider uses ':' alignment; plain '| - | - |' matches Builder Center cheatsheet")

        no_code = strip_inline_code(line)
        # Remove leading blockquote markers before checking '>'
        no_quote = re.sub(r"^\s*>+\s?", "", no_code)
        if "<" in no_quote or ">" in no_quote:
            errors.append(f"{path}:{idx}: unescaped '<' or '>' outside backticks (MDX parse risk): {stripped[:90]}")
        if "{" in no_quote or "}" in no_quote:
            errors.append(f"{path}:{idx}: unescaped '{{' or '}}' outside backticks (MDX parse risk): {stripped[:90]}")
        if no_code.count("~") >= 2 and "~~" not in no_code:
            errors.append(f"{path}:{idx}: 2+ single '~' on one line (GFM single-tilde strikethrough hazard; use '≈'): {stripped[:90]}")

    if in_code:
        errors.append(f"{path}: unclosed fenced code block")
    if tabs_depth != 0 or tab_open:
        errors.append(f"{path}: unbalanced <SimpleTabs> / <SimpleTab> tags")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Markdown files for AWS Builder Center.")
    parser.add_argument("files", nargs="+", type=Path, help="Markdown file(s) to check")
    parser.add_argument("--forbid-regex", default="", help="Optional case-insensitive regex for private domains/PII")
    parser.add_argument(
        "--allow-external-images",
        action="store_true",
        help="Downgrade non-Builder-Center HTTPS image URLs (e.g. GitHub raw URLs in repo drafts) from ERROR to WARN",
    )
    args = parser.parse_args()

    forbid_re = re.compile(args.forbid_regex, re.IGNORECASE) if args.forbid_regex else None
    all_errors: list[str] = []
    all_warnings: list[str] = []

    for path in args.files:
        if not path.is_file():
            all_errors.append(f"{path}: file not found")
            continue
        errs, warns = lint_file(path, forbid_re, args.allow_external_images)
        all_errors.extend(errs)
        all_warnings.extend(warns)

    for w in all_warnings:
        print(f"WARN  {w}")
    for e in all_errors:
        print(f"ERROR {e}")

    if all_errors:
        print(f"\nFAIL: {len(all_errors)} error(s), {len(all_warnings)} warning(s)")
        return 1
    print(f"\nPASS: 0 errors, {len(all_warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
