# wst17.com

Static site on GitHub Pages — repo `CYCLE-VLOG/wst17`, custom domain `wst17.com`.

```
index.html          landing page: split-flap board — one ROW per page, click a row to open it
<slug>/index.html   one page per project (publish script adds the "← wst17" back-link)
CNAME               wst17.com — never delete
publish.sh          copy -> slug/index.html, commit, push
_backlink.html      snippet injected into published pages
tools/edit_label.py (archive) label-replace tool from the retired scene-video landing page
```

## Landing page — the split-flap board (v2, by Neon)

"WELCOME TRAVELERS" Solari board, 2 columns × 5 rows. Two config arrays at the top of `<script>`:

```js
const PAGES = [
  { label: 'RECIPES',          slug: 'recipes' },      // col 0 — real links; blank rows pad to 5
  { label: 'SANTA CRUZ 1931',  slug: 'santa-cruz' }
];
const FILLER_ROWS = ['PLATFORM 9 3/4', 'DELAYED FOREVER', 'NO WIFI EXPRESS', 'CHECK YOUR BAGS', 'MIND THE GAP'];  // col 1 — decorative, not links
```

- `label` ≤ 16 chars uppercase; rows are 16 flap cells; `slug` → `slug/`. Filler rows are plain `<div>`s.
- Layout: 2 `max-content` columns >780px, 1 column on narrow screens. Master unit `--cw`
  (clamp 14–24px; 4.05vw under 780px) sizes cells, gaps, housing padding, tray text.
- Latin squares: `/` is in `CHARS`; `FILLER_ROWS` can use digits, `/`, `-`, `.`, `:`, `'`.
- Animation: single rAF scheduler (`MAX_CONCURRENT_FLIPS = 24`, `STEP_MS = 104`, `FLIP_ANIM_MS = 158`);
  wave flip-in on load; hover/focus re-scramble (280ms throttle); `Re-Flip` button replays the wave;
  `Sound: ON/OFF` toggle (Web Audio tick, unlocks on first pointer/key).
- `prefers-reduced-motion` → letters paint directly, sound muted.
- Header sub-bar shows live clock + page count; rows have `aria-label` = label, hover = pink glow + →.
- Known: if the tab is backgrounded the rAF loop pauses and the wave freezes mid-scramble (resumes on focus).
- The `split-flap/` folder (the Split-Flap Train Information Board page) is no longer linked from the
  board — row removed 2026-12-17 because the home page is itself a flap board. Page still exists at `/split-flap/`.

## Publish a page

```bash
./publish.sh ~/Desktop/thing.html thing          # -> https://wst17.com/thing/
```

Copies the file to `thing/index.html`, injects the back-link, commits and pushes.
Pages builds in ~1 minute.

## Recipes page (`recipes/`)

Static **read-only snapshot** of the MBP recipes app (`~/recipes-app`, FastAPI on 127.0.0.1:8920,
launchd `com.mythos.recipes`, SQLite `recipes.db`). Regenerate any time with:

```bash
/usr/bin/python3 tools/export_recipes.py
```

It pulls `/api/recipes` + `static/index.html` from the MBP over ssh, downsizes the 20 cover images
to ≤1200px JPEG (24 MB → 3.9 MB) into `recipes/media/`, inlines the JSON as `window.__RECIPES__`
and shims `window.fetch` so the app's `api/recipes` calls are answered locally (reads work,
search/tag filter work, POST/PUT/DELETE/import return 403 "read-only snapshot"), hides the
Import/Edit/Delete UI and injects the back-link. Re-run after adding recipes on the MBP.

## Archived: scene-video landing page

The full-bleed scene video landing page (text removed, "You" → "Sit down and enjoy the fire")
was dropped 2026-12-17. Files archived outside the repo at
`~/wst17-archive/scene-landing/` (`index.html` + `assets/scene.mp4` + `assets/poster.jpg`).
Video recipe: delogo the headline (`delogo=x=112:y=104:w=689:h=147` at 1472x736), run
`tools/edit_label.py` with `/usr/bin/python3` for the label, then 1280x640 palindrome loop,
h264 crf 26, faststart, no audio.

## Site facts

- DNS: nameservers are Google Cloud DNS (`ns-cloud-c*.googledomains.com`); registrar is Squarespace.
  apex A -> 185.199.108-111.153, www CNAME -> cycle-vlog.github.io.
- HTTPS must be enabled in repo Settings -> Pages (Enforce HTTPS) — cert must cover wst17.com.
- `ecovoltz.com` is a live Vercel app — do not host scratch pages there.

## Mars page (`mars/`) — GOING TO MARS

Board row `GOING TO MARS` -> `/mars/`. A Solari-styled departure card: Mars local time (UTC + one-way
light time), Earth-Mars distance, light time, closing speed and Hohmann transit, with a live countdown
to the next low-energy departure window. Numbers are a snapshot from JPL Horizons (17 Dec 2026:
range 1.0383 AU, range-rate -0.00858 AU/day) and NASA's Earth-Mars opportunity table (lowest-energy
departure 2 Dec 2028, arrive 16 Oct 2029). Refresh the constants in the page when they drift.

## AI 2027 page (`ai-2027/`)

