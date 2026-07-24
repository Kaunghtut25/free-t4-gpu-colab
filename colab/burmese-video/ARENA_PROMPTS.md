# Arena AI Agent Mode — Burmese Voice + Image Prompts

## Step 1: Voice Generation

Copy-paste this ENTIRE block into Arena AI Agent Mode. The clipboard already has the full script — paste and send:

```
Please generate a Burmese voiceover.

Gender: feminine
Style: calm, natural narration
Format: MP3
File name: buddha_science_voice.mp3
Please split it into multiple MP3 audio clips if needed.

Script:
[Paste the full Buddha & Science script here from clipboard]
```

**Clipboard note:** The full script is already copied to clipboard. Just paste into Arena.

---

## Step 2: Generate 30 Images

After voice is done, paste these prompts ONE AT A TIME (or batch of 5):

```
A serene Buddha statue meditating under the Bodhi tree, golden light rays, cosmic galaxy background, peaceful spiritual atmosphere, ultra detailed digital art

A modern scientist in white lab coat looking through telescope at distant stars, Buddhist Dharma wheel glowing in the sky, science meets spirituality, cinematic lighting

Einstein's E=mc² equation merging with the Buddhist Dharma wheel in cosmic space, mathematical symbols floating, abstract spiritual art, blue and gold tones, 4K

Planet Earth seen from outer space, a giant Buddha's hand gently cradling the planet, divine protection, cosmic nebula background, spiritual concept art

An atom's electron orbits transforming into the Five Aggregates of Buddhism (form, feeling, perception, formations, consciousness), abstract scientific art, blue and gold

A magnificent spiral galaxy shaped exactly like a Buddhist mandala, sacred geometry in space, cosmic order visualized, stars forming perfect patterns, spiritual astronomy art

A Buddhist monk in deep meditation, translucent neural network brain connections glowing around his head, neuroscience and spirituality merging, peaceful blue lighting

Quantum wave-particle duality visualized as a bridge between science and Buddhism, Four Noble Truths symbols floating in quantum space, abstract duality art

The sacred Mahabodhi Temple at Bodh Gaya at night, brilliant Milky Way galaxy arching overhead, ancient wisdom meeting cosmic infinity, pilgrimage under stars

Lord Buddha teaching under a tree, modern scientists in lab coats sitting as disciples listening in awe, bridge between ancient wisdom and modern knowledge, respectful atmosphere

DNA double helix intertwined with the Buddhist karma wheel (samsara), cause and effect visualized in biology and spirituality, golden and blue molecular art

A magnificent Buddha statue floating in deep space, surrounded by colorful nebulae and distant galaxies, universal consciousness personified, divine space art

Mother Earth from space with Buddhist environmental symbols, green forests and blue oceans, Vesantara Jataka reincarnation story theme, eco-spirituality

A modern laboratory with test tubes and microscopes, Buddhist prayer flags and lotus symbols decorating the walls, science and spirituality coexisting peacefully

Solar system planets orbiting in perfect harmony, superimposed with the Samsara cycle of rebirth wheel, cosmic life cycle visualization, sacred astronomy art

A person meditating with a glowing brain, MRI-style brain scan overlay showing increased gamma waves during meditation, neuroscience of mindfulness, medical visualization art

Ancient Nalanda Buddhist University in its golden age, scholars in orange robes debating philosophy, grand architecture with cosmic sky, lost wisdom rediscovered

Time spiral clock merging with Anatta (non-self) doctrine symbols, abstract golden and teal geometry, the illusion of permanent self dissolving, philosophical art

Buddha's sacred relics inside a golden stupa, intense divine light rays shooting into the universe, spiritual energy, sacred Buddhist art, heavenly atmosphere
```

**Total prompts: 19** — more than enough to complement the 30 images already in the notebook.

---

## Step 3: Assemble Video

After generating voice MP3 + images:

1. Open [Colab Notebook](https://colab.research.google.com/github/Kaunghtut25/free-t4-gpu-colab/blob/master/colab/burmese-video/Burmese_Video_Generator.ipynb)
2. Upload Arena MP3 → Colab files → rename to `voice_burmese.mp3`
3. Upload Arena images → `/content/output/images/` (or use existing ones)
4. Runtime → Run all
5. Cell 7 mixes voice + video → final MP4

---

## Quick Status

| Deliverable | Status | Location |
|------------|--------|----------|
| Burmese script | ✅ Ready | `public/scripts/buddha-science-script.txt` |
| Colab notebook (10 cells) | ✅ Published | [GitHub](https://github.com/Kaunghtut25/free-t4-gpu-colab) |
| 30 images (procedural) | ✅ Generated | `colab/burmese-video/images/` |
| Silent video (600s) | ✅ Assembled | `assemble/burmese_video_fast.mp4` (24 MB) |
| Arena voice MP3 | ⏳ Paste in Arena | Script in clipboard now |
| Arena AI images | ⏳ Paste prompts above | 19 prompts ready |
| Final video with audio | ⏳ After voice | Run Cell 7 in Colab |
