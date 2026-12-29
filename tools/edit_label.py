#!/usr/bin/env python3
"""Replace the burned-in 'You' nameplate with 'Sit down and enjoy the fire' in the scene video."""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

V = "/Users/johnsmacbook/.hermes/cache/documents/native-inputs/352936dc8c07eed6d03ac60c7a6a5164e35f6b07471b6c9edc5a3b893d031c3f/dashboard_20261217_060635_40e30512_Screen_Recording_2026-11-26_at_7.41.36_AM.mov"
W, H, FPS = 1280, 640, 30
NEW_TEXT = "Sit down and enjoy the fire"
FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
OUT_RAW = "/Users/johnsmacbook/.hermes/cache/scratch/hub/edited_1280.raw"
DEBUG = "/Users/johnsmacbook/.hermes/cache/scratch/hub/debug_%03d.png"

dec = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-i", V, "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos",
     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

def read_frame():
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        return None
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()

first = read_frame()
gray0 = cv2.cvtColor(first, cv2.COLOR_RGB2GRAY)

# --- locate the 'You' label in the first frame: bright pixels in region x 1050-1200, y 260-330
roi = gray0[255:340, 1040:1220]
ys, xs = np.nonzero(roi > 150)
x0, x1 = 1040 + xs.min(), 1040 + xs.max()
y0, y1 = 255 + ys.min(), 255 + ys.max()
print("label bbox frame0 (1280 space):", x0, x1, y0, y1, "size", x1 - x0 + 1, y1 - y0 + 1)
M = 7  # margin for template
tx0, tx1, ty0, ty1 = x0 - M, x1 + M, y0 - M, y1 + M
tpl = gray0[ty0:ty1, tx0:tx1].copy()
th, tw = tpl.shape[:2]
tpl_center = (tx0 + tw / 2.0, ty0 + th / 2.0)

# glyph mask from the template frame (include the soft edge of the letters)
tmask = (tpl > 95).astype(np.uint8) * 255
tmask = cv2.dilate(tmask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
print("mask px:", int((tmask > 0).sum()))

# --- sample the label colour (bright glyph core)
grayfull = gray0[ty0:ty1, tx0:tx1]
core = first[ty0:ty1, tx0:tx1][grayfull > 215]
label_color = tuple(int(v) for v in np.median(core, axis=0))
print("label core colour:", label_color, "n", len(core))

# --- font sized so that 'You' matches the original cap height
target_h = y1 - y0 + 1
best = None
for size in range(16, 56):
    f = ImageFont.truetype(FONT_PATH, size)
    bb = f.getbbox("You")
    h = bb[3] - bb[1]
    if best is None or abs(h - target_h) < best[0]:
        best = (abs(h - target_h), size, bb)
font_size = best[1]
font = ImageFont.truetype(FONT_PATH, font_size)
print("font size:", font_size, "bbox(You):", font.getbbox("You"), "target h", target_h)
bb_new = font.getbbox(NEW_TEXT)
new_w, new_h = bb_new[2] - bb_new[0], bb_new[3] - bb_new[1]
print("new text bbox:", bb_new, "size", new_w, new_h)

# --- track + edit
pos = (tx0, ty0)  # template top-left
frames_out = open(OUT_RAW, "wb")
log = []
n = 0
while True:
    fr = first if n == 0 else read_frame()
    if fr is None:
        break
    g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY)
    px, py = pos
    R = 110
    sx0 = max(0, px - R); sy0 = max(0, py - R)
    sx1 = min(W, px + R + tw); sy1 = min(H, py + R + th)
    win = g[sy0:sy1, sx0:sx1]
    if win.shape[0] >= th and win.shape[1] >= tw:
        res = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, mloc = cv2.minMaxLoc(res)
        nx, ny = sx0 + mloc[0], sy0 + mloc[1]
    else:
        mx = -1
    if mx < 0.55:  # fall back to a full-frame search
        res = cv2.matchTemplate(g, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, mloc = cv2.minMaxLoc(res)
        nx, ny = mloc
    pos = (nx, ny)

    # erase the old label with inpainting
    mask = np.zeros((H, W), np.uint8)
    mask[ny:ny + th, nx:nx + tw] = tmask
    fr = cv2.inpaint(fr, mask, 4, cv2.INPAINT_TELEA)

    # draw the new label centred on the old one, clamped inside the frame
    cx = tx0 + tw / 2.0 + (nx - tx0)
    cy = ty0 + th / 2.0 + (ny - ty0)
    dx = int(round(cx - new_w / 2.0 - bb_new[0]))
    dy = int(round(cy - new_h / 2.0 - bb_new[1]))
    dx = max(14, min(W - new_w - 14, dx))
    dy = max(10, min(H - new_h - 10, dy))

    img = Image.fromarray(fr)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # soft dark halo under the text for legibility, then the label itself
    d.text((dx, dy), NEW_TEXT, font=font, fill=(0, 0, 0, 120), stroke_width=3, stroke_fill=(0, 0, 0, 90))
    d.text((dx, dy), NEW_TEXT, font=font, fill=label_color + (255,))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    out = np.asarray(img)

    frames_out.write(out.tobytes())
    log.append((n, nx, ny, round(float(mx), 3)))
    if n % 60 == 0:
        Image.fromarray(out).save(DEBUG % n)
    n += 1

frames_out.close()
dec.wait()
print("frames processed:", n)
low = [l for l in log if l[3] < 0.7]
print("low-corr frames:", len(low), low[:15])
xs = np.array([l[1] for l in log]); ys = np.array([l[2] for l in log])
jumps = np.maximum(np.abs(np.diff(xs)), np.abs(np.diff(ys)))
print("max per-frame move:", int(jumps.max()), "at frame", int(jumps.argmax()), "median", int(np.median(jumps)))
print("x range", xs.min(), xs.max(), "y range", ys.min(), ys.max())
