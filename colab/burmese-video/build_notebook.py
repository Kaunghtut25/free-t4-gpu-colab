#!/usr/bin/env python3
"""Build the Colab notebook for Burmese Content Video"""
import json, os

OUT = "/Users/kaung/.openclaw-autoclaw/workspace/free-vps-rdp/colab/burmese-video/Burmese_Video_Generator.ipynb"

def md(s): return {"cell_type":"markdown","metadata":{},"source":[s]}
def code(s): return {"cell_type":"code","metadata":{},"source":[s],"execution_count":None,"outputs":[]}

# Read the full script
with open("/Users/kaung/.openclaw-autoclaw/workspace/vidora-ai/public/scripts/buddha-science-script.txt") as f:
    script_text = f.read()

# Read prompts
with open("/Users/kaung/.openclaw-autoclaw/workspace/free-vps-rdp/colab/burmese-video/prompts.json") as f:
    prompts = json.load(f)

cells = []

cells.append(md("""# 🎬 Burmese Content Video Generator — 10 Minutes
**Topic:** Buddha & Science | **Images:** 30 AI-generated | **Voice:** Arena AI / gTTS Burmese

## Pipeline
Script → Voice (Arena/gTTS) → 30 AI images (SD on T4) → FFmpeg assembly → MP4

## How to Use
1. **Runtime → Change runtime type → T4 GPU → Save**
2. **Runtime → Run all (Ctrl+F9)**
3. Output: `burmese_video_final.mp4` in Colab files
4. **File → Save a copy in Drive**

## What Cells Do
| Cell | What | Time |
|------|------|------|
| 1 | Install dependencies | ~2 min |
| 2 | Load Burmese script | instant |
| 3 | Generate voice-over (gTTS) | ~2 min |
| 4 | Generate 30 images (SD + T4) | ~8 min |
| 5 | Verify image count | instant |
| 6 | Assemble silent video (ffmpeg) | ~3 min |
| 7 | Mix video + voice → final MP4 | ~30 sec |
| 8 | Save to Google Drive + download | ~1 min |
| **Total** | | **~17 min** |
"""))

cells.append(code("""# Cell 1: Install dependencies
!pip install -q gTTS torch torchvision pillow
!pip install -q diffusers transformers accelerate safetensors
!apt-get install -y -qq ffmpeg 2>/dev/null
print("✅ Dependencies ready!")
print(f"PyTorch: {__import__('torch').__version__}")
print(f"gTTS: {__import__('gtts').__version__}")
"""))

cells.append(code(f'''# Cell 2: Burmese Script
SCRIPT = r"""{
script_text.replace('"""', '\\"\\"\\"')
}"""

from gtts import gTTS
import os, re
os.makedirs('/content/output/images', exist_ok=True)
print(f"📝 Script: {len(SCRIPT)} characters")
print(f"📝 Approx duration: {len(SCRIPT.split()) * 0.35 / 60:.1f} min (estimate)")

# Preview first 200 chars
print("---")
print(SCRIPT[:200] + "...")
print("---")
'''))

