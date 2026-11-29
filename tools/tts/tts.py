# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["edge-tts>=7.0"]
# ///
"""Voice over para sa workspace. Edge TTS (libre) sa draft; Azure o ElevenLabs sa final (may key + OK ng user).

    uv run tools/tts/tts.py voices
    uv run tools/tts/tts.py say "Magandang araw!" --voice blessica --out E-LIKAS-Video/audio/test.mp3
    uv run tools/tts/tts.py script E-LIKAS-Video/voiceover.txt --dry-run
    uv run tools/tts/tts.py script E-LIKAS-Video/voiceover.txt                       # draft (Edge)
    uv run tools/tts/tts.py script E-LIKAS-Video/voiceover.txt --final --provider azure --approved-cost

voiceover.txt: isang segment kada linya. "# ..." ay comment.
    01 | blessica | Ito ang E-LIKAS, isang *evacuation* system.
    02 | angelo   | Simple lang gamitin.
    Linya na walang "|" = text lang (auto-number, --voice ang boses).

Output (script): <Project>/audio/<provider>/NN.mp3, manifest.json (haba at simula ng bawat segment),
at captions.srt (orihinal na text, hindi ang respelling). Ang simula ay sunud-sunod na may --gap na pagitan.

Bigkas: tools/tts/pronunciation.json (+ <Project>/pronunciation.json kung meron) para sa Edge at Azure.
Hindi ginagalaw ang text para sa ElevenLabs. Ang *asterisk* ay tinatanggal bago basahin.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VOICES = {"blessica": "fil-PH-BlessicaNeural", "angelo": "fil-PH-AngeloNeural",
          "rosa": "en-PH-RosaNeural", "james": "en-PH-JamesNeural"}
# kbps ng output ng bawat provider (CBR mp3) para makuha ang haba mula sa laki ng file, walang ffprobe
KBPS = {"edge": 48, "azure": 96, "elevenlabs": 128}
AZURE_FORMAT = "audio-24khz-96kbitrate-mono-mp3"
ELEVEN_FORMAT = "mp3_44100_128"
ELEVEN_MODEL = "eleven_multilingual_v2"


# ── helpers ──────────────────────────────────────────────────────────────
def load_env() -> None:
    f = ROOT / ".env"
    if not f.is_file():
        return
    for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$", line)
        if m and not line.lstrip().startswith("#") and m.group(2):
            os.environ.setdefault(m.group(1), m.group(2).strip('"').strip("'"))


def load_pron(project: Path | None) -> dict[str, str]:
    pron: dict[str, str] = {}
    for p in [HERE / "pronunciation.json"] + ([project / "pronunciation.json"] if project else []):
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            pron.update({k: v for k, v in data.items() if not k.startswith("_")})
    return pron


def spoken(text: str, pron: dict[str, str], provider: str) -> str:
    s = text.replace("*", "")
    if provider == "elevenlabs":
        return s
    for word in sorted(pron, key=len, reverse=True):  # mahaba muna (E-LIKAS bago LIKAS)
        s = re.sub(rf"(?<![\w-]){re.escape(word)}(?![\w-])", pron[word], s)
    return s


def voice_id(name: str) -> str:
    return VOICES.get(name.lower(), name)


def mp3_seconds(path: Path, provider: str) -> float:
    return round(path.stat().st_size * 8 / (KBPS[provider] * 1000), 3)


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# ── providers ────────────────────────────────────────────────────────────
async def edge_say(text: str, voice: str, out: Path, rate: str, pitch: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    with out.open("wb") as f:
        async for chunk in comm.stream():
            if chunk.get("type") == "audio":
                f.write(chunk["data"])
    if out.stat().st_size == 0:
        raise RuntimeError("Walang audio mula sa Edge TTS (internet? tamang voice?)")


def azure_say(text: str, voice: str, out: Path, rate: str) -> None:
    key, region = os.environ.get("AZURE_SPEECH_KEY"), os.environ.get("AZURE_SPEECH_REGION")
    if not (key and region):
        raise SystemExit("❌ Walang AZURE_SPEECH_KEY o AZURE_SPEECH_REGION sa .env (tingnan ang .env.example).")
    lang = "-".join(voice.split("-")[:2])
    ssml = (f"<speak version='1.0' xml:lang='{lang}'><voice name='{voice}'>"
            f"<prosody rate='{rate}'>{escape(text)}</prosody></voice></speak>")
    req = urllib.request.Request(
        f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1", data=ssml.encode("utf-8"),
        headers={"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
                 "X-Microsoft-OutputFormat": AZURE_FORMAT, "User-Agent": "tzc-ai-blender-tts"})
    http_write(req, out, "Azure")


def eleven_say(text: str, voice: str, out: Path) -> None:
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise SystemExit("❌ Walang ELEVENLABS_API_KEY sa .env.")
    vid = voice if voice not in VOICES.values() else os.environ.get("ELEVENLABS_VOICE_ID")
    if not vid:
        raise SystemExit("❌ Walang ElevenLabs voice ID: ilagay sa --voice o ELEVENLABS_VOICE_ID sa .env.")
    body = json.dumps({"text": text, "model_id": ELEVEN_MODEL}).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format={ELEVEN_FORMAT}", data=body,
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    http_write(req, out, "ElevenLabs")


def http_write(req: urllib.request.Request, out: Path, name: str) -> None:
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            out.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        raise SystemExit(f"❌ {name} HTTP {e.code}: {detail}")


def synth(provider: str, text: str, voice: str, out: Path, rate: str, pitch: str) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    if provider == "edge":
        asyncio.run(edge_say(text, voice, out, rate, pitch))
    elif provider == "azure":
        azure_say(text, voice, out, rate)
    else:
        eleven_say(text, voice, out)


# ── commands ─────────────────────────────────────────────────────────────
def parse_script(path: Path, default_voice: str) -> list[dict]:
    segs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 3:
            sid, voice, text = parts[0], parts[1] or default_voice, "|".join(parts[2:])
        else:
            sid, voice, text = f"{len(segs) + 1:02d}", default_voice, line
        segs.append({"id": sid, "voice": voice, "text": text})
    if not segs:
        raise SystemExit(f"❌ Walang segment sa {path}")
    return segs


def guard_cost(a, chars: int) -> None:
    if a.provider == "edge":
        return
    print(f"💰 {a.provider}: {chars} characters ang ipapadala.")
    if a.provider == "azure":
        print("   Azure F0 (libre): hanggang 0.5M characters kada buwan; lampas doon, bayad (S0).")
    else:
        print("   ElevenLabs: binabawas sa credits ng plan mo (bayad; ang Free plan ay walang commercial license).")
    if not a.approved_cost:
        raise SystemExit("⛔ Hindi itinuloy. Ipakita muna sa user ang script at ang bilang na ito. Kapag OK na siya, "
                         "idagdag ang --approved-cost.")


def cmd_voices(_a) -> None:
    for k, v in VOICES.items():
        print(f"{k:9s} {v}")
    print("\nIbang Edge voices: uv run --with edge-tts edge-tts --list-voices")


def cmd_say(a) -> None:
    load_env()
    out = Path(a.out)
    pron = load_pron(None)
    text = spoken(a.text, pron, a.provider)
    guard_cost(a, len(text))
    if a.dry_run:
        print(f"[dry-run] {a.provider} {voice_id(a.voice)}: {text}")
        return
    synth(a.provider, text, voice_id(a.voice), out, a.rate, a.pitch)
    print(f"✅ {out} ({mp3_seconds(out, a.provider):.1f}s)")


def cmd_script(a) -> None:
    load_env()
    src = Path(a.file).resolve()
    project = src.parent
    pron = load_pron(project)
    segs = parse_script(src, a.voice)
    for s in segs:
        s["spoken"] = spoken(s["text"], pron, a.provider)
    guard_cost(a, sum(len(s["spoken"]) for s in segs))
    out_dir = project / "audio" / a.provider
    if a.dry_run:
        for s in segs:
            print(f"{s['id']} [{voice_id(s['voice'])}] {s['spoken']}")
        print(f"\n[dry-run] {len(segs)} segment, {sum(len(s['spoken']) for s in segs)} characters -> {out_dir}")
        return
    t = 0.0
    for s in segs:
        out = out_dir / f"{s['id']}.mp3"
        cache = out.with_suffix(".txt")
        key = f"{voice_id(s['voice'])}|{a.rate}|{a.pitch}|{s['spoken']}"
        if not (out.is_file() and cache.is_file() and cache.read_text(encoding="utf-8") == key):
            synth(a.provider, s["spoken"], voice_id(s["voice"]), out, a.rate, a.pitch)
            cache.write_text(key, encoding="utf-8")
            print(f"🔊 {out.name}")
        else:
            print(f"♻️  {out.name} (cache)")
        s.update(file=out.name, start=round(t, 3), duration=mp3_seconds(out, a.provider))
        t += s["duration"] + a.gap
    manifest = {"provider": a.provider, "gap": a.gap, "total": round(t - a.gap, 3), "segments": segs}
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    srt = "\n".join(f"{i}\n{srt_time(s['start'])} --> {srt_time(s['start'] + s['duration'])}\n{s['text'].replace('*', '')}\n"
                    for i, s in enumerate(segs, 1))
    (out_dir / "captions.srt").write_text(srt, encoding="utf-8")
    print(f"\n✅ {len(segs)} segment, {manifest['total']:.1f}s -> {out_dir} (manifest.json, captions.srt)")
    print("👉 Pagdugtungin gamit ang clip-edit skill (ffmpeg), o i-import sa Blender VSE gamit ang manifest.json.")


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("voices").set_defaults(fn=cmd_voices)
    for name, fn in (("say", cmd_say), ("script", cmd_script)):
        p = sub.add_parser(name)
        p.add_argument("text" if name == "say" else "file")
        if name == "say":
            p.add_argument("--out", required=True)
        p.add_argument("--voice", default="blessica", help="blessica, angelo, rosa, james, o buong voice name / ElevenLabs ID")
        p.add_argument("--provider", choices=("edge", "azure", "elevenlabs"), default="edge")
        p.add_argument("--final", action="store_true", help="final mode (kailangan ng --provider azure|elevenlabs)")
        p.add_argument("--approved-cost", action="store_true", help="OK na ng user ang gastos (Azure/ElevenLabs)")
        p.add_argument("--rate", default="+0%", help="hal. -10%% (mas mabagal)")
        p.add_argument("--pitch", default="+0Hz", help="Edge lang, hal. +5Hz")
        p.add_argument("--gap", type=float, default=0.3, help="segundo sa pagitan ng segments (script)")
        p.add_argument("--dry-run", action="store_true", help="ipakita lang ang babasahin; walang audio, walang bayad")
        p.set_defaults(fn=fn)
    a = ap.parse_args()
    if getattr(a, "final", False) and a.provider == "edge":
        print("ℹ️  --final na walang --provider: Edge pa rin (libre). Para sa Azure/ElevenLabs: --provider azure|elevenlabs")
    a.fn(a)


if __name__ == "__main__":
    main()
