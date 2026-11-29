---
name: blender-render
description: Mag-render ng Blender scene gamit ang Eevee sa 1920x1080 (landscape) o 1080x1920 (vertical), 30 fps, H.264 MP4, gamit ang tools/blender_render.py sa background. May draft at final quality, still PNG para sa preview o Lite mode screenshots, at troubleshooting. Use when the user asks to render, export a video, make a preview still, or when render settings or output files are wrong.
---
<!-- GENERATED mula sa skills/blender-render/SKILL.md ng tools/sync_skills.py. Huwag i-edit dito: i-edit ang skills/blender-render/SKILL.md, tapos patakbuhin ang: uv run --python 3.12 tools/sync_skills.py -->

# Blender render

Ginagamit ang `tools/blender_render.py`: tumatakbo ito **sa loob ng Blender** (background) at nagse-set ng Eevee, resolution, fps, at MP4 (H.264). Na-test sa Blender 5.2; gumagana sa 4.2+. Hindi nito binabago ang `.blend` maliban kung may `--save`.

Blender path sa laptop na ito: `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"` (tingnan ang `MEMORY.md`; sa ibang PC, `uv run --python 3.12 tools/check.py`). Sa ibaba, `blender` ang tawag dito.

## Mga command
```bash
# 1. Preview still (mabilis; para tingnan ang framing at ilaw)
blender -b <Project>/blender/shot01.blend --python tools/blender_render.py -- --preset vertical --still 1

# 2. Draft video (50% resolution, 16 samples)
blender -b <Project>/blender/shot01.blend --python tools/blender_render.py -- --preset vertical --quality draft

# 3. Final video (100%, 64 samples): pagkatapos lang ng OK ng user sa draft
blender -b <Project>/blender/shot01.blend --python tools/blender_render.py -- --preset vertical --quality final
```
| Option | Ibig sabihin |
|---|---|
| `--preset landscape\|vertical` | 1920x1080 o 1080x1920 |
| `--quality draft\|final` | 50%/16 samples o 100%/64 samples |
| `--fps 30` | default 30 |
| `--frames 1-90` | frame range (default: ang nasa .blend) |
| `--still [frame]` | isang PNG lang |
| `--samples N` | override ng samples (hal. 1 para sa test na napakabilis) |
| `--out path` | default `<Project>/renders/<blend>_<quality>.mp4` |
| `--save` | i-save ang settings sa .blend |

Lahat ng `--` options ay **pagkatapos** ng `--` na walang laman (ang mga bago roon ay para sa Blender mismo).

## Bago mag-render
1. Naka-save ba ang `.blend`? (Binabasa ng background render ang naka-save na file, hindi ang bukas na window.)
2. May camera ba at naka-set bilang `scene.camera`?
3. Tama ba ang haba: `frame_end - frame_start + 1 = segundo × 30`?
4. **Mag-still muna**, tingnan ang PNG, bago ang buong video.
5. Sabihin sa user ang tantiyang oras: mag-render ng 10 frames, sukatin ang oras, tapos i-multiply.

## Pagkatapos
- Tingnan ang ilang frames (still sa simula, gitna, at dulo) bago sabihing tapos.
- Isulat sa `PROJECT.md` ang file, settings, at oras ng render.
- Ang renders ay ignored sa git (malaki). Huwag i-commit.

## Troubleshooting
| Problema | Solusyon |
|---|---|
| Itim ang render | Walang ilaw o walang World light; magdagdag ng Sun o HDRI (Poly Haven, CC0) |
| "No camera found" | `bpy.context.scene.camera = bpy.data.objects["Camera"]` |
| Mali ang laki (hal. 960x540) | Draft ito (50%). Gamitin ang `--quality final` |
| Walang tunog sa MP4 | Kusa lang naglalagay ng AAC kapag may sound strips sa VSE. Mas madali: idagdag ang audio gamit ang **clip-edit** (ffmpeg) |
| `media_type` / `FFMPEG` error | Lumang Blender (< 4.2)? I-check ang version gamit ang `tools/check.py` |
| Mabagal | Babaan ang `--samples`, i-off ang raytracing (`scene.eevee.use_raytracing = False`), o mag-render ng mas maikling `--frames` |
| Grainy / flicker | Taasan ang `--samples` (hal. 128) sa final |

## 🪶 Lite mode
Isang command lang kada hakbang, at `--still` muna palagi. Kopyahin ang eksaktong command sa itaas; palitan lang ang path at preset.
