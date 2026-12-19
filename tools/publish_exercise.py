"""Publish one of your exercises (me/) to the shareable library (library/).

    python3 -I tools/publish_exercise.py <name> [--force]

Reads   me/exercises/<name>/  (git repo; only `main` is published, never attempt branches)
        me/keys/<name>/       (interviewer_notes.md, hidden/, exercise.json, key.json, handout/)
Writes  library/<name>/repo.bundle   git bundle of main
        library/<name>/TICKET.md     if the ticket is git-excluded rather than committed
        library/<name>/tickets/      likewise, for multi-ticket rounds (one file per ticket)
        library/<name>/exercise.json public, spoiler-free metadata
        library/<name>/key.tar.gz    answer key with personal run data removed

Personal data removed from the notes: the title is normalized, the Status and Milestones lines (replaced with blank
templates), any "## Focus ..." section (aimed at one candidate's weak spots), and the body of
"## Log". Before writing anything, it scans the key, the ticket, every file on main and every
commit's author and message for machine paths (home, temp and scratch dirs, Claude project dirs)
and for your OS user name, git name and git email. If it finds any, it refuses and writes nothing.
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
SKIP_PARTS = {"__pycache__", ".pytest_cache", ".DS_Store", "handout"}
SKIP_SUFFIXES = {".zip", ".pyc"}
HEADER_KEYS = re.compile(r"^(Milestones|Format|Repo|Recommended|Files|Ticket|Hidden|Verified|Skip|Oracle|In these notes)\b")
ATTEMPT_STATE = re.compile(r"\b(?:\w+ sitting|on your branch|attempt_\d+|(?:is|are) (?:done|fixed) and|tickets? remain(?:s|ing)?)\b", re.I)
STATUS_TEMPLATE = "Status: not yet run (library copy). Update this line when an attempt starts or ends."
MILESTONES_TEMPLATE = "Milestones: start · repro · first hypothesis · root cause named · first fix · hidden green"


def milestone_labels(line: str) -> str:
    """Keep the exercise's milestone names, drop the times and remarks recorded during a run."""
    labels = []
    for part in re.split(r"\s*[·/]\s*", line.split(":", 1)[1]):
        label = re.split(r"\s+(?:@|~?\d{1,2}:\d{2}|\(|-(?:\s|$))|\s*;", part.strip(), maxsplit=1)[0].strip(" -")
        label = re.sub(r"^\(fill in\)\s*|\s+(?:none|n/a|skipped|not attempted)$", "", label, flags=re.I)
        if re.match(r"[A-Za-z]", label):  # drop leftovers such as "51)"
            labels.append(label)
    return "Milestones: " + " · ".join(labels) if labels else MILESTONES_TEMPLATE


def sanitize_notes(text: str, meta: dict) -> str:
    out: list[str] = []
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines[0] = f"# PRIVATE answer key: {meta['task_id']} ({meta['name']}), {'+'.join(meta['tasks'])}, {meta['size']}, {meta['difficulty']}"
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
            out.append(milestone_labels(line))
            i += 1
            continue
        out.append(line)
        i += 1
    if section is None or not any(l.startswith("## Log") for l in out):
        out += ["", "## Log", ""]
    return "\n".join(out).rstrip() + "\n"


PATH_PATTERNS = re.compile(
    r"/Users/|/home/|/private/(?:tmp|var)/|/var/folders/|\bclaude-\d+\b|-Users-|\.claude/projects|[A-Za-z]:\\\\Users"
)


def identifiers() -> list[str]:
    """Things that identify the person publishing: OS user name, git name (and its parts), git email."""
    ids = {getpass.getuser()}
    for key in ("user.name", "user.email"):
        value = subprocess.run(["git", "config", key], capture_output=True, text=True).stdout.strip()
        if value:
            ids.add(value)
            if key == "user.name":
                ids |= {part for part in value.split() if len(part) >= 3}
    return sorted(i for i in ids if i)


def leaks(text: str, ids: list[str]) -> list[str]:
    found = []
    match = PATH_PATTERNS.search(text)
    if match:
        found.append(f"machine path near {text[max(0, match.start() - 20):match.end() + 20]!r}")
    for ident in ids:
        if re.search(rf"(?<![A-Za-z0-9]){re.escape(ident)}(?![A-Za-z0-9])", text, re.I):
            found.append(f"identifier {ident!r}")
    return found


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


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

    ids = identifiers()
    meta = json.loads((key / "exercise.json").read_text())
    problems: list[str] = [f"exercise.json: {leak}" for leak in leaks(json.dumps(meta), ids)]

    # Everything that goes into the bundle: every commit's authors, messages and content, and every file on main.
    problems += [f"repo commits: {leak}" for leak in leaks(git(repo, "log", "main", "--format=%an%n%ae%n%cn%n%ce%n%B"), ids)]
    # The bundle carries every commit, so content deleted before main is still published. Scan all of it.
    history = subprocess.run(["git", "-C", str(repo), "log", "-p", "main", "--format="], check=True, capture_output=True).stdout
    problems += [f"repo history: {leak}" for leak in leaks(history.decode(errors="replace"), ids)]
    for path in git(repo, "ls-tree", "-r", "--name-only", "main").splitlines():
        try:
            text = subprocess.run(["git", "-C", str(repo), "show", f"main:{path}"], check=True, capture_output=True).stdout.decode()
        except UnicodeDecodeError:
            continue
        problems += [f"repo {path}: {leak}" for leak in leaks(text, ids)]
    # Hand-outs (TICKET.md, or tickets/ with one file per ticket) come only from the canonical copy in
    # me/keys/<name>/handout/, written once at build time. Never from the exercise folder: a run or a
    # retry may have rewritten the copy there.
    canon = key / "handout"
    handouts: dict[str, str] = {}
    if not canon.is_dir() or not any(canon.rglob("*.md")):
        problems.append(f"no canonical hand-out in me/keys/{name}/handout/ (TICKET.md or tickets/)")
    for path in sorted(canon.rglob("*.md")) if canon.is_dir() else []:
        rel = path.relative_to(canon).as_posix()
        handouts[rel] = path.read_text()
        problems += [f"handout {rel}: {leak}" for leak in leaks(handouts[rel], ids)]
        for m in ATTEMPT_STATE.finditer(handouts[rel]):
            problems.append(f"handout {rel}: describes a practice attempt ({m.group(0)!r}); fix the canonical hand-out")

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
                problems += [f"key {rel}: {leak}" for leak in leaks(data.decode(), ids)]
            except UnicodeDecodeError:
                pass
            info = tarfile.TarInfo(rel.as_posix())
            info.size, info.mode, info.mtime = len(data), path.stat().st_mode & 0o777, 0
            tar.addfile(info, io.BytesIO(data))
    if problems:
        print("refusing to publish; nothing was written. Personal data found:\n  " + "\n  ".join(problems))
        return 1

    lib.mkdir(parents=True, exist_ok=True)
    git(repo, "bundle", "create", str(lib / "repo.bundle"), "main")
    for rel, text in handouts.items():
        (lib / rel).parent.mkdir(parents=True, exist_ok=True)
        (lib / rel).write_text(text)
    (lib / "key.tar.gz").write_bytes(buf.getvalue())
    (lib / "exercise.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"published library/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
