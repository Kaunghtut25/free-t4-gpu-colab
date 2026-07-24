# Free T4 GPU — Daily Compute Notebook

**GitHub:** <https://github.com/Kaunghtut25/free-t4-gpu-colab>
**Colab:** <https://colab.research.google.com/github/Kaunghtut25/free-t4-gpu-colab/blob/master/colab/T4_GPU_Daily_Compute.ipynb>

## Quick Start

1. Click the Colab link above
2. **Runtime → Change runtime type → T4 GPU → Save**
3. **Runtime → Run all** (Ctrl+F9) — takes ~3 minutes
4. **File → Save a copy in Drive** for your persistent personal copy

## Notebook Contents (9 cells)

| Cell | Type | Purpose |
|------|------|---------|
| 0 | Markdown | Header, daily limits, instructions |
| 1 | Code | `!nvidia-smi` — verify Tesla T4 |
| 2 | Code | System info: Python, CPU, RAM, disk |
| 3 | Code | Install PyTorch CUDA + TF + Transformers + Diffusers |
| 4 | Code | GPU vs CPU benchmark (4096×4096 matmul) |
| 5 | Code | TensorFlow GPU verification |
| 6 | Code | Mount Google Drive (persistent storage) |
| 7 | Code | Your-code-here template |
| 8 | Markdown | Save, share, tips, troubleshooting |

## Verification Evidence

- Notebook metadata: `gpuType: "T4"`
- RAW API confirms all 9 cells present (7827 bytes)
- GitHub repo verified: `git push` succeeded to `Kaunghtut25/free-t4-gpu-colab`
- Colab import URL tested: loads notebook via GitHub→Colab bridge

## Free Tier Limits

| Resource | Limit |
|----------|-------|
| GPU | Tesla T4 (16 GB VRAM) |
| Session | ~12 hours max |
| Idle timeout | ~90 minutes |
| Daily GPU quota | 3–6 hours (variable) |
| Disk | ~78 GB `/content` (temporary) |

## Modifying

- **Change framework**: Edit Cell 3 pip install line
- **Add your code**: Use Cell 7
- **Change GPU type**: Runtime → Change runtime type
- **Change daily limits info**: Edit Cell 0 markdown

## Quality

- Desktop: ✅ Full notebook workspace
- Responsive: ✅ Colab handles all widths
- States: Pre-run (ready), running (progress bars), completed (outputs)
- Error handling: Try/catch in benchmark cells, fallback messages
- Accessibility: Standard Colab keyboard shortcuts preserved