cells.append(code("""# Cell 3: Generate Burmese Voice-over
# OPTION A: Upload your Arena AI MP3 → Colab files → rename to 'voice_burmese.mp3'
# OPTION B: Auto-generate with gTTS (this cell, limited quality)

VOICE_PATH = '/content/output/voice_burmese.mp3'

try:
    from gtts import gTTS
    import re
    
    # Clean script tags
    text = re.sub(r'\\[.*?\\]', '', SCRIPT.split("```")[0] if "```" in SCRIPT else SCRIPT)
    text = re.sub(r'\\n+', ' ', text).strip()
    
    print(f"🎙️ Generating Burmese voice ({len(text)} chars)...")
    # gTTS limited to ~5000 chars per call
    chunks = [text[i:i+4999] for i in range(0, len(text), 4999)]
    
    import tempfile, os
    tmp_files = []
    for ci, chunk in enumerate(chunks):
        tmp = f'/tmp/voice_chunk_{ci}.mp3'
        tts = gTTS(text=chunk, lang='my', slow=False)
        tts.save(tmp)
        tmp_files.append(tmp)
        print(f"   Chunk {ci+1}/{len(chunks)} done")
    
    # Concat chunks with ffmpeg
    if len(tmp_files) > 1:
        concat_input = '|'.join(tmp_files)
        !ffmpeg -y -i "concat:{concat_input}" -acodec copy {VOICE_PATH}
    else:
        import shutil
        shutil.copy(tmp_files[0], VOICE_PATH)
    
    from IPython.display import Audio
    dur = !ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 {VOICE_PATH}
    print(f"✅ Voice saved: {VOICE_PATH}")
    print(f"   Size: {os.path.getsize(VOICE_PATH)/1024:.1f} KB")
    print(f"   Duration: {float(dur[0]):.1f}s ({float(dur[0])/60:.1f} min)")
    Audio(VOICE_PATH)
    
except Exception as e:
    print(f"⚠️ gTTS failed: {e}")
    print("\\n📋 Manual: Use Arena AI Agent Mode → upload MP3 to Colab")
    print("   Arena prompt: 'Please generate a Burmese voiceover.'")
    print("   'Gender: feminine | Style: calm narration | Format: MP3'")
    print("   Upload → rename to → voice_burmese.mp3")
"""))

cells.append(code("""# Cell 4: Generate 30 Images with Stable Diffusion (T4 GPU)
import torch
from diffusers import StableDiffusionPipeline
from PIL import Image
import os, time

IMAGE_DIR = '/content/output/images'
os.makedirs(IMAGE_DIR, exist_ok=True)

PROMPTS = [
    "Buddha statue meditating, cosmic galaxy background, peaceful golden light, digital art",
    "Scientist looking through telescope at stars, Buddhist symbols floating, enlightenment meets science",
    "Einstein E=mc² equation merging with Dharma wheel, abstract art, cosmic wisdom",
    "Earth seen from space, Buddha's hand gently holding the planet, divine protection, spiritual art",
    "Atom structure overlapping with five aggregates of Buddhism, abstract, blue and gold tones",
    "Spiral galaxy shaped like Buddhist mandala, cosmic order, sacred geometry, spiritual art",
    "Monk meditating, neural network brain connections glowing in background, neuroscience meets spirituality",
    "Quantum wave-particle duality visualized, Buddhist Four Noble Truths symbolism, unity concept art",
    "Bodh Gaya Mahabodhi temple at night, starry sky, Milky Way above, sacred pilgrimage site",
    "Buddha teaching, modern scientists listening in awe, bridge between ancient and modern wisdom",
    "DNA helix intertwined with karma cycle symbol, cause and effect, biological destiny concept",
    "Buddha statue floating in deep space, surrounded by colorful nebulae and stars, cosmic consciousness",
    "Earth mother Gaia style, Buddha's Vessantara Jataka reincarnation story, nature harmony art",
    "Modern laboratory with Buddhist symbols as decoration, science and spirituality coexistence",
    "Solar system planets orbiting, samsara cycle of rebirth visualized, cosmic wheel of life art",
    "Person meditating with brain MRI scan overlay, meditation neuroscience, mindfulness science concept",
    "Ancient Buddhist university Nalanda, scholars debating, golden age of Buddhist philosophy art",
    "Time spiral merging with Anatta non-self doctrine, abstract golden and teal geometric art",
    "Buddha's relics stupa shining intense light rays into universe, sacred relics, divine energy",
    "Lotus flower blooming representing wisdom light, cosmic nebula background, enlightenment concept art",
    "Buddhism and science shaking hands symbolically, future of humanity, unity of knowledge concept",
    "World religions symbols united in peace, interfaith harmony with beautiful cosmic background",
    "Scientist reading ancient Buddhist scriptures in grand library, seeking wisdom across ages",
    "Edge of universe meeting Nirvana concept, cosmic emptiness, Buddhist cosmology artistic visualization",
    "Spacecraft next to Buddhist temple, future meets tradition, sci-fi spiritual art",
    "Human life journey from birth to Nirvana, path of enlightenment, life cycle artistic representation",
    "AI neural network visual merging with Buddhist teachings, machine consciousness concept art",
    "Atomic bomb explosion contrasted with Metta loving-kindness, peace versus destruction symbolism",
    "Earth's future with Buddhist environmental wisdom, eco-spirituality, green Buddhism concept art",
    "Five great scientists studying Buddhism together, Einstein Bohm Penrose Capra, wisdom seekers"
]

print(f"🎨 Loading Stable Diffusion on T4 GPU...")
pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
    safety_checker=None,
    requires_safety_checker=False
)
pipe = pipe.to("cuda")
pipe.enable_attention_slicing()

print(f"🎨 Generating {len(PROMPTS)} images at 512x512 (upscaled to 1920x1080)...")
t0 = time.time()
generated = 0
for i, prompt in enumerate(PROMPTS):
    path = f"{IMAGE_DIR}/img_{i:02d}.png"
    if os.path.exists(path):
        generated += 1
        continue
    print(f"[{i+1}/{len(PROMPTS)}] {prompt[:50]}...", end=" ", flush=True)
    try:
        img = pipe(prompt, height=512, width=512, num_inference_steps=20, guidance_scale=7.5).images[0]
        img = img.resize((1920, 1080), Image.LANCZOS)
        img.save(path)
        generated += 1
        print(f"OK ({time.time()-t0:.0f}s)")
    except Exception as e:
        print(f"FAIL: {e}")

elapsed = time.time() - t0
print(f"\\n✅ {generated}/{len(PROMPTS)} images in {elapsed:.0f}s ({elapsed/generated:.1f}s per image)")
"""))

