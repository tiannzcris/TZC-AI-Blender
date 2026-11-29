---
name: new-project
description: Gumawa ng bagong video project folder mula sa _template/ (PROJECT.md na may brief, shot list, assets at credits, status log, at folders na blender/ scripts/ assets/ audio/ screenshots/ renders/). Use when the user wants to start a new video, "bagong project", or when an existing project folder has no PROJECT.md.
---
<!-- GENERATED mula sa skills/new-project/SKILL.md ng tools/sync_skills.py. Huwag i-edit dito: i-edit ang skills/new-project/SKILL.md, tapos patakbuhin ang: uv run --python 3.12 tools/sync_skills.py -->

# New project

## Mga hakbang
1. **Pangalan ng folder:** maikli, walang space, may gitling (hal. `Barangay-Safety-Video`). Itanong kung hindi sinabi.
2. Patakbuhin:
   ```bash
   uv run --python 3.12 tools/new_project.py "Barangay-Safety-Video" --title "Barangay Safety Video"
   ```
   - Bagong folder: kinokopya ang buong `_template/`.
   - Umiiral na folder (hal. may clips na): dinadagdag lang ang **kulang** (PROJECT.md, subfolders). Walang binubura o pinapalitan.
   - Kung wala pang Python 3.12 sa uv at ayaw pang mag-install ng user: `python tools/new_project.py ...` (stdlib lang ito).
3. **Interview:** itanong lang ang kulang para sa *Brief* (layunin, audience, haba, format 1920x1080 o 1080x1920, platform, wika, boses, style, music, deadline). Isulat agad sa `PROJECT.md`.
4. **Shot list:** gumawa ng draft (isang row kada shot: haba, visual, camera, voice over o text, source). **Ipakita sa user at hintayin ang OK** bago gumawa sa Blender.
5. Kung may raw clips ang user, ilista sa `PROJECT.md` ayon sa grupo at bilang lang. **Huwag isulat ang pangalan ng tao** (kahit nasa filename), at huwag i-commit ang clips.
6. Idagdag sa *Status log* ang nagawa at ang susunod na hakbang.

## Rules
- Public ang repo: walang totoong pangalan, walang path na may username, at walang personal info sa `PROJECT.md`.
- Ang *Assets at credits* ay pinupunan habang nagdadagdag ng asset (pinagmulan, lisensya, credit). Orihinal o CC0 lang.
- Kapag kopya ang hiling (hal. "gayahin ang TikTok na ito"), gayahin lang ang **style at pacing**. Huwag kopyahin ang music, logo, characters, o graphics.
