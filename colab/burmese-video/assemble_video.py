#!/usr/bin/env python3
"""
Assemble 30 images into a 10-minute Burmese content video.
Each image gets ~20 seconds (30 × 20 = 600s = 10 min).
Uses ffmpeg with crossfade transitions.
"""
import os, sys

IMAGES_DIR = "/Users/kaung/.openclaw-autoclaw/workspace/free-vps-rdp/colab/burmese-video/images"
OUTPUT = "/Users/kaung/.openclaw-autoclaw/workspace/free-vps-rdp/colab/burmese-video/assemble"

os.makedirs(OUTPUT, exist_ok=True)

# Import images sorted
imgs = sorted([f for f in os.listdir(IMAGES_DIR) if f.endswith('.png')])
print(f"Images: {len(imgs)}")

# Each image: 20 seconds → 30 × 20 = 600s = 10 minutes
DURATION = 20
FPS = 25
W, H = 1920, 1080
TRANSITION = 0.5  # half-second crossfade

# Build ffmpeg complex filter
filter_parts = []
inputs = []
for i, img_file in enumerate(imgs):
    img_path = os.path.join(IMAGES_DIR, img_file)
    inputs.append(f"-loop 1 -t {DURATION} -i '{img_path}'")
    filter_parts.append(f"[{i}:v]scale={W}:{H},setsar=1,format=yuv420p,fade=t=in:d=0.5,trim=duration={DURATION}[v{i}]")

concat_inputs = " ".join(f"[v{i}]" for i in range(len(imgs)))

# Use concat filter (faster and more reliable than crossfade for 30 images)
cmd = f"""
ffmpeg -y {" ".join(inputs)} \
  -filter_complex "
    {'; '.join(filter_parts)};
    {concat_inputs} concat=n={len(imgs)}:v=1:a=0 [vout]
  " \
  -map "[vout]" \
  -r {FPS} \
  -c:v libx264 -preset fast -crf 23 \
  -pix_fmt yuv420p \
  "{OUTPUT}/burmese_video_silent.mp4"
"""

print("Assembling video...")
os.system(cmd)

silent = os.path.join(OUTPUT, "burmese_video_silent.mp4")
if os.path.exists(silent):
    size = os.path.getsize(silent)
    # Check duration
    import subprocess
    result = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", silent
    ], capture_output=True, text=True)
    duration = float(result.stdout.strip())
    print(f"✅ Silent video: {duration:.1f}s ({size/1024/1024:.1f} MB)")
else:
    print("❌ Video assembly failed")
