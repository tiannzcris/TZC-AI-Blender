# TZC AI Blender: instructions para sa lahat ng AI agents

Para ito sa **kahit anong AI agent**: Claude Code, Codex, OpenCode (DeepSeek o ibang model), Gemini CLI, at iba pa. Ang `CLAUDE.md` at `GEMINI.md` ay pointer lang dito. **Dito lang i-edit ang rules.**

Reusable na workspace ito para gumawa ng videos gamit ang **Blender** (3D scenes, animation, render), **ffmpeg** (edit ng clips at audio), at **TTS** (voice over). Isang folder kada video project.

## ⚠️ Sa simula at dulo ng bawat session
1. **Simula:** basahin ang `MEMORY.md` (workspace memory) at ang `<Project>/PROJECT.md` ng project na gagawin. Kung hindi malinaw kung aling project, itanong.
2. **Bago gumawa:** basahin ang tamang skill (tingnan ang table sa ibaba).
3. **Dulo:** isulat sa `PROJECT.md` (seksyong *Status log*) ang nagawa, mga desisyon, at susunod na hakbang. Isulat sa `MEMORY.md` ang mga desisyong pang-workspace (bagong tool, bersyon, setting, natutunang problema at solusyon).

## Skills: basahin muna bago gawin ang task
May agents na kusang naglo-load ng skills; may hindi. **Kahit ano pa ang agent mo, basahin muna ang SKILL.md bago gawin ang task.**

| Task | Basahin muna |
|---|---|
| Bagong video project | `.agents/skills/new-project/SKILL.md` |
| Gumawa o mag-edit ng 3D scene sa Blender (MCP o script) | `.agents/skills/blender-scene/SKILL.md` |
| Mag-render (Eevee, 1920x1080 o 1080x1920, 30 fps, MP4) | `.agents/skills/blender-render/SKILL.md` |
| Putulin, pagdugtungin, i-resize ang clips, i-normalize ang audio | `.agents/skills/clip-edit/SKILL.md` |
| Voice over (Edge TTS sa draft; Azure o ElevenLabs sa final) | `.agents/skills/tts-voiceover/SKILL.md` |

Pareho ang laman ng `.agents/skills/` at `.claude/skills/`. **Parehong GENERATED na kopya ang mga ito ng `skills/`.**
- I-edit lang ang `skills/<name>/`, tapos patakbuhin ang `uv run --python 3.12 tools/sync_skills.py`. I-commit ang tatlong folder nang sabay.
- `uv run --python 3.12 tools/sync_skills.py --check`: nagre-report kapag hindi naka-sync (exit 1).

## Folder map
```
AGENTS.md            ← ito (universal rules). CLAUDE.md, GEMINI.md: pointer lang
MEMORY.md            ← workspace memory (laptop setup, tools, bersyon, desisyon)
_template/           ← kopya para sa bagong project (PROJECT.md + folders)
skills/              ← ★ iisang source ng skills
.claude/skills/      ← generated (Claude Code)
.agents/skills/      ← generated (Codex, OpenCode, Gemini CLI, at iba pa)
tools/               ← check.py, sync_skills.py, new_project.py, blender_render.py, tts/
docs/                ← SETUP.md (install), AI-AGENTS.md (MCP at models kada agent)
<Project>/           ← isang folder kada video, hal. E-LIKAS-Video/, IDSC-Promotional-Video/
  PROJECT.md         ← brief, shot list, assets at credits, status log
  blender/           ← .blend files (naka-commit kung < 50 MB)
  scripts/           ← Blender Python scripts na ginamit (para maulit)
  assets/            ← orihinal o CC0 na assets lang (nakatala sa PROJECT.md)
  audio/             ← voice over at music (ignored sa git)
  screenshots/       ← progress screenshots (ignored sa git)
  renders/           ← drafts at final MP4 (ignored sa git)
```
Ang laman ng mga umiiral na folder (hal. `IDSC-Promotional-Video/Clips-Recording/`, `tiktok-reference-video/`) ay **read-only**: huwag i-rename, i-edit, o burahin. Ilagay ang output sa `renders/` o `audio/`.

## Pipeline
```
new-project → PROJECT.md (brief + shot list; ipakita ang plano sa user)
  → blender-scene (kada shot: save .blend → code → screenshot → tingnan)
  → blender-render --draft (mababang samples, pang-check)
  → tts-voiceover --draft (Edge, libre)
  → clip-edit (dugtungin ang renders + clips, i-resize, ilagay ang audio, i-normalize)
  → ipakita sa user → final (render --final, at paid TTS kung OK ang user)
  → i-update ang PROJECT.md
```
Requirements check: `uv run --python 3.12 tools/check.py`. Install: `docs/SETUP.md`.

## Rules
- **Wika:** Tagalog sa explanations at docs. Panatilihing English ang technical terms (render, keyframe, shader, sample rate).
- **Laging mag-save ng .blend bago magpatakbo ng Blender code** (MCP `execute_blender_code` o script). Kung bagong file, i-save muna sa `<Project>/blender/<pangalan>.blend`.
- **Walang gastos nang walang OK ng user:** bayad na API (ElevenLabs, Azure na lampas free tier, AI 3D o image generation gaya ng Hyper3D, Meshy, Tripo, at Premium ng MCP for Blender), bayad na assets, o bayad na model. Sabihin ang presyo o tantiya bago humingi ng OK.
- **Assets:** orihinal (gawa sa Blender, o mula sa user na may karapatan) o **CC0** lang (hal. Poly Haven). Itala ang bawat asset sa `PROJECT.md → Assets at credits` (pinagmulan, lisensya, credit). Huwag kumopya ng copyrighted na characters, logo, o music.
- **Privacy (public ang GitHub repo):**
  - Walang totoong personal info sa demo (pangalan, numero, address, email). Sample data lang.
  - Huwag isulat sa `MEMORY.md`, `PROJECT.md`, o anumang naka-commit na file ang pangalan ng may-ari ng laptop, pangalan ng mga estudyante o tao sa clips, o mga path na may pangalan ng tao. Gamitin ang `%USERPROFILE%` o `~`.
  - Huwag i-commit ang clip, larawan, o screenshot na may mukha o pangalan ng tao.
  - Huwag i-print, i-commit, o i-share ang `.env` o kahit anong API key.
- **Git:** huwag mag-push nang hindi sinasabi ng user. Bago mag-push, ipakita ang `git status` at `git diff --stat`. Kapag may `.blend` na lampas 50 MB, huwag i-commit; sabihin sa user.
- **Magtanong bago mag-install** ng kahit ano (programs, Python packages, Blender add-ons).
- Windows ang laptop. Lagyan ng quotes ang paths na may space o panaklong (hal. `"Crim1 (1).mp4"`).

## 🪶 Lite mode
Para sa mahihinang model, walang vision, o kapag sinabi ng user na "Lite mode":
- **Maliliit na hakbang:** isang object, isang material, o isang camera move kada tool call o script. Huwag sumulat ng mahabang script nang sabay-sabay.
- **Pagkatapos ng bawat hakbang:** mag-save ng .blend, at kumuha ng screenshot (`get_viewport_screenshot` sa MCP, o `tools/blender_render.py --still`) sa `<Project>/screenshots/`. Kung hindi mo kayang tingnan ang images, ipatingin sa user at hintayin ang sagot.
- Gamitin ang ready-made commands sa skills; huwag mag-imbento ng bagong Blender API calls. Kapag may error, basahin ang buong error at ayusin ang isang bagay lang bago umulit.
- Isulat agad sa `PROJECT.md` ang progress pagkatapos ng bawat shot, para kaya itong ituloy ng ibang agent.
