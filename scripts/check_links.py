#!/usr/bin/env python3
"""Verify that every internal link in the built site resolves to a real file.

Catches the most common way a "just commit and push" workflow embarrasses you:
a typo in a link, or a renamed slug, silently producing a 404 on the live site.

Deliberately dependency-free so it runs anywhere Python 3 exists, and only
checks *internal* links - external ones break for reasons outside your control
and would make the build flaky.

Usage: python3 scripts/check_links.py public
"""

import html
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

LINK_RE = re.compile(
    rb"""(?:href|src)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE
)


def site_links(page: Path):
    """Yield every href/src value found in an HTML file."""
    for match in LINK_RE.finditer(page.read_bytes()):
        raw = next(g for g in match.groups() if g is not None)
        yield html.unescape(raw.decode("utf-8", "replace")).strip()


def is_internal(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme or parsed.netloc:
        return False  # http(s), mailto, tel, protocol-relative
    return bool(parsed.path)  # bare "#anchor" has nothing to resolve


def resolve(root: Path, base_path: str, page: Path, url: str) -> Path:
    """Map a URL onto the file it should have produced."""
    path = unquote(urlparse(url).path)
    if path.startswith("/"):
        # Absolute URLs include the baseURL subpath (e.g. /personal-website/),
        # which is not part of the output directory structure.
        if base_path and path.startswith(base_path):
            path = path[len(base_path) :]
        target = root / path.lstrip("/")
    else:
        target = page.parent / path
    return target


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory - run the build first")
        return 2

    # Infer the baseURL subpath from a link the generator produced itself.
    base_path = ""
    index = root / "index.html"
    if index.is_file():
        for link in site_links(index):
            m = re.match(r"(/[^/]+/)(?:css|projects|cv)/", link)
            if m:
                base_path = m.group(1)
                break

    failures = []
    pages = sorted(root.rglob("*.html"))
    checked = 0

    for page in pages:
        for url in site_links(page):
            if not is_internal(url):
                continue
            checked += 1
            target = resolve(root, base_path, page, url)
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                failures.append((page.relative_to(root), url))

    for page, url in failures:
        print(f"BROKEN  {page} -> {url}")

    print(
        f"checked {checked} internal links across {len(pages)} pages"
        f" (base path {base_path or '/'}): "
        f"{len(failures)} broken"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
