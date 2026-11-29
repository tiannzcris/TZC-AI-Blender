# AI agents: Blender MCP at mga model

Pare-pareho ang instructions para sa lahat ng agent: `AGENTS.md` (pointer ang `CLAUDE.md` at `GEMINI.md`), at ang skills sa `.claude/skills/` at `.agents/skills/` (generated mula sa `skills/`).

> Na-check ang docs noong **2026-11-29**. Nagbabago ang mga presyo at command. Kapag may error, tingnan ang mga link sa dulo.

## Aling agent, at may bayad ba?
| Agent | App | Model | Gastos | Tala |
|---|---|---|---|---|
| **Claude Code** | Libre i-install | Claude (Anthropic) | **Bayad**: Claude Pro/Max subscription o API credits | Pinakamahusay sa mahahabang task at sa pagtingin ng screenshots. Basa nito ang `CLAUDE.md` at `.claude/skills/` |
| **Codex CLI** | Libre i-install | OpenAI | Kasama sa ChatGPT plan (may limits ayon sa plan), o API key (bayad kada token) | Basa nito ang `AGENTS.md` at `.agents/skills/` |
| **OpenCode** | **Libre** (open source) | Kahit anong provider | Depende sa model: may **libreng** models sa OpenCode Zen (limitadong panahon), mura ang **DeepSeek** (pay-as-you-go), o sarili mong key | Basa nito ang `AGENTS.md` at `.agents/skills/`. Gamitin ang **Lite mode** sa mahihinang model |
| Gemini CLI / Antigravity | Libre i-install | Gemini | May libreng tier gamit ang Google account (may limits) | Basa nito ang `GEMINI.md` → `AGENTS.md` |

Mga libre sa workspace na ito mismo: Blender, ffmpeg, uv, Edge TTS, Poly Haven (CC0). Ang bayad lang ay ang model ng agent mo at ang optional na final TTS o AI 3D generation (**laging may OK ng user**).

## Blender MCP server
Package: **`mcp-for-blender`** (dating `blender-mcp`; gumagana pa rin ang lumang pangalan). Ang addon ay dapat naka-install at naka-**Start MCP Server** sa Blender (tingnan ang [SETUP.md](SETUP.md) seksyon 5).

Iisang command para sa lahat ng agent:
```
uvx --python 3.12 mcp-for-blender        # env: DISABLE_TELEMETRY=true
```
Ang `--python 3.12` ay para hindi gamitin ng uv ang system Python 3.15 (masyadong bago). Kung bina-block ng Smart App Control ang `uvx`, palitan ng `py -m blender_mcp` (tingnan ang SETUP.md).

Default na koneksyon: `BLENDER_HOST=localhost`, `BLENDER_PORT=9876`.

---

### Claude Code
**Naka-configure na ito sa repo:** ang `.mcp.json` sa root (project scope, naka-commit) ay may `blender` server na may `DISABLE_TELEMETRY=true`. Gumagana ito saanmang PC i-clone, at kahit sa subfolder buksan ang Claude Code (na-test: root at `E-LIKAS-Video/`). Hindi nito ginagalaw ang config ng account.
1. Buksan ang `claude` sa folder na ito. Sa unang beses, **i-approve** ang `blender` server (o `/mcp` sa loob ng Claude Code).
2. `claude mcp get blender` → dapat `Scope: Project config` at hindi na "Pending approval".
3. Kung na-reject mo: `claude mcp reset-project-choices`, tapos buksan ulit ang `claude`.

Alternatibo (hindi ginagamit dito), para sa sariling PC:
```bash
claude mcp add -s user --env DISABLE_TELEMETRY=true --transport stdio blender -- uvx --python 3.12 mcp-for-blender
claude mcp list            # dapat "blender: ... ✔ Connected" (kapag bukas ang Blender at naka-Start ang server)
```
- Ang `--` ang naghihiwalay sa options ng Claude (`-s`, `--env`, `--transport`) at sa command ng server. Maglagay ng ibang option (hal. `--transport stdio`) sa pagitan ng `--env` at ng pangalang `blender`.
- **Scopes:** `-s user` = lahat ng projects ng Windows user na ito. `-s local` (default) = itong folder lang, para sa iyo lang. `-s project` = isusulat sa `.mcp.json` sa repo, at magtatanong ang Claude Code bago ito gamitin.
- ⚠️ **Hiram na laptop?** Ang `-s user` ay nagbabago ng config ng account ng may-ari ng laptop. Mas malinis ang `-s local` (o `-s project`) kung para sa workspace na ito lang.
- Tanggalin: `claude mcp remove blender -s user`.

