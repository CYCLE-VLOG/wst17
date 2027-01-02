#!/usr/bin/env python3
"""Idempotent: give each page its own Abacus visit counter (per-page keys).

Usage:
  python3 tools/add_visit_counter.py [file.html ...]   # default: every page in the repo
  python3 tools/add_visit_counter.py                  # scan + inject

Key rule (namespace wst17-home; pages under heaton/ live in heaton-family-archive):
  index.html                   -> wst17-home/visits        (existing home key, kept)
  <slug>/index.html            -> wst17-home/<slug>
  <slug>.html at the repo root -> wst17-home/<slug>
  heaton/index.html            -> heaton-family-archive/index
  heaton/<name>.html           -> heaton-family-archive/<name>
  heaton/<dir>/index.html      -> heaton-family-archive/<dir>

Pages that already call abacus (home + the three Heaton footer counters) are
left alone — their keys are set in the page itself. The pill is the same shape
and palette as the wst17 back-link, bottom-right, faint, pointer-events none.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = 'wst17-visits'

SNIPPET = """<!-- wst17 visit counter (per-page Abacus key: __NS__/__KEY__) -->
<style>#wst17-visits{position:fixed;right:14px;bottom:14px;z-index:2147483646;display:inline-flex;align-items:center;padding:5px 10px 5px 9px;border-radius:999px;background:rgba(12,10,8,.62);border:1px solid rgba(255,190,110,.22);color:#f3d9a8;font:500 11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.04em;opacity:.5;pointer-events:none;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}#wst17-visits[hidden]{display:none}</style>
<span id="wst17-visits" hidden></span>
<script>
(function(){
  var el=document.getElementById('wst17-visits');
  if(!el||!window.fetch)return;
  fetch('https://abacus.jasoncameron.dev/hit/__NS__/__KEY__',{cache:'no-store',referrerPolicy:'no-referrer'})
    .then(function(r){return r.json();})
    .then(function(d){var n=d&&d.value;if(typeof n==='number'){el.textContent=n.toLocaleString('en-US')+(n===1?' visit':' visits');el.hidden=false;}})
    .catch(function(){});
})();
</script>
"""


def page_key(rel: pathlib.Path):
    parts = list(rel.parts)
    ns = 'wst17-home'
    if parts[0] == 'heaton':
        ns = 'heaton-family-archive'
        parts = parts[1:]
    if parts[-1] == 'index.html':
        parts = parts[:-1]
        if not parts:
            return ns, ('visits' if ns == 'wst17-home' else 'index')
    else:
        parts[-1] = parts[-1][:-5]
    return ns, '-'.join(parts)


def inject(text: str, ns: str, key: str) -> str:
    if 'abacus.jasoncameron.dev' in text or MARK in text:
        return text
    i = text.rfind('</body>')
    if i < 0:
        return text
    snippet = SNIPPET.replace('__NS__', ns).replace('__KEY__', key)
    return text[:i] + snippet + text[i:]


def main() -> None:
    if len(sys.argv) > 1:
        files = [pathlib.Path(a).resolve() for a in sys.argv[1:]]
    else:
        files = [p for p in sorted(ROOT.rglob('*.html'))
                 if '.git' not in p.parts and 'tools' not in p.parts]
    changed = 0
    for p in files:
        try:
            rel = p.relative_to(ROOT)
        except ValueError:
            print('skip (outside repo):', p)
            continue
        ns, key = page_key(rel)
        t = p.read_text(encoding='utf-8', errors='surrogateescape')
        # never count embedded fragments, redirect stubs, or non-pages
        if 'media' in rel.parts or '<body' not in t.lower() or 'location.replace(' in t:
            continue
        new = inject(t, ns, key)
        if new != t:
            p.write_text(new, encoding='utf-8', errors='surrogateescape')
            changed += 1
            print(f'counter + {rel}  ({ns}/{key})')
    print(f'{changed} page(s) updated')


if __name__ == '__main__':
    main()
