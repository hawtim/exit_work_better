#!/usr/bin/env python3
"""Validate the generated navigation, search index and links without network access."""

import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent / "dist"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.headings = set()
        self.links = []
        self.title_count = 0
        self.path = path.relative_to(ROOT)
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.title_count += 1
        ident = attrs.get("id")
        if ident:
            if ident in self.ids:
                raise ValueError(f"{self.path}: duplicate id {ident}")
            self.ids.add(ident)
            if tag in ("h2", "h3"):
                self.headings.add(ident)
        for key in ("href", "src", "data-root"):
            if attrs.get(key):
                self.links.append(attrs[key])


def check():
    pages = {path: Page(path) for path in ROOT.rglob("*.html")}
    errors = []
    checked = 0
    if not (ROOT / ".nojekyll").is_file():
        errors.append("missing .nojekyll")
    home = pages[ROOT / "index.html"]
    catalog = {urlsplit(link).path for link in home.links}
    entries = json.loads((ROOT / "search.json").read_text(encoding="utf-8"))
    indexed = {item["url"] for item in entries}
    if len(indexed) != len(entries):
        errors.append("duplicate search URLs")

    for path, page in pages.items():
        if page.title_count != 1:
            errors.append(f"{page.path}: expected one h1")
        if page.path.as_posix() not in (
            "index.html",
            "404.html",
            "privacy.html",
            "support.html",
        ):
            dest = page.path.as_posix()
            if dest not in catalog:
                errors.append(f"{dest}: not linked from homepage")
            expected = {dest} | {f"{dest}#{ident}" for ident in page.headings}
            for missing in sorted(expected - indexed):
                errors.append(f"not indexed: {missing}")
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            if url.path.startswith("/"):
                errors.append(f"{page.path}: absolute path {link}")
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if target.is_dir():
                target = target / "index.html"
            checked += 1
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append(f"{page.path}: missing {link}")
            elif (
                url.fragment
                and target in pages
                and unquote(url.fragment) not in pages[target].ids
            ):
                errors.append(f"{page.path}: missing fragment {link}")

    for link in indexed:
        url = urlsplit(link)
        path = (ROOT / unquote(url.path)).resolve()
        if path not in pages or (
            url.fragment and unquote(url.fragment) not in pages[path].ids
        ):
            errors.append("search: " + link)
    if errors:
        raise SystemExit("\n".join(errors))
    print(
        f"Checked {len(pages)} pages, {checked} internal links and {len(entries)} search entries."
    )


if __name__ == "__main__":
    check()
