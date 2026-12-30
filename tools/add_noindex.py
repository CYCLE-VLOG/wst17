#!/usr/bin/env python3
"""Idempotent: add <meta name="robots" content="noindex, nofollow"> to every
HTML page in the repo that has a <head> and lacks a robots meta tag.

Run after adding pages, or it runs automatically from publish.sh and
tools/publish_heaton.py. Fragments (no <head>) are skipped.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
META = '<meta name="robots" content="noindex, nofollow">'


def inject(text: str) -> str:
    if re.search(r'<meta[^>]+name=["\']robots["\']', text, re.I):
        return text
    m = re.search(r'<meta[^>]+charset=[^>]*>', text, re.I)
    if m is None:
        m = re.search(r'<head[^>]*>', text, re.I)
    if m is None:
        return text  # fragment / not a full page
    return text[: m.end()] + "\n" + META + text[m.end() :]


def main() -> None:
    changed = 0
    for p in sorted(ROOT.rglob("*.html")):
        if ".git" in p.parts:
            continue
        t = p.read_text(encoding="utf-8", errors="surrogateescape")
        new = inject(t)
        if new != t:
            p.write_text(new, encoding="utf-8", errors="surrogateescape")
            changed += 1
            print("noindex +", p.relative_to(ROOT))
    print(f"{changed} page(s) updated")


if __name__ == "__main__":
    main()
