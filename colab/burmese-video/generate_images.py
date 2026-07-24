#!/usr/bin/env python3
"""
Generate 30 abstract images procedurally from Burmese prompts.
Style: Field.io generative art — monochromatic base + vibrant accents
No external model needed — runs entirely on Python + Pillow
"""
import os, json, math, random, colorsys
from PIL import Image, ImageDraw, ImageFont

OUT = "/Users/kaung/.openclaw-autoclaw/workspace/free-vps-rdp/colab/burmese-video/images"
os.makedirs(OUT, exist_ok=True)

with open("/Users/kaung/.openclaw-autoclaw/workspace/free-vps-rdp/colab/burmese-video/prompts.json") as f:
    prompts = json.load(f)

W, H = 1920, 1080
random.seed(42)  # reproducibility

def field_io_style(img, i):
    """Apply Field.io generative aesthetic: mathematical geometry + color field"""
    draw = ImageDraw.Draw(img)
    w, h = img.size

    # Color palette — monochromatic base with vibrants
    bases = [
        (240, 245, 250),  # cool gray
        (245, 242, 235),  # warm cream
        (235, 240, 245),  # steel blue tint
        (250, 248, 240),  # paper white
        (238, 242, 240),  # sage tint
    ]
    vibrants = [
        (220, 50, 50),    # red
        (50, 130, 220),   # blue
        (240, 170, 30),   # gold
        (30, 180, 120),   # teal
        (180, 60, 220),   # purple
        (240, 120, 30),   # orange
    ]

    base = random.choice(bases)
    vib = random.choice(vibrants)

    # Fill base
    for y in range(h):
        r = base[0] + int(10 * math.sin(y/100 + i))
        g = base[1] + int(8 * math.cos(y/120 + i*0.7))
        b = base[2] + int(12 * math.sin(y/90 + i*1.3))
        r, g, b = max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))
        draw.rectangle([(0, y), (w, y+1)], fill=(r, g, b))

    # Generative geometry — circles, arcs, lines that feel algorithmic
    cx, cy = w//2, h//2

    # Large structural circle
    r_big = min(w, h) // 3 + random.randint(-50, 50)
    for k in range(6):
        rr = r_big + k * 15
        alpha = 20 - k * 3
        color = (*vib, alpha) if hasattr(img, 'putalpha') else vib
        draw.ellipse([(cx-rr, cy-rr), (cx+rr, cy+rr)], outline=color, width=2)

    # Radial lines — feel like data visualization
    n_lines = random.randint(6, 18)
    for k in range(n_lines):
        angle = (2 * math.pi * k / n_lines) + random.uniform(-0.1, 0.1)
        length = r_big * random.uniform(0.5, 1.3)
        ex = cx + length * math.cos(angle)
        ey = cy + length * math.sin(angle)
        draw.line([(cx, cy), (ex, ey)], fill=vib, width=random.randint(1, 3))

    # Small accent dots — like data points
    for _ in range(random.randint(8, 25)):
        dx = cx + random.randint(-w//2, w//2)
        dy = cy + random.randint(-h//2, h//2)
        rr = random.randint(2, 6)
        draw.ellipse([(dx-rr, dy-rr), (dx+rr, dy+rr)], fill=vib)

    # Voronoi-like line grid
    grid_spacing = random.randint(60, 140)
    for gx in range(0, w, grid_spacing):
        offset = int(20 * math.sin(gx/150 + i*0.5))
        draw.line([(gx, max(0, offset)), (gx, h)], fill=(*vib, 40), width=1)

    # Horizontal rhythm lines
    for gy in range(0, h, grid_spacing):
        offset = int(15 * math.cos(gy/120 + i*0.3))
        draw.line([(max(0, offset), gy), (w, gy)], fill=(*vib, 25), width=1)

    return img

def add_burmese_touch(img, prompt, i):
    """Add subtle visual element reflecting Burmese Buddhist theme"""
    draw = ImageDraw.Draw(img)
    w, h = img.size

    # Golden circle — representing dharma wheel, enlightenment
    gold = (230, 180, 40)
    cx, cy = w * 0.75, h * 0.25
    r_wheel = random.randint(50, 100)
    draw.ellipse([(cx-r_wheel, cy-r_wheel), (cx+r_wheel, cy+r_wheel)],
                 outline=gold, width=3)

    # Spokes
    for k in range(8):
        angle = 2 * math.pi * k / 8
        draw.line([(cx, cy),
                   (cx + r_wheel*0.8*math.cos(angle),
                    cy + r_wheel*0.8*math.sin(angle))],
                  fill=gold, width=1)

    # Small buddha figure silhouette (minimal)
    bx = w * 0.2 + random.randint(-30, 30)
    by = h * 0.6 + random.randint(-30, 30)
    # Simple triangle + circle = meditating figure
    draw.ellipse([(bx-15, by-40), (bx+15, by-10)], outline=gold, width=2)  # head
    draw.polygon([(bx, by-10), (bx-25, by+40), (bx+25, by+40)], outline=gold, width=2)  # body

    return img

print(f"Generating {len(prompts)} images at {W}x{H}...")
for i, prompt in enumerate(prompts):
    img = Image.new('RGB', (W, H))
    img = field_io_style(img, i)
    img = add_burmese_touch(img, prompt, i)

    path = os.path.join(OUT, f"img_{i:02d}.png")
    img.save(path, quality=90)
    if (i+1) % 10 == 0:
        print(f"  [{i+1}/{len(prompts)}] done")

print(f"✅ All {len(prompts)} images saved to {OUT}")
# Verify
files = sorted([f for f in os.listdir(OUT) if f.endswith('.png')])
print(f"   Verified: {len(files)} PNG files")
for f in files[:5]:
    sz = os.path.getsize(os.path.join(OUT, f))
    print(f"   {f}: {sz:,} bytes")
