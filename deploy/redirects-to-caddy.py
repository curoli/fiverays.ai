#!/usr/bin/env python3
"""Convert a Ryllis route manifest on stdin to a site-scoped Caddy include."""
import json
import re
import sys

# Keep the matcher literal, not a Caddy placeholder, wildcard or token.
PATH = re.compile(r"/(?:[A-Za-z0-9._~/-]|%[0-9A-F]{2})*")


def safe_path(value):
    return (
        isinstance(value, str)
        and PATH.fullmatch(value)
        and "//" not in value
        and not any(part in (".", "..") for part in value.split("/"))
    )


def main():
    manifest = json.load(sys.stdin)
    if manifest.get("schema") != 1:
        raise ValueError("expected Ryllis route manifest schema 1")
    routes = manifest["routes"]
    lines = []
    for source, route in sorted(routes.items()):
        if route["kind"] != "redirect":
            continue
        target = route["to"]
        if not (safe_path(source) and safe_path(target)):
            raise ValueError(f"unsupported redirect path: {source!r} → {target!r}")
        if routes.get(target, {}).get("kind") != "page":
            raise ValueError(f"redirect target is not a real page: {target!r}")
        lines.append(f'redir "{source}" "{target}{{orig_?query}}" 301')
    print("# Generated from Ryllis routes; do not edit.")
    if lines:
        print("\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError) as error:
        sys.exit(f"Cannot generate Caddy redirects: {error}")
