"""Gumawa ng bagong video project mula sa _template/.

    uv run --python 3.12 tools/new_project.py "My-Video" [--title "My Video"]

- Bagong folder: kinokopya ang buong _template/ (PROJECT.md + blender/ scripts/ assets/ audio/ screenshots/ renders/).
- Umiiral na folder: dinadagdag lang ang mga KULANG (PROJECT.md at subfolders). Walang binubura o pinapalitan.
"""
from __future__ import annotations

import argparse
import datetime as dt
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "_template"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", help="Pangalan ng folder, hal. E-LIKAS-Video (walang space ang mas mainam)")
    ap.add_argument("--title", help="Title sa PROJECT.md (default: pangalan ng folder)")
    a = ap.parse_args()

    if any(c in a.name for c in '\\/:*?"<>|') or a.name.startswith((".", "_")):
        print(f"❌ Hindi puwedeng pangalan ng folder: {a.name}")
        return 1
    dest = ROOT / a.name
    title = a.title or a.name.replace("-", " ")
    today = dt.date.today().isoformat()
    added = []

    for src in sorted(TEMPLATE.rglob("*")):
        rel = src.relative_to(TEMPLATE)
        out = dest / rel
        if src.is_dir():
            if not out.exists():
                out.mkdir(parents=True)
                added.append(f"{rel.as_posix()}/")
            continue
        if out.exists():
            continue
        # .gitkeep lang kapag walang laman ang folder (para hindi madumihan ang umiiral na folder)
        if src.name == ".gitkeep" and out.parent.exists() and any(out.parent.iterdir()):
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        if src.name == "PROJECT.md":
            text = src.read_text(encoding="utf-8").replace("{{TITLE}}", title).replace("{{DATE}}", today)
            out.write_text(text, encoding="utf-8", newline="\n")
        else:
            shutil.copy2(src, out)
        added.append(rel.as_posix())

    if not added:
        print(f"✅ Kumpleto na ang {a.name}/ (walang idinagdag).")
    else:
        print(f"✅ {a.name}/: idinagdag ang {len(added)} item:")
        for x in added:
            print(f"   + {x}")
        print(f"\n👉 Susunod: punan ang {a.name}/PROJECT.md (brief at shot list) kasama ang user.")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