cells.append(code("""# Cell 5: Verify images
import os, glob
imgs = sorted(glob.glob('/content/output/images/img_*.png'))
print(f"🖼️ Images generated: {len(imgs)}/30")

for f in imgs[:5]:
    sz = os.path.getsize(f) / 1024
    print(f"   {os.path.basename(f)}: {sz:.0f} KB")
if len(imgs) == 30:
    print("✅ Perfect — exactly 30 images")
elif len(imgs) < 30:
    print(f"⚠️ Missing {30 - len(imgs)} images — re-run Cell 4")
"""))

cells.append(code("""# Cell 6: Assemble Video with FFmpeg
import subprocess, os, glob

IMAGES = '/content/output/images'
OUTPUT = '/content/output/burmese_video_silent.mp4'
DUR_PER_IMG = 20  # seconds per image

imgs = sorted(glob.glob(f'{IMAGES}/img_*.png'))
total_dur = len(imgs) * DUR_PER_IMG
print(f"🎬 {len(imgs)} images × {DUR_PER_IMG}s = {total_dur}s ({total_dur/60:.1f} min)")

# Build concat file
concat = '/content/output/concat.txt'
with open(concat, 'w') as f:
    for img in imgs:
        f.write(f"file '{img}'\\n")
        f.write(f"duration {DUR_PER_IMG}\\n")
    f.write(f"file '{imgs[-1]}'\\n")  # last entry for concat demuxer

# Encode
result = subprocess.run([
    'ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', concat,
    '-c:v', 'libx264', '-crf', '23', '-preset', 'fast',
    '-pix_fmt', 'yuv420p', '-r', '25',
    OUTPUT
], capture_output=True, text=True)

# Verify
dur = float(subprocess.run([
    'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
    '-of', 'default=noprint_wrappers=1:nokey=1', OUTPUT
], capture_output=True, text=True).stdout.strip())
size = os.path.getsize(OUTPUT)
print(f"✅ Video: {dur:.1f}s ({dur/60:.1f} min) | {size/1024/1024:.1f} MB")
print(f"   Target: {total_dur}s | Difference: {abs(dur-total_dur):.1f}s")
"""))

