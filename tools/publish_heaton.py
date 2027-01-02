#!/usr/bin/env python3
"""Sync the local Heaton Family Archive site into wst17.com/heaton/.

Usage (from CYCLE-VLOG/wst17 clone root): python3 tools/publish_heaton.py [source-landing]

Copies publishable files (excluding build tools, local server, skeleton and dotfiles),
injects the wst17 back-link into top-level HTML pages, then prints a size report.
Commit and push afterwards; GitHub Pages publishes in ~1 minute.
"""
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SRC = pathlib.Path('/Users/mythosheaton/HeatonFamilyResearch/landing')
EXCLUDE_TOP = {'tools', '__pycache__', '.git', '.gitignore', 'suggest_server.py', 'index.skeleton.html'}
GITHUB_FILE_LIMIT = 100 * 1000 * 1000  # hard per-file cap on GitHub


def main():
    src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SRC).resolve()
    dst = ROOT / 'heaton'
    if not src.is_dir():
        raise SystemExit(f'source not found: {src}')
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    backlink = (ROOT / '_backlink.html').read_text(encoding='utf-8')
    total = 0
    big = []
    for p in sorted(src.rglob('*')):
        rel = p.relative_to(src)
        if rel.parts[0] in EXCLUDE_TOP or any(part.startswith('.') for part in rel.parts):
            continue
        if p.is_dir():
            continue
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix.lower() == '.html':
            text = p.read_text(encoding='utf-8', errors='surrogateescape')
            if 'wst17-back' not in text:
                i = text.rfind('</body>')
                i = len(text) if i < 0 else i
                text = text[:i] + backlink + text[i:]
            out.write_text(text, encoding='utf-8', errors='surrogateescape')
        else:
            shutil.copy2(p, out)
        size = out.stat().st_size
        total += size
        if size > GITHUB_FILE_LIMIT:
            big.append((str(rel), size))
    print(f'synced {src} -> {dst} ({total / 1e6:.1f} MB)')
    # keep every published page out of search indexes
    import subprocess
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'add_noindex.py')], check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'add_visit_counter.py')], check=True)
    if big:
        raise SystemExit('FILES OVER GITHUB 100 MB LIMIT: ' + ', '.join(f'{n} ({s/1e6:.1f} MB)' for n, s in big))


if __name__ == '__main__':
    main()