### Codex CLI
CLI:
```bash
codex mcp add blender --env DISABLE_TELEMETRY=true -- uvx --python 3.12 mcp-for-blender
codex mcp list
```
O i-edit ang `~/.codex/config.toml` (user) o ang `.codex/config.toml` sa repo (project; gumagana lang sa **trusted** projects):
```toml
[mcp_servers.blender]
command = "uvx"
args = ["--python", "3.12", "mcp-for-blender"]
startup_timeout_sec = 60   # unang takbo: nagda-download pa ang uvx (default 10)

[mcp_servers.blender.env]
DISABLE_TELEMETRY = "true"
```
Para i-off nang hindi binubura: `enabled = false`.

### OpenCode
I-install: tingnan ang <https://opencode.ai/docs/> (hal. `npm i -g opencode-ai`; magtanong muna bago mag-install).

CLI:
```bash
opencode mcp add blender --env DISABLE_TELEMETRY=true -- uvx --python 3.12 mcp-for-blender
```
O sa `opencode.json` (project: sa root ng repo; global: `~/.config/opencode/opencode.json`):
```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "blender": {
        "type": "local",
        "command": ["uvx", "--python", "3.12", "mcp-for-blender"],
        "environment": { "DISABLE_TELEMETRY": "true" }
      }
    }
  }
}
```
- `"environment"` ang key (hindi `"env"`). Para i-off: `"disabled": true`.
- May lumang format sa ibang guides (`"mcp": {"blender": {...}, "enabled": true}` na walang `servers`). Ang nasa itaas ang kasalukuyang format ayon sa OpenCode docs.

#### DeepSeek o ibang model sa OpenCode
1. **Libreng subok (OpenCode Zen):** sa OpenCode, `/connect` → piliin ang OpenCode provider → `/models`. May mga model na libre nang limitadong panahon (hal. `opencode/deepseek-v4.1-flash-free`). Pay-as-you-go ang iba (may processing fee kada credit purchase).
2. **Sariling DeepSeek API key** (pay-as-you-go, mura; kumuha sa <https://platform.deepseek.com>): `/connect` → hanapin ang **DeepSeek** → i-paste ang key → `/models`. Kung wala ang DeepSeek sa listahan, idagdag bilang OpenAI-compatible provider sa `opencode.json`:
   ```json
   {
     "$schema": "https://opencode.ai/config.json",
     "providers": {
       "deepseek": {
         "name": "DeepSeek",
         "env": ["DEEPSEEK_API_KEY"],
         "package": "@opencode/ai/providers/openai-compatible",
         "settings": { "baseURL": "https://api.deepseek.com" },
         "models": {
           "deepseek-flash": { "name": "DeepSeek Flash" },
           "deepseek-v4-pro": { "name": "DeepSeek V4 Pro" }
         }
       }
     }
   }
   ```
   Ilagay ang key sa environment variable na `DEEPSEEK_API_KEY` (hindi sa naka-commit na file).
3. **Ibang model:** `/connect` (Anthropic, OpenAI, Google, OpenRouter, local na Ollama, at iba pa). Format ng model ID: `provider/model`.

Presyo ng DeepSeek API (per 1M tokens, tingnan ang kasalukuyan sa <https://api-docs.deepseek.com/quick_start/pricing/>): `deepseek-flash` mga $0.15–0.30 input at $0.60–1.20 output; `deepseek-v4-pro` mga $0.66–1.32 input at $1.98–3.96 output. Mas mura nang kalahati sa off-peak hours.

**Tip para sa DeepSeek at maliliit na model:** sabihin sa simula ang "Gamitin ang Lite mode" (tingnan ang `AGENTS.md`). Kung walang vision ang model, hindi nito makikita ang `get_viewport_screenshot`; ikaw ang titingin at magsasabi.

---

## Check
```bash
uv run --python 3.12 tools/check.py
```
Ipinapakita nito kung naka-configure ang Blender MCP sa Claude Code, Codex, at OpenCode, kung naka-install ang addon, at kung bukas ang port 9876.

## Mga source (na-check 2026-11-29)
- MCP for Blender: <https://github.com/ahujasid/mcp-for-blender>
- Claude Code MCP: <https://code.claude.com/docs/en/mcp>
- Codex MCP: <https://developers.openai.com/codex/mcp>
- OpenCode MCP: <https://opencode.ai/docs/mcp-servers/>, providers: <https://opencode.ai/docs/providers/>, config: <https://opencode.ai/docs/config/>, Zen: <https://opencode.ai/docs/zen/>
- DeepSeek API: <https://api-docs.deepseek.com/>
