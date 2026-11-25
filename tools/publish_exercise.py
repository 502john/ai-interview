"""Publish one of your exercises (me/) to the shareable library (library/).

    python3 -I tools/publish_exercise.py <name> [--force]

Reads   me/exercises/<name>/  (git repo; only `main` is published, never attempt branches)
        me/keys/<name>/       (interviewer_notes.md, hidden/, exercise.json, key.json)
Writes  library/<name>/repo.bundle   git bundle of main
        library/<name>/TICKET.md     if the ticket is git-excluded rather than committed
        library/<name>/exercise.json public, spoiler-free metadata
        library/<name>/key.tar.gz    answer key with personal run data removed

Personal data removed from the notes: the title is normalized, the Status and Milestones lines (replaced with blank
templates), any "## Focus ..." section (aimed at one candidate's weak spots), and the body of
"## Log". The script refuses to publish if an absolute home path or the local user name remains.
"""

from __future__ import annotations

import getpass
import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_PARTS = {"__pycache__", ".pytest_cache", ".DS_Store"}
SKIP_SUFFIXES = {".zip", ".pyc"}
HEADER_KEYS = re.compile(r"^(Milestones|Format|Repo|Recommended|Files|Ticket|Hidden|Verified|Skip|Oracle|In these notes)\b")
STATUS_TEMPLATE = "Status: not yet run (library copy). Update this line when an attempt starts or ends."
MILESTONES_TEMPLATE = "Milestones: start · repro · first hypothesis · root cause named · first fix · hidden green"


def sanitize_notes(text: str, meta: dict) -> str:
    out: list[str] = []
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines[0] = f"# PRIVATE answer key: {meta['task_id']} ({meta['name']}), {meta['format']}, {meta['difficulty']}"
    i, in_header, section = 0, True, None
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            in_header = False
            section = line
            if line.startswith("## Focus"):
                i += 1
                while i < len(lines) and not lines[i].startswith("## "):
                    i += 1
                continue
            out.append(line)
            if line.startswith("## Log"):
                out.append("")
                break
            i += 1
            continue
        if in_header and line.startswith("Status:"):
            out.append(STATUS_TEMPLATE)
            i += 1
            while i < len(lines) and lines[i].strip() and not HEADER_KEYS.match(lines[i]):
                i += 1
            continue
        if in_header and line.startswith("Milestones:"):
            out.append(MILESTONES_TEMPLATE)
            i += 1
            continue
        out.append(line)
        i += 1
    if section is None or not any(l.startswith("## Log") for l in out):
        out += ["", "## Log", ""]
    return "\n".join(out).rstrip() + "\n"


def leaks(text: str) -> list[str]:
    found = []
    home = str(Path.home())
    if home in text:
        found.append(home)
    user = getpass.getuser()
    if re.search(rf"/{re.escape(user)}/|/Users/|/home/", text):
        found.append("absolute user path")
    return found


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    if len(args) != 1:
        print(__doc__)
        return 2
    name = args[0]
    repo, key, lib = ROOT / "me/exercises" / name, ROOT / "me/keys" / name, ROOT / "library" / name
    for need in (repo / ".git", key / "interviewer_notes.md", key / "exercise.json", key / "key.json"):
        if not need.exists():
            print(f"missing {need.relative_to(ROOT)}")
            return 1
    if lib.exists() and not force:
        print(f"library/{name} exists; pass --force to replace it")
        return 1
    lib.mkdir(parents=True, exist_ok=True)

    subprocess.run(["git", "-C", str(repo), "bundle", "create", str(lib / "repo.bundle"), "main"],
                   check=True, capture_output=True)
    tracked = subprocess.run(["git", "-C", str(repo), "ls-files", "TICKET.md"],
                             check=True, capture_output=True, text=True).stdout.strip()
    if not tracked and (repo / "TICKET.md").exists():
        (lib / "TICKET.md").write_text((repo / "TICKET.md").read_text())

    meta = json.loads((key / "exercise.json").read_text())
    problems: list[str] = []
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for path in sorted(key.rglob("*")):
            rel = path.relative_to(key)
            if path.is_dir() or SKIP_PARTS & set(rel.parts) or path.suffix in SKIP_SUFFIXES:
                continue
            if rel.as_posix() == "exercise.json":
                continue
            data = path.read_bytes()
            if rel.as_posix() == "interviewer_notes.md":
                data = sanitize_notes(data.decode(), meta).encode()
            try:
                problems += [f"{rel}: {leak}" for leak in leaks(data.decode())]
            except UnicodeDecodeError:
                pass
            info = tarfile.TarInfo(rel.as_posix())
            info.size, info.mode, info.mtime = len(data), path.stat().st_mode & 0o777, 0
            tar.addfile(info, io.BytesIO(data))
    problems += [f"exercise.json: {leak}" for leak in leaks(json.dumps(meta))]
    if problems:
        print("refusing to publish, personal paths found:\n  " + "\n  ".join(problems))
        return 1
    (lib / "key.tar.gz").write_bytes(buf.getvalue())
    (lib / "exercise.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"published library/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
