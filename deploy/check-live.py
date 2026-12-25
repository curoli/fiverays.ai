#!/usr/bin/env python3
"""Compare critical public HTTPS responses to a staged static tree."""
from pathlib import Path
import subprocess
import sys
import time

LANGUAGES = "ar bn de en es fr hi id ja pt ru tr ur zh".split()
DOMAIN = "https://fiverays.ai"


def check(site, loopback=False):
    base = ["/usr/bin/curl", "--silent", "--show-error", "--proto", "=https", "--noproxy", "*"]
    deadline = time.monotonic() + (55 if loopback else 150)
    if loopback:
        base += ["--resolve", "fiverays.ai:443:127.0.0.1"]
    def request(args, text=False):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("HTTPS verification deadline exceeded")
        limit = min(5, remaining)
        return subprocess.check_output(base + ["--max-time", str(limit)] + args, timeout=limit + 0.25, text=text)

    def get(rel):
        response = request(["--fail", "--write-out", "\n%{http_code}", DOMAIN + "/" + rel])
        body, code = response.rsplit(b"\n", 1)
        if code != b"200":
            raise ValueError(f"not HTTP 200: /{rel}")
        return body

    for lang in LANGUAGES:
        for query in ("", "?deployment-check=1"):
            old = f"/{lang}/projects/sanqi.html{query}"
            new = f"{DOMAIN}/{lang}/projects/xieqi.html{query}"
            actual = request(["--output", "/dev/null", "--write-out", "%{http_code} %{redirect_url}", DOMAIN + old], text=True)
            if actual != f"301 {new}":
                raise ValueError(f"incorrect redirect: {old}")
        for rel in (f"{lang}/projects/xieqi.html", f"{lang}/privacy/offline-apps.html"):
            actual = get(rel)
            if actual != (site / rel).read_bytes():
                raise ValueError(f"unexpected served content: /{rel}")
    for rel in ("assets/five-rays-ai-logo.svg", "assets/sanqi/app-icon.svg", "assets/xieqi/en/02-example-move.jpg"):
        actual = get(rel)
        if actual != (site / rel).read_bytes():
            raise ValueError(f"unexpected served asset: /{rel}")
    print("Verified live HTTPS content, 28 one-hop redirect checks and representative assets.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
