#!/usr/bin/env bash
# usage: ./publish.sh <file.html> <slug>
#   copies the file to <slug>/index.html (adding the "wst17" back-link), commits, pushes
set -euo pipefail
f="$1"; slug="$2"
dir="$(cd "$(dirname "$0")" && pwd)"
[ -f "$f" ] || { echo "no such file: $f"; exit 1; }
[[ "$slug" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "slug must be lowercase kebab (a-z 0-9 -)"; exit 1; }
mkdir -p "$dir/$slug"
python3 - "$f" "$dir/$slug/index.html" "$dir/_backlink.html" <<'PY'
import sys, pathlib
src, dst, back = (pathlib.Path(a) for a in sys.argv[1:4])
t = src.read_text(encoding='utf-8', errors='surrogateescape')
if 'wst17-back' not in t:
    i = t.rfind('</body>')
    i = len(t) if i < 0 else i
    t = t[:i] + back.read_text(encoding='utf-8') + t[i:]
dst.write_text(t, encoding='utf-8', errors='surrogateescape')
print('wrote', dst)
PY
python3 "$dir/tools/add_noindex.py"
python3 "$dir/tools/add_visit_counter.py" "$dir/$slug/index.html"
cd "$dir"
git add -A
git commit -m "publish: $slug" || true
git push
echo "→ https://wst17.com/$slug/  (live in ~1 min)"
echo "  now add the PROJECTS entry + HOTSPOT in index.html (open /?edit to read coords)"
