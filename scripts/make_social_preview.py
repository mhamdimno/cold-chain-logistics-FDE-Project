"""Generate the Najm Cold Chain social-preview banner offline (no external API).

Produces a 1200x630 PNG at docs/images/social-preview.png and a JPG copy for the
portfolio site. Run:  python scripts/make_social_preview.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

project_root = Path(__file__).resolve().parents[1]
out_png = project_root / "docs" / "images" / "social-preview.png"
out_jpg = project_root / "docs" / "images" / "social-preview.jpg"
out_png.parent.mkdir(parents=True, exist_ok=True)

W, H = 1200, 630
NAVY = (11, 18, 32)
NAVY2 = (17, 28, 48)
CYAN = (56, 189, 248)
ICE = (148, 197, 226)
GREY = (159, 179, 200)
WHITE = (235, 244, 252)

img = Image.new("RGB", (W, H), NAVY)
d = ImageDraw.Draw(img)

# subtle diagonal band
d.polygon([(0, H), (W, H - 120), (W, H), (0, H)], fill=NAVY2)
d.polygon([(760, 0), (W, 0), (W, H), (600, H)], fill=(14, 23, 40))

# accent bar
d.rectangle([0, 0, 12, H], fill=CYAN)

FONT_DIRS = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size, bold=True):
    for p in FONT_DIRS:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


f_title = load_font(86)
f_sub = load_font(38, bold=True)
f_tag = load_font(28, bold=False)
f_small = load_font(22, bold=False)


def star(draw, cx, cy, r, fill, points=8):
    import math
    pts = []
    for i in range(points * 2):
        ang = math.pi / points * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill)


# logo star
star(d, 92, 96, 34, CYAN)

# title
d.text((80, 210), "Najm Cold Chain", font=f_title, fill=WHITE)
d.rectangle([80, 320, 360, 328], fill=CYAN)
d.text((80, 356), "Agentic Cold-Chain Operations Copilot", font=f_sub, fill=ICE)
d.text((80, 424), "Forward Deployed Engineering  ·  Saudi Arabia", font=f_tag, fill=CYAN)
d.text((80, 470), "Legacy SQL Server  ·  Qdrant  ·  LangGraph  ·  LLM agents", font=f_small, fill=GREY)

# right-side container / reefer silhouette
cx = 860
d.rectangle([cx, 250, cx + 250, 430], outline=ICE, width=3)          # trailer box
d.line([cx + 40, 250, cx + 40, 430], fill=ICE, width=2)
d.line([cx + 90, 250, cx + 90, 430], fill=ICE, width=2)
d.line([cx + 140, 250, cx + 140, 430], fill=ICE, width=2)
d.polygon([(cx + 250, 300), (cx + 320, 300), (cx + 320, 430), (cx + 250, 430)], outline=ICE, width=3)  # cab
d.ellipse([cx + 30, 410, cx + 80, 460], outline=ICE, width=3)
d.ellipse([cx + 270, 410, cx + 320, 460], outline=ICE, width=3)
# stacked containers
for i, col in enumerate([CYAN, (72, 120, 170), (100, 150, 200)]):
    d.rectangle([cx - 40 + i * 18, 120 + i * 26, cx + 60 + i * 18, 170 + i * 26], fill=col)

d.text((80, 560), "Portfolio case study  ·  synthetic data only", font=f_small, fill=GREY)

img.save(out_png)
img.convert("RGB").save(out_jpg, quality=90)
print(f"Wrote {out_png}")
print(f"Wrote {out_jpg}")
