# Setup (Windows)

Para sa bagong laptop o kulang na install. Tingnan muna kung ano ang meron:
```powershell
uv run --python 3.12 tools/check.py      # o: python tools/check.py (kahit anong Python 3.10+)
```
Ang kasalukuyang estado ng laptop na ito ay nasa `MEMORY.md`. **AI agents: magtanong muna sa user bago patakbuhin ang anumang install sa ibaba.**

## 1. uv (Python manager)
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
Isara at buksan ulit ang terminal. Check: `uv --version`.

## 2. Python 3.12 (sa uv lang)
Ang system Python (hal. 3.15) ay masyadong bago para sa ilang packages (hal. ang Blender MCP server at mga dependency nito). Ang uv ang mag-iingat ng sarili nitong 3.12, at hindi nito ginagalaw ang system Python.
```powershell
uv python install 3.12
uv python find 3.12
```
Lahat ng tools ay pinapatakbo gamit ang `uv run --python 3.12 ...`. Ang `tools/tts/tts.py` ay may sariling `requires-python` at dependency (`edge-tts`), kaya sapat na ang `uv run tools/tts/tts.py ...`. Kukunin ng uv ang `edge-tts` sa unang takbo (kailangan ng internet).

## 3. Blender
- I-download ang LTS sa <https://www.blender.org/download/> (libre, GPL). Naka-install sa laptop na ito: 5.2 LTS.
- Kusang hinahanap ng `tools/check.py` ang `C:\Program Files\Blender Foundation\Blender *\blender.exe`. Kung iba ang lokasyon, ilagay sa `.env`: `BLENDER_EXE=D:\...\blender.exe`.
- Optional: idagdag ang folder ng Blender sa PATH para `blender` na lang ang itatype.

## 4. ffmpeg
```powershell
winget install --id Gyan.FFmpeg -e
```
Isara at buksan ulit ang terminal (pati ang VS Code), tapos `ffmpeg -version`. Kung walang winget: i-download ang "release essentials" sa <https://www.gyan.dev/ffmpeg/builds/>, i-extract (hal. `C:\ffmpeg`), at idagdag ang `C:\ffmpeg\bin` sa PATH.

> May sariling ffmpeg sa loob ang Blender para sa MP4 render, kaya gumagana ang **blender-render** kahit walang ffmpeg. Ang **clip-edit** at ang pagdugtong ng audio ang nangangailangan ng system ffmpeg.

## 5. Blender MCP (para makontrol ng AI ang Blender)
Dalawang bahagi: ang **addon** sa loob ng Blender, at ang **MCP server** na pinapatakbo ng AI agent.

1. **Addon:**
   ```powershell
   $env:DISABLE_TELEMETRY = "true"
   uvx --python 3.12 mcp-for-blender install-addon
   ```
   Kung manual: i-download ang `addon.py` mula sa <https://github.com/ahujasid/mcp-for-blender>. Sa Blender: **Edit → Preferences → Add-ons → Install…** (o i-drag ang file), tapos i-enable ang **"Interface: MCP for Blender"**. Sa addon preferences, i-uncheck ang telemetry consent.
2. **Simulan sa Blender:** sa 3D Viewport, pindutin ang **N** → tab na **MCP for Blender** → **Start MCP Server**. Port 9876 sa localhost.
3. **Idagdag sa AI agent:** sa Claude Code, naka-configure na ito sa `.mcp.json` (i-approve lang sa unang bukas ng `claude`). Para sa ibang agents: tingnan ang [AI-AGENTS.md](AI-AGENTS.md).
4. Check: `uv run --python 3.12 tools/check.py` (Blender MCP addon, port 9876, at agent configs).

Mga tala:
- **Smart App Control** (Windows 11) ay puwedeng mag-block sa `uvx` launcher (OS error 4551). Ang ayos ayon sa README ng project: `py -m pip install mcp-for-blender`, at sa agent config gamitin ang `py -m blender_mcp` imbes na `uvx mcp-for-blender`.
- Walang authentication ang socket ng addon. Huwag itong buksan sa labas ng localhost.
- May bayad na "Premium" features ang MCP for Blender (AI 3D generation). Huwag gamitin nang walang OK.

## 6. Git at SSH (para sa repo na ito)
- Local identity lang (hindi ginagalaw ang global config ng laptop):
  ```bash
  git config --local user.name "<github-username>"
  git config --local user.email "<github-username>@users.noreply.github.com"
  ```
- Deploy key para sa iisang repo lang, at Host alias sa `~/.ssh/config` (nakatala sa `MEMORY.md`):
  ```
  Host github-tzc-ai-blender
    HostName github.com
    User git
    IdentityFile ~/.ssh/tzc_ai_blender_deploy_ed25519
    IdentitiesOnly yes
  ```
  Remote: `git@github-tzc-ai-blender:<owner>/<repo>.git`. Test: `ssh -T git@github-tzc-ai-blender`.

## 7. Optional
- **.env:** kopyahin ang `.env.example` → `.env` para sa Azure o ElevenLabs keys. Hindi ito naka-commit.
- **AI agents:** [AI-AGENTS.md](AI-AGENTS.md).
- Pagkatapos ng anumang install, i-update ang table sa `MEMORY.md` (walang username sa paths).
