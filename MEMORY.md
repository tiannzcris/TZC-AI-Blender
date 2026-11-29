# MEMORY: workspace memory

Basahin ito sa simula ng bawat session. Isulat dito ang mga desisyon at natutunan na pang-**buong workspace** (hindi pang-isang project; iyon ay sa `PROJECT.md`).

⚠️ Public ang repo. **Walang pangalan ng tao, walang path na may username** (gamitin ang `%USERPROFILE%` o `~`), walang API key.

## Laptop setup (na-check 2026-11-29)
| Tool | Bersyon | Lokasyon / tala |
|---|---|---|
| Windows | 11 Home | |
| Blender | 5.2 | `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (wala sa PATH; hinahanap ito ng `tools/check.py`) |
| uv | 0.13.10 | `%USERPROFILE%\.local\bin\uv.exe` |
| Python (system) | 3.15.2 | Masyadong bago para sa ilang packages. **Gamitin ang Python 3.12 sa uv** (`uv run --python 3.12 ...`) |
| Python 3.12 (uv) | 3.12 | Naka-install na sa uv (`%APPDATA%\uv\python\cpython-3.12-...`) |
| Blender MCP addon | naka-install | `%APPDATA%\Blender Foundation\Blender\5.2\scripts\addons\blender_mcp.py`. I-check sa Preferences kung naka-enable |
| ffmpeg | wala pa | Tingnan ang `docs/SETUP.md` |
| Node.js | naka-install | Hindi kailangan ng workspace |
| Git | 2.51 | Ang global identity ay sa may-ari ng laptop. **Local identity lang ang gamit ng repo na ito** |
| Claude Code | 2.1.332 | Wala pang Blender MCP |
| Codex CLI | 0.172.0 | Wala pang Blender MCP |
| OpenCode | wala | |

## Mga desisyon
- 2026-11-29: Pattern mula sa TZC Video Studio. Ang `skills/` ang iisang source, at kinokopya ito sa `.claude/skills/` at `.agents/skills/` ng `tools/sync_skills.py`.
- 2026-11-29: Python stdlib ang mga tool (walang Node), at pinapatakbo gamit ang `uv run --python 3.12`. Ang `tools/tts/tts.py` lang ang may dependency (`edge-tts`, inline script metadata), at kusa itong kinukuha ng uv.
- 2026-11-29: Blender MCP: `mcp-for-blender` (dating `blender-mcp`), gamit ang `uvx --python 3.12 mcp-for-blender` at `DISABLE_TELEMETRY=true`. Port 9876 sa localhost. Hindi binago ang user-level configs ng mga agent sa laptop na ito; nasa `docs/AI-AGENTS.md` ang instructions.
- 2026-11-29: Git remote ay `git@github-tzc-ai-blender:tiannzcris/TZC-AI-Blender.git`. Ang SSH Host alias ay gumagamit ng deploy key `~/.ssh/tzc_ai_blender_deploy_ed25519` (para sa repo na ito lang). Public ang repo.
- 2026-11-29: Hindi naka-commit ang video, audio, renders, at screenshots (`.gitignore`). Ang `.blend` ay naka-commit kapag mas maliit sa 50 MB.

## Natutunan (problema → solusyon)
- (wala pa)