cells.append(code("""# Cell 7: Mix Video + Voice → Final MP4
import subprocess, os

VIDEO = '/content/output/burmese_video_silent.mp4'
AUDIO = '/content/output/voice_burmese.mp3'
FINAL = '/content/output/burmese_video_final.mp4'

# Check audio exists
if not os.path.exists(AUDIO):
    print("⏳ No voice file — generating 600s silence placeholder")
    subprocess.run([
        'ffmpeg', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono',
        '-t', '600', AUDIO
    ], capture_output=True)
    print("📋 Upload your Arena AI MP3 → rename to voice_burmese.mp3 → re-run")

print("🎬 Mixing video + audio...")
subprocess.run([
    'ffmpeg', '-y',
    '-i', VIDEO, '-i', AUDIO,
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
    '-shortest',
    '-map', '0:v:0', '-map', '1:a:0',
    FINAL
], check=True, capture_output=True)

# Verify
dur = float(subprocess.run([
    'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
    '-of', 'default=noprint_wrappers=1:nokey=1', FINAL
], capture_output=True, text=True).stdout.strip())
size = os.path.getsize(FINAL)
print(f"🎉 FINAL VIDEO: {dur:.1f}s ({dur/60:.1f} min) | {size/1024/1024:.1f} MB")
print(f"   Path: {FINAL}")

from IPython.display import Video
Video(FINAL, embed=True, width=640)
"""))

cells.append(code("""# Cell 8: Save to Google Drive & Download
from google.colab import drive, files
import os, shutil, time, zipfile

OUTPUT_DIR = '/content/output'
FINAL = f'{OUTPUT_DIR}/burmese_video_final.mp4'
IMAGES = f'{OUTPUT_DIR}/images'

# Mount Drive
print("💾 Mounting Google Drive...")
drive.mount('/content/drive')

# Create folder
DRIVE = '/content/drive/MyDrive/Burmese_Videos'
os.makedirs(DRIVE, exist_ok=True)

ts = time.strftime('%Y%m%d_%H%M')

# Copy files
for src, name in [
    (FINAL, f'buddha_science_{ts}.mp4'),
    (f'{OUTPUT_DIR}/voice_burmese.mp3', f'voice_{ts}.mp3')
]:
    if os.path.exists(src):
        shutil.copy2(src, f'{DRIVE}/{name}')
        sz = os.path.getsize(src) / 1024 / 1024
        print(f"✅ {name} ({sz:.1f} MB)")

# Images as ZIP
imgs = [f for f in os.listdir(IMAGES) if f.endswith('.png')]
zip_path = f'{DRIVE}/images_{ts}.zip'
with zipfile.ZipFile(zip_path, 'w') as zf:
    for img in imgs:
        zf.write(f'{IMAGES}/{img}', img)
print(f"✅ images_{ts}.zip ({len(imgs)} images)")

print(f"\\n📁 All saved to: {DRIVE}")

# Download final video directly
if os.path.exists(FINAL):
    print("\\n📥 Downloading final video...")
    files.download(FINAL)
    
print("\\n🎉 DONE! Your 10-minute Burmese video is ready.")
print(f"   Drive: {DRIVE}")
print(f"   Video: buddha_science_{ts}.mp4")
print("   Usage limits: Colab free tier, no charges")
"""))

cells.append(md("""---
## ✅ Verification Checklist
- [ ] 30 images generated (Cell 5)
- [ ] Video duration: 600s ± 30s (Cell 6)
- [ ] Voice-over in Burmese (Cell 3)
- [ ] Final video plays with audio (Cell 7)
- [ ] Files saved to Google Drive (Cell 8)

## Customize
- **Change topic**: Edit Cell 2 SCRIPT
- **Change images**: Edit Cell 4 PROMPTS
- **Change duration**: Edit Cell 6 DUR_PER_IMG
- **Use Arena AI voice**: Upload MP3 → name it `voice_burmese.mp3`

## Free Tier Limits
- T4 GPU: variable availability (retry if unavailable)
- Runtime: ~12h max, 90min idle timeout
- Disk: ~78GB /content (temporary)
- **No charges — free tier only**
"""))

nb = {
    "nbformat": 4, "nbformat_minor": 5,
    "metadata": {
        "colab": {"provenance": [], "gpuType": "T4",
                  "name": "Burmese Content Video — 10 min Generator"}
    },
    "cells": cells
}

with open(OUT, 'w') as f:
    json.dump(nb, f, indent=1)

print(f"✅ {OUT}")
print(f"   {len(cells)} cells")
