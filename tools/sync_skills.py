"""Kopyahin ang skills/ papunta sa .claude/skills/ at .agents/skills/.

    uv run --python 3.12 tools/sync_skills.py           # kopyahin (at burahin ang sobra sa targets)
    uv run --python 3.12 tools/sync_skills.py --check   # i-report lang; exit 1 kapag hindi naka-sync

Iisang source of truth: skills/. GENERATED ang mga target: huwag i-edit nang direkta.
Kinokopya (hindi symlink) para gumana sa Windows nang walang admin o Developer Mode.
  .claude/skills/  -> Claude Code
  .agents/skills/  -> Codex CLI, OpenCode, Gemini CLI, at iba pang agents na sumusunod sa Agent Skills standard
Stdlib lang ang gamit, kaya gumagana rin sa kahit anong Python 3.10+.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "skills"
TARGETS = (".claude/skills", ".agents/skills")
TEXT = re.compile(r"\.(md|txt|json|jsonc|ya?ml|py|sh|toml|svg|html|css)$", re.I)
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def note(src_rel: str) -> str:
    return (f"<!-- GENERATED mula sa {src_rel} ng tools/sync_skills.py. Huwag i-edit dito: "
            f"i-edit ang {src_rel}, tapos patakbuhin ang: uv run --python 3.12 tools/sync_skills.py -->")


def expected(rel: str, data: bytes) -> bytes:
    """Text: LF line endings; .md: may GENERATED note pagkatapos ng YAML frontmatter."""
    if not TEXT.search(rel):
        return data
    s = data.decode("utf-8").replace("\r\n", "\n")
    if rel.lower().endswith(".md"):
        n = note(f"{SOURCE}/{rel}")
        m = re.match(r"^---\n[\s\S]*?\n---\n", s)
        s = f"{m.group(0)}{n}\n{s[m.end():]}" if m else f"{n}\n\n{s}"
    return s.encode("utf-8")


def walk(d: Path) -> list[str]:
    if not d.is_dir():
        return []
    return sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file())


def validate(src: Path, skills: set[str]) -> list[str]:
    problems = []
    for skill in sorted(skills):
        f = src / skill / "SKILL.md"
        if not f.is_file():
            problems.append(f"{SOURCE}/{skill}/: walang SKILL.md")
            continue
        text = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        fm = re.match(r"^---\n([\s\S]*?)\n---\n", text)
        body = fm.group(1) if fm else ""
        name = (re.search(r"^name:\s*(.+)$", body, re.M) or [None, None])[1]
        desc = (re.search(r"^description:\s*(.+)$", body, re.M) or [None, None])[1]
        if (name or "").strip() != skill:
            problems.append(f"{SOURCE}/{skill}/SKILL.md: dapat 'name: {skill}' (kapareho ng folder), nakita: {name}")
        if not NAME_RE.match(skill) or len(skill) > 64:
            problems.append(f"{SOURCE}/{skill}: lowercase, numbers, at gitling lang ang pangalan (max 64)")
        if not desc:
            problems.append(f"{SOURCE}/{skill}/SKILL.md: walang description")
        elif len(desc.strip()) > 1024:
            problems.append(f"{SOURCE}/{skill}/SKILL.md: lampas 1024 characters ang description")
    return problems


def main() -> int:
    check = "--check" in sys.argv[1:]
    src = ROOT / SOURCE
    if not src.is_dir():
        print(f"❌ Walang {SOURCE}/ (ito ang source of truth ng skills).")
        return 1
    src_files = walk(src)
    skills = {f.split("/")[0] for f in src_files if "/" in f}
    stray = [f for f in src_files if "/" not in f]
    problems = validate(src, skills) + [f"{SOURCE}/{f}: file sa labas ng skill folder" for f in stray]
    if problems:
        print("❌ May problema sa skills (Agent Skills standard):")
        for p in problems:
            print(f"   - {p}")
        return 1

    drift = 0
    for target in TARGETS:
        tdir = ROOT / target
        tfiles = set(walk(tdir))
        changed = []
        for rel in src_files:
            if "/" not in rel:
                continue
            want = expected(rel, (src / rel).read_bytes())
            tpath = tdir / rel
            has = tpath.read_bytes() if rel in tfiles else None
            tfiles.discard(rel)
            if has is not None and (has.replace(b"\r\n", b"\n") if TEXT.search(rel) else has) == want:
                continue
            changed.append(f"{'luma' if has is not None else 'wala'}: {target}/{rel}")
            if not check:
                tpath.parent.mkdir(parents=True, exist_ok=True)
                tpath.write_bytes(want)
        for rel in sorted(tfiles):  # nasa target pero wala na sa source
            changed.append(f"sobra: {target}/{rel}")
            if not check:
                (tdir / rel).unlink()
        if not check and tdir.is_dir():
            for d in sorted((p for p in tdir.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
                if not any(d.iterdir()):
                    d.rmdir()
        drift += len(changed)
        if changed:
            print(f"{'❌ Hindi naka-sync' if check else '🔄 In-update'}: {target}/ ({len(changed)} file)")
            for c in changed:
                print(f"   - {c}")
        else:
            print(f"✅ {target}/ naka-sync sa {SOURCE}/ ({len(skills)} skills)")

    if check and drift:
        print("\n👉 Patakbuhin ang: uv run --python 3.12 tools/sync_skills.py   (tapos i-commit ang skills/, .claude/skills/, .agents/skills/)")
        return 1
    if not check and drift:
        print("\n✅ Tapos. I-commit ang skills/, .claude/skills/, at .agents/skills/ nang sabay.")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # emoji sa Windows console
    except Exception:
        pass
    sys.exit(main())
