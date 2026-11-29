"""Requirements check ng workspace.

    uv run --python 3.12 tools/check.py

Tinitingnan: Python 3.12 (uv), uv, Blender, ffmpeg/ffprobe, git at SSH deploy key, Blender MCP
(addon, port 9876, at config ng Claude Code / Codex / OpenCode), .env, mga .blend na lampas 50 MB,
at kung naka-sync ang skills. Walang ini-install o binabago. Stdlib lang.
Ang home folder ay ipinapakita bilang "~" (para walang username kapag kinopya ang output).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()
BLEND_LIMIT_MB = 50
results: list[tuple[str, str, str]] = []  # (status, item, detalye)


def short(p: object) -> str:
    s = str(p)
    h = str(HOME)
    return "~" + s[len(h):] if s.lower().startswith(h.lower()) else s


def add(status: str, item: str, detail: str = "") -> None:
    results.append((status, item, detail))


def run(cmd: list[str], timeout: int = 30) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL,
                           encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, ""
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def env_file() -> dict[str, str]:
    out: dict[str, str] = {}
    f = ROOT / ".env"
    if f.is_file():
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$", line)
            if m and not line.lstrip().startswith("#"):
                out[m.group(1)] = m.group(2).strip('"').strip("'")
    return out


def find_blender(env: dict[str, str]) -> Path | None:
    for c in (os.environ.get("BLENDER_EXE"), env.get("BLENDER_EXE"), shutil.which("blender")):
        if c and Path(c).is_file():
            return Path(c)
    cands = []
    for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("ProgramFiles(x86)", "")):
        if base:
            cands += Path(base).glob("Blender Foundation/Blender*/blender.exe")
    cands += Path(HOME).glob("AppData/Local/Programs/Blender*/blender.exe")
    def ver(p: Path):
        m = re.search(r"(\d+)\.(\d+)", p.parent.name)
        return (int(m[1]), int(m[2])) if m else (0, 0)
    return max(cands, key=ver) if cands else None


def check_python() -> None:
    v = sys.version_info
    here = f"{v.major}.{v.minor}.{v.micro}"
    if (v.major, v.minor) == (3, 12):
        add("ok", "Python 3.12", f"{here} (ito ang nagpapatakbo ng check)")
        return
    code, out = run(["uv", "python", "find", "3.12"])  # hindi nagda-download
    if code == 0 and out.strip():
        add("ok", "Python 3.12 (uv)", short(out.strip().splitlines()[-1]))
    else:
        add("fail", "Python 3.12 (uv)", f"wala. Install: uv python install 3.12   (tumatakbo ngayon: {here})")


def check_uv() -> None:
    code, out = run(["uv", "--version"])
    add("ok" if code == 0 else "fail", "uv", out.strip() if code == 0 else "wala. Tingnan ang docs/SETUP.md")


def check_blender(env: dict[str, str]) -> Path | None:
    exe = find_blender(env)
    if not exe:
        add("fail", "Blender", "hindi nahanap. I-install ang Blender, o ilagay ang path sa BLENDER_EXE (.env)")
        return None
    code, out = run([str(exe), "--version"], timeout=90)
    line = next((l for l in out.splitlines() if l.startswith("Blender ")), "").strip()
    add("ok" if code == 0 and line else "warn", "Blender", f"{line or 'hindi mabasa ang version'}  [{short(exe)}]")
    if not shutil.which("blender"):
        add("info", "Blender sa PATH", "wala (OK lang; ginagamit ng tools ang path sa itaas o ang BLENDER_EXE)")
    return exe


def check_ffmpeg() -> None:
    local = Path(os.environ.get("LOCALAPPDATA", HOME / "AppData/Local"))
    for tool in ("ffmpeg", "ffprobe"):
        code, out = run([tool, "-version"])
        if code == 0:
            add("ok", tool, out.splitlines()[0][:80])
            continue
        # Bagong winget install: nasa disk na pero luma pa ang PATH ng terminal na ito
        hit = next(iter(local.glob(f"Microsoft/WinGet/Packages/Gyan.FFmpeg*/*/bin/{tool}.exe")), None)
        if hit:
            code, out = run([str(hit), "-version"])
            add("warn", tool, f"{out.splitlines()[0][:60] if code == 0 else 'naka-install'}, pero wala pa sa PATH ng "
                              "terminal na ito: isara at buksan ulit ang terminal / VS Code")
        else:
            add("fail", tool, "wala. Install: winget install --id Gyan.FFmpeg -e   (tingnan ang docs/SETUP.md)")


def check_git() -> None:
    code, out = run(["git", "--version"])
    add("ok" if code == 0 else "fail", "git", out.strip() or "wala")
    if not (ROOT / ".git").is_dir():
        add("warn", "git repo", "hindi pa git repo ang workspace")
        return
    _, name = run(["git", "-C", str(ROOT), "config", "--local", "user.name"])
    add("ok" if name.strip() else "warn", "git local identity",
        name.strip() or "walang local user.name (gagamitin ang global ng laptop)")
    _, remote = run(["git", "-C", str(ROOT), "remote", "get-url", "origin"])
    add("ok" if remote.strip() else "info", "git remote origin", remote.strip() or "wala pa")
    key = HOME / ".ssh" / "tzc_ai_blender_deploy_ed25519"
    cfg = HOME / ".ssh" / "config"
    has_host = cfg.is_file() and "github-tzc-ai-blender" in cfg.read_text(encoding="utf-8", errors="replace")
    add("ok" if key.is_file() and has_host else "warn", "SSH deploy key",
        f"{short(key)}{'' if key.is_file() else ' (wala)'}; Host alias sa ~/.ssh/config: {'meron' if has_host else 'wala'}")


def read_json(p: Path) -> object:
    try:
        text = p.read_text(encoding="utf-8")
        text = re.sub(r"^\s*//.*$", "", text, flags=re.M)  # jsonc comments (simple)
        return json.loads(text)
    except Exception:
        return None


def has_blender(obj: object) -> bool:
    return isinstance(obj, dict) and any("blender" in k.lower() for k in obj)


def check_mcp(blender_exe: Path | None) -> None:
    # Claude Code: user/local scope sa ~/.claude.json, project scope sa .mcp.json
    where = []
    cj = read_json(HOME / ".claude.json")
    if isinstance(cj, dict):
        if has_blender(cj.get("mcpServers")):
            where.append("user")
        for path, proj in (cj.get("projects") or {}).items():
            if Path(path).resolve() == ROOT and has_blender((proj or {}).get("mcpServers")):
                where.append("local")
    if has_blender((read_json(ROOT / ".mcp.json") or {}).get("mcpServers") if (ROOT / ".mcp.json").is_file() else None):
        where.append("project (.mcp.json)")
    add("ok" if where else "fail", "Blender MCP: Claude Code",
        ", ".join(where) if where else "wala. Tingnan ang docs/AI-AGENTS.md (claude mcp add ...)")

    # Codex
    where = []
    for p in (HOME / ".codex" / "config.toml", ROOT / ".codex" / "config.toml"):
        if p.is_file() and re.search(r"^\[mcp_servers\.[^\]]*blender", p.read_text(encoding="utf-8", errors="replace"), re.M | re.I):
            where.append(short(p))
    add("ok" if where else "warn", "Blender MCP: Codex", ", ".join(where) or "wala (optional). Tingnan ang docs/AI-AGENTS.md")

    # OpenCode
    where = []
    for p in (HOME / ".config/opencode/opencode.json", HOME / ".config/opencode/opencode.jsonc",
              ROOT / "opencode.json", ROOT / "opencode.jsonc", ROOT / ".opencode/opencode.json"):
        cfg = read_json(p) if p.is_file() else None
        mcp = (cfg or {}).get("mcp") if isinstance(cfg, dict) else None
        if isinstance(mcp, dict) and (has_blender(mcp) or has_blender(mcp.get("servers"))):
            where.append(short(p))
    oc = shutil.which("opencode")
    add("ok" if where else ("warn" if oc else "info"), "Blender MCP: OpenCode",
        ", ".join(where) or ("wala (optional)" if oc else "hindi naka-install ang OpenCode (optional)"))

    # Addon sa Blender (ang server package ay kinukuha ng uvx sa unang takbo ng agent)
    addon = None
    if blender_exe:
        m = re.search(r"(\d+\.\d+)", blender_exe.parent.name)
        appdata = Path(os.environ.get("APPDATA", HOME / "AppData/Roaming")) / "Blender Foundation" / "Blender"
        bases = [appdata / m[1]] if m else list(appdata.glob("*"))
        for b in bases:
            for pat in ("scripts/addons/blender_mcp*", "scripts/addons/*mcp*", "extensions/*/*mcp*"):
                hit = next(iter(b.glob(pat)), None)
                if hit:
                    addon = hit
                    break
    add("ok" if addon else "fail", "Blender MCP addon",
        short(addon) if addon else "wala. Install: uvx --python 3.12 mcp-for-blender install-addon (tingnan ang docs/SETUP.md)")
    try:
        with socket.create_connection(("127.0.0.1", 9876), timeout=1):
            add("ok", "Blender MCP port 9876", "bukas (naka-Start ang MCP server sa Blender)")
    except OSError:
        add("info", "Blender MCP port 9876", "sarado (normal kapag hindi bukas ang Blender o hindi pa naka-Start)")


def check_env(env: dict[str, str]) -> None:
    if not (ROOT / ".env").is_file():
        add("info", ".env", "wala (OK: Edge TTS lang ang magagamit; libre)")
        return
    have = [k for k in ("AZURE_SPEECH_KEY", "ELEVENLABS_API_KEY") if env.get(k)]
    add("ok", ".env", f"may keys: {', '.join(have) or 'wala'} (hindi ipinapakita ang values)")


def check_blends() -> None:
    big, count = [], 0
    for p in ROOT.rglob("*.blend"):
        if any(part in (".git", "renders") for part in p.parts):
            continue
        count += 1
        mb = p.stat().st_size / 1_048_576
        if mb > BLEND_LIMIT_MB:
            big.append(f"{p.relative_to(ROOT).as_posix()} ({mb:.0f} MB)")
    if big:
        add("warn", f".blend > {BLEND_LIMIT_MB} MB", "huwag i-commit; sabihin sa user: " + "; ".join(big))
    else:
        add("ok", ".blend files", f"{count} file, lahat < {BLEND_LIMIT_MB} MB")


def check_skills() -> None:
    code, out = run([sys.executable, str(ROOT / "tools" / "sync_skills.py"), "--check"])
    add("ok" if code == 0 else "fail", "skills sync",
        "naka-sync" if code == 0 else "hindi naka-sync: uv run --python 3.12 tools/sync_skills.py")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    env = env_file()
    check_python()
    check_uv()
    exe = check_blender(env)
    check_ffmpeg()
    check_git()
    check_mcp(exe)
    check_env(env)
    check_blends()
    check_skills()

    icon = {"ok": "✅", "warn": "⚠️ ", "fail": "❌", "info": "ℹ️ "}
    width = max(len(r[1]) for r in results)
    print("TZC AI Blender: requirements check\n")
    for st, item, detail in results:
        print(f"{icon[st]} {item.ljust(width)}  {detail}")
    fails = sum(1 for r in results if r[0] == "fail")
    warns = sum(1 for r in results if r[0] == "warn")
    print(f"\n{'✅ Handa na' if not fails else f'❌ {fails} kulang'}"
          f"{f' (⚠️  {warns} babala)' if warns else ''}. Install instructions: docs/SETUP.md, docs/AI-AGENTS.md")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