Board row `AI 2027` -> `/ai-2027/`. Plays *The Last Boring Slide* — source file on the MBP at
`~/Movies/The_Last_Boring_Slide.mp4` (1920x1080, h264/aac, 8:12, 396 MB). GitHub rejects >100 MB
files, so `the-last-boring-slide.mp4` is a 720p transcode (crf 30, aac 96k, faststart, 58 MB) and
`poster.jpg` is a frame at 0:30. Rebuild:
`ffmpeg -i The_Last_Boring_Slide.mp4 -vf scale=-2:720 -c:v libx264 -crf 30 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart the-last-boring-slide.mp4`

## Singularity page (`singularity/`)

Board row `SINGULARITY` -> `/singularity/`. Source: MBP `~/Movies/Singularity.mp4` (1280x720, 7:07,
112 MB — over GitHub's 100 MB file cap), transcoded to crf 32 / aac 96k / faststart = 78 MB
(`singularity.mp4`); `poster.jpg` is a frame at 2:00. Same autoplay + muted-fallback player as `ai-2027/`.

## Heaton Family Archive page (`heaton/`)

Board row `HEATON FAMILY` -> `/heaton/`. Full mirror of `~/HeatonFamilyResearch/landing`
(index.html lineage + Export menu, story.html including *The Heatons* 8:21 narrated film,
explorer.html, genealib-tree.html, family-book.pdf, family-wallchart.pdf, family.ged).
To update after rebuilding locally:

```bash
python3 tools/publish_heaton.py        # syncs + injects the wst17 back-link, checks 100 MB file cap
git add -A && git commit -m "publish: heaton" && git push
```

The three films live in `heaton/assets/video/`: `the-heatons.mp4` (8:21, 47 MB, narrated full story),
`heaton-high-farm.mp4` (5:46, 50 MB) and `reed-black-white-red.mp4` (4:52, 80 MB), each with
`.vtt` English captions and a `-poster.jpg`. All were transcoded from the 103/171/106 MB originals
in `handoffs/` because GitHub rejects files over 100 MB.
Visits are counted **per page** in the `heaton-family-archive` Abacus namespace: keys `index`, `explorer`,
`story`, `genealib-tree`, `documents` (the old shared `visits` key, 446, is retired/frozen). See Visit counter below.

## My Spine page (`my-spine/`)

Board row `MY SPINE` (right column, replaced `MIND THE GAP`) -> `/my-spine/`. Source:
`~/Downloads/ACDF C4 to T1_ interactive 3D spine model.html` — self-contained Three.js r128 (cdnjs)
interactive cervical spine model, published via `./publish.sh`. `FILLER_ROWS` entries may now be
objects `{ label, slug }` to make a filler-column row a real link.

## Santa Cruz page (`santa-cruz/`)

Board row `SANTA CRUZ` -> `/santa-cruz/`. The page is `santa-cruz/index.html`
with 62 external `img/*.webp` files (no inline images). Nine straight-down
aerials (1940, 1952, 1968, 1974, 1987, 1993, 2005, 2024, 2025) sit under the
wiper; 2025 is from the County of Santa Cruz and includes tiled high-zoom
imagery; 1906 kite photo opens full-screen in a dialog (`#1906` deep link),
1919 airplane photo links to UC Santa Cruz Library. Replaced the earlier
1931-vs-today page on 2026-12-27, then updated 2026-12-27 with the 2025
photo (previous versions archived at `~/wst17-archive/santa-cruz-1931/` and
`~/wst17-archive/santa-cruz-1940-2024/`). Root alias
`/santa-cruz-then-and-now.html` is now a tiny forwarding page to
`/santa-cruz/` (preserving `#1906`), with a normal link fallback.

## Visit counter (per page)

Every page has its own Abacus counter — `GET https://abacus.jasoncameron.dev/hit/<ns>/<key>`
increments by 1 and returns `{ "value": N }`. Abacus is integer-only: no IPs, no history.
(the two pre-split shared keys are frozen: `wst17-home/visits` 125 = home only, 2027-01-02;
`heaton-family-archive/visits` 446 = all Heaton pages before the split.)

Namespace `wst17-home`, key per page:

| page | key |
|---|---|
| `/` (split-flap board) | `visits` |
| `/santa-cruz/` | `santa-cruz` |
| `/recipes/` | `recipes` |
| `/mars/` | `mars` |
| `/singularity/` | `singularity` |
| `/ai-2027/` | `ai-2027` |
| `/my-spine/` | `my-spine` |
| `/split-flap/` | `split-flap` |

Heaton archive (`heaton/`) uses namespace `heaton-family-archive`: `index`, `explorer`,
`story`, `genealib-tree`, `documents`.

Home and the three original Heaton pages print the number in their own footer span.
All other pages get a faint fixed pill bottom-right, injected by
`tools/add_visit_counter.py` (idempotent; key derived from the page path; skips
fragments, `media/` files and redirect stubs). Both `publish.sh` and
`tools/publish_heaton.py` run it, so new pages are counted automatically.
Heaton source generators (`build_landing.py`, `build_stories.py`, `build_genealib.py`
in `~/HeatonFamilyResearch/landing/tools/`) carry the same per-page keys.

All counts without incrementing:

```bash
for k in visits santa-cruz recipes mars singularity ai-2027 my-spine split-flap; do
  printf '%-12s ' "$k"; curl -s https://abacus.jasoncameron.dev/get/wst17-home/$k; echo
done
for k in index explorer story genealib-tree documents; do
  printf 'heaton/%-13s ' "$k"; curl -s https://abacus.jasoncameron.dev/get/heaton-family-archive/$k; echo
done
```
