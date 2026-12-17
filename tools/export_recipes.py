#!/usr/bin/env python3
"""Export the MBP recipes app (FastAPI @ 127.0.0.1:8920, launchd com.mythos.recipes) to a static
read-only snapshot at <site>/recipes/index.html + <site>/recipes/media/*.

Run:  /usr/bin/python3 tools/export_recipes.py        (from ~/wst17-site)

What it does:
  1. ssh MBP -> curl /api/recipes  (snapshot JSON, 20 recipes)  +  scp static/index.html
  2. rsync the referenced cover images + attachments
  3. sips: resize covers to max 1200px wide, re-encode JPEG q76 (3.9 MB instead of 24 MB)
  4. rewrite cover_image extensions to .jpg, inline the JSON as window.__RECIPES__,
     wrap window.fetch so the app's api/recipes calls are answered locally (reads only;
     POST/PUT/DELETE/import return 403 "read-only snapshot")
  5. hide the Import/Edit/Delete UI, inject the wst17 back-link, write recipes/index.html
"""
import json, pathlib, re, subprocess, tempfile, shutil

MBP = "mythosheaton@100.79.206.106"
APP = "~/recipes-app"
API = "http://127.0.0.1:8920/api/recipes"
SITE = pathlib.Path(__file__).resolve().parent.parent
OUT = SITE / "recipes"
MEDIA = OUT / "media"


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True, **kw).stdout


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="recipes-export-"))
    try:
        (tmp / "recipes.json").write_text(sh(f"ssh -o BatchMode=yes {MBP} 'curl -sS -m 30 {API}'"))
        sh(f"scp -q -o BatchMode=yes {MBP}:{APP}/static/index.html {tmp}/app_index.html")
        data = json.loads((tmp / "recipes.json").read_text())

        names = sorted({r[k].split("/")[-1] for r in data["recipes"] for k in ("cover_image", "attachment_url") if r.get(k)})
        (tmp / "files.txt").write_text("\n".join(names) + "\n")
        (tmp / "raw").mkdir()
        sh(f"rsync -a -e 'ssh -o BatchMode=yes' --files-from={tmp}/files.txt {MBP}:{APP}/media/ {tmp}/raw/")

        MEDIA.mkdir(parents=True, exist_ok=True)
        for f in sorted((tmp / "raw").iterdir()):
            if f.name.startswith("cover_"):
                sh(f'sips -Z 1200 -s format jpeg -s formatOptions 76 "{f}" --out "{MEDIA / (f.stem + ".jpg")}"')
            else:
                shutil.copy2(f, MEDIA / f.name)

        for r in data["recipes"]:
            if r.get("cover_image"):
                r["cover_image"] = re.sub(r"\.(png|jpe?g)$", ".jpg", r["cover_image"], flags=re.I)
            if r.get("attachment_url"):
                r["attachment_url"] = r["attachment_url"]
        missing = [r["cover_image"] for r in data["recipes"] if r.get("cover_image") and not (OUT / r["cover_image"]).exists()]
        assert not missing, f"missing covers: {missing}"

        html = (tmp / "app_index.html").read_text()
        snap = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
        shim = f'''<style>
  /* wst17 static snapshot — no editing UI */
  header .btn-primary, #detailView .detail-actions {{ display: none !important; }}
</style>
<script>
/* wst17 static snapshot of John's Kitchen ({len(data["recipes"])} recipes) — the app's API is answered from embedded data; writes are disabled. */
window.__RECIPES__ = {snap};
(function () {{
  const SNAP = window.__RECIPES__;
  const origFetch = window.fetch ? window.fetch.bind(window) : null;
  const resp = (obj, status) => Promise.resolve(new Response(JSON.stringify(obj), {{status: status || 200, headers: {{'Content-Type': 'application/json'}}}}));
  window.fetch = function (input, init) {{
    const url = typeof input === 'string' ? input : (input && input.url) || '';
    const method = ((init && init.method) || 'GET').toUpperCase();
    const m = url.match(/api\\/recipes(?:\\/([^?#]+))?(?:\\?([^#]*))?/);
    if (/api\\/import\\//.test(url) || (m && method !== 'GET')) {{
      return resp({{detail: "Read-only snapshot — edit recipes in the John's Kitchen app at home."}}, 403);
    }}
    if (m) {{
      const id = m[1] ? decodeURIComponent(m[1]) : null;
      if (id) {{
        const r = SNAP.recipes.find(x => x.id === id);
        return r ? resp(r) : resp({{detail: 'Recipe not found'}}, 404);
      }}
      const params = new URLSearchParams(m[2] || '');
      const q = (params.get('q') || '').toLowerCase().trim();
      const tag = (params.get('tag') || '').toLowerCase().trim();
      let items = SNAP.recipes;
      if (tag) items = items.filter(i => (i.tags || []).some(t => t.toLowerCase() === tag));
      if (q) items = items.filter(i =>
        (i.title || '').toLowerCase().includes(q) ||
        (i.description || '').toLowerCase().includes(q) ||
        (i.tags || []).some(t => t.toLowerCase().includes(q)) ||
        (i.ingredients || []).some(x => String(x).toLowerCase().includes(q)));
      return resp({{recipes: items, tags: SNAP.tags, total: items.length}});
    }}
    return origFetch ? origFetch(input, init) : Promise.reject(new Error('offline'));
  }};
}})();
</script>
'''
        marker = "<script>\nif (location.pathname"
        assert marker in html, "app index.html changed — update the injection marker"
        html = html.replace(marker, shim + marker, 1)
        back = (SITE / "_backlink.html").read_text()
        i = html.rfind("</body>")
        html = html[:i] + back + html[i:]
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "index.html").write_text(html, encoding="utf-8")
        print(f"wrote {OUT/'index.html'} ({(OUT/'index.html').stat().st_size} bytes), {len(list(MEDIA.iterdir()))} media files")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
