---
name: blender-scene
description: Gumawa o mag-edit ng 3D scene sa Blender gamit ang Blender MCP (mcp-for-blender; get_scene_info, get_viewport_screenshot, execute_blender_code, Poly Haven CC0 assets) o, kung walang MCP, gamit ang Python script sa background. Kasama ang save-before-code rule, screenshot pagkatapos ng bawat hakbang, camera at animation basics, at Lite mode. Use when the user asks to model, build a scene, add objects, materials, lights, camera moves, text, or animation in Blender.
---
<!-- GENERATED mula sa skills/blender-scene/SKILL.md ng tools/sync_skills.py. Huwag i-edit dito: i-edit ang skills/blender-scene/SKILL.md, tapos patakbuhin ang: uv run --python 3.12 tools/sync_skills.py -->

# Blender scene

## Bago magsimula
1. Basahin ang `PROJECT.md` (shot list at style). Isang shot = isang `.blend` (o isang scene sa iisang `.blend`), hal. `<Project>/blender/shot01_intro.blend`.
2. Tingnan kung gumagana ang MCP: tawagin ang `get_scene_info`.
   - Kung may error na "connection refused": sabihin sa user na buksan ang Blender, pindutin ang **N** sa 3D Viewport, pumunta sa tab na **MCP for Blender** (o "BlenderMCP"), at i-click ang **Start MCP Server** / **Connect**. Default port: 9876.
   - Kung walang MCP tools ang agent mo: gamitin ang **Paraan B** sa ibaba.

## ⚠️ Laging mag-save bago magpatakbo ng code
Unang linya ng bawat `execute_blender_code`:
```python
import bpy
if bpy.data.filepath:
    bpy.ops.wm.save_mainfile()
else:
    bpy.ops.wm.save_as_mainfile(filepath=r"C:\TZC-AI-Blender\<Project>\blender\shot01_intro.blend")
```
Absolute path ang kailangan kapag bago ang file. Kunin ang workspace path sa kasalukuyang folder ng agent; huwag hulaan.

## Paraan A: Blender MCP (gustong paraan)
Ikot kada hakbang:
1. **save** (code sa itaas)
2. **maliit na code:** isang bagay lang (hal. lagyan ng sahig, o isang ilaw, o isang camera)
3. **`get_viewport_screenshot`** → tingnan → isave ang importanteng screenshot sa `<Project>/screenshots/` kung kailangan
4. ayusin kung mali, at ituloy

Mga tip sa code:
- Pangalanan ang bawat object (`obj.name = "Floor"`), para madaling hanapin sa susunod na hakbang. Huwag umasa sa `bpy.context.active_object` pagkatapos ng ibang operations.
- Units: metro. Ang Z ang taas. Ang camera ay kadalasang nasa ~1.6 m para sa eye level.
- Format ng camera: itakda agad ang resolution (1920x1080 o 1080x1920) para tama ang framing sa screenshot:
  ```python
  s = bpy.context.scene
  s.render.resolution_x, s.render.resolution_y = 1080, 1920   # vertical
  s.render.fps = 30
  ```
- Para tingnan sa camera view sa screenshot, ilagay ang viewport sa camera:
  ```python
  for a in bpy.context.screen.areas:
      if a.type == "VIEW_3D":
          a.spaces[0].region_3d.view_perspective = "CAMERA"
  ```
- Animation: `obj.keyframe_insert("location", frame=1)`. Ang 30 fps × segundo = bilang ng frames. Itakda ang `scene.frame_start` at `scene.frame_end` ayon sa haba ng shot.
- Text: `bpy.ops.object.text_add()`, tapos `obj.data.body = "..."`. Gumamit ng font na may lisensyang OK (hal. ang default na Blender font, o OFL na fonts na nakatala sa credits).
- Materials: Principled BSDF. Simpleng kulay: `mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (r, g, b, 1)`.
- Isulat din ang code na gumana sa `<Project>/scripts/shotNN_*.py` para maulit.

### Assets sa MCP
| Source | Presyo | Lisensya | Gamitin? |
|---|---|---|---|
| Poly Haven (HDRIs, textures, models) | Libre | **CC0** | ✅ Oo. Itala sa credits (hal. "Poly Haven, CC0") |
| Poly Pizza | Libreng API key | Iba-iba kada model (CC0 o CC-BY) | ⚠️ CC0 lang; tingnan ang lisensya ng bawat isa |
| Sketchfab | Kailangan ng API key | Iba-iba | ⚠️ CC0 lang, at itanong sa user |
| Hyper3D Rodin, Meshy, Tripo, Hunyuan3D, World Labs, Premium | **Bayad** (o limitadong trial) | Ayon sa service | ⛔ Hindi kapag walang OK ng user |

## Paraan B: walang MCP (script sa background)
1. Isulat ang code sa `<Project>/scripts/shotNN_build.py`. Simulan sa pag-open o paggawa ng .blend, at tapusin sa `bpy.ops.wm.save_mainfile()`.
2. Patakbuhin:
   ```bash
   "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <Project>/blender/shot01.blend --python <Project>/scripts/shot01_build.py
   ```
   Kung bago ang file: `-b --factory-startup --python script.py`, at ang script ang mag-save-as.
3. Screenshot: `tools/blender_render.py --still` (tingnan ang **blender-render** skill), tapos tingnan ang PNG.

## 🪶 Lite mode
- **Isang** object, material, ilaw, o keyframe lang kada `execute_blender_code`.
- Pagkatapos ng bawat isa: save → `get_viewport_screenshot` (o `--still`) → tingnan. Kung hindi ka makatingin ng image, ipatingin sa user.
- Gamitin lang ang mga snippet sa skill na ito. Kapag may error, ayusin ang isang bagay lang at umulit.
- I-update ang shot status sa `PROJECT.md` pagkatapos ng bawat shot.

## Bawal
- Copyrighted characters, logo, o models (hal. sikat na cartoon). Orihinal o CC0 lang.
- Mga mukha o pangalan ng totoong tao sa assets na naka-commit.
- Mag-download o gumamit ng bayad na asset o AI generation nang walang OK.
