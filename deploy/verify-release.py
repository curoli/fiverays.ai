#!/usr/bin/env python3
"""Fail closed if a localized Xieqi page or a built route is missing."""
import json
from pathlib import Path
import sys
from urllib.parse import unquote

LANGUAGES = "ar bn de en es fr hi id ja pt ru tr ur zh".split()


def verify(site, manifest):
    if manifest.get("schema") != 1:
        raise ValueError("unsupported route manifest schema")
    routes = manifest["routes"]
    for language in LANGUAGES:
        prefix = f"/{language}"
        xieqi = f"{prefix}/projects/xieqi.html"
        privacy = f"{prefix}/privacy/offline-apps.html"
        sanqi = f"{prefix}/projects/sanqi.html"
        for path in (xieqi, privacy):
            if routes.get(path, {}).get("kind") != "page":
                raise ValueError(f"missing real localized page: {path}")
        if routes.get(sanqi) != {"kind": "redirect", "to": xieqi}:
            raise ValueError(f"missing same-language redirect: {sanqi}")
    if not site.is_dir() or site.is_symlink():
        raise ValueError("missing real static website directory")
    for path in site.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"non-static file: {path}")
    for url, route in routes.items():
        if route["kind"] == "redirect":
            continue
        if route["kind"] not in ("page", "asset"):
            raise ValueError(f"unexpected route type: {url}")
        decoded = unquote(url)
        if not decoded.startswith("/") or "//" in decoded or any(part in (".", "..") for part in decoded.split("/")):
            raise ValueError(f"unsafe route path: {url}")
        path = site / decoded[1:]
        if decoded.endswith("/"):
            path /= "index.html"
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"absent/empty generated file: {url}")
    print(f"Verified {len(routes)} routes and all {len(LANGUAGES)} localized Xieqi pages, privacy pages and legacy redirects.")


if __name__ == "__main__":
    try:
        verify(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"Invalid static release: {exc}")
