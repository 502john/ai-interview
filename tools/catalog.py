"""Exercise catalog: list the library, show what has been practiced, suggest something new.

    python3 -I tools/catalog.py list            # library exercises (spoiler-free)
    python3 -I tools/catalog.py check           # validate every exercise.json / key.json
    python3 -I tools/catalog.py suggest         # unused formats, domains, bug classes (spoiler-free)
    python3 -I tools/catalog.py index           # rewrite library/README.md from exercise.json files
    python3 -I tools/catalog.py json            # everything public as one JSON document

Sources (all paths relative to the repo root):
  .claude/skills/mock-interview/genres.json   vocabulary (difficulty, domains, bug classes, traits)
  .claude/skills/mock-interview/formats/*.md  format ids     platforms/*.md  platform ids
  library/<name>/exercise.json                public metadata, safe to show the candidate
  me/keys/<name>/exercise.json                public metadata of an exercise not yet published
  me/keys/<name>/key.json                     private: bugs and traits (never printed by `list`)
  me/progress/attempts.json                   private: the user's attempts
`suggest` counts bug classes from private keys but prints only the classes NOT yet used, so it never
reveals what an existing exercise contains.
"""

from __future__ import annotations

import json
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude/skills/mock-interview"
LIBRARY = ROOT / "library"
ME = ROOT / "me"

REQUIRED = {"schema", "name", "title", "format", "platform", "profile", "round", "difficulty",
            "language", "domain", "problem_family", "task_id", "minutes", "added"}


def load(path: Path):
    return json.loads(path.read_text())


def genres() -> dict:
    g = load(SKILL / "genres.json")
    g["formats"] = sorted(p.stem for p in (SKILL / "formats").glob("*.md"))
    g["platforms"] = ["local"] + sorted(p.stem for p in (SKILL / "platforms").glob("*.md"))
    return g


def exercises() -> list[dict]:
    """Public metadata from the library plus any of the user's own exercises not yet published."""
    found = {}
    for path in sorted(LIBRARY.glob("*/exercise.json")):
        found[path.parent.name] = load(path) | {"_source": "library"}
    for path in sorted((ME / "keys").glob("*/exercise.json")):
        found.setdefault(path.parent.name, load(path) | {"_source": "me"})
    return list(found.values())


def private_key(name: str) -> dict | None:
    local = ME / "keys" / name / "key.json"
    if local.exists():
        return load(local)
    packed = LIBRARY / name / "key.tar.gz"
    if packed.exists():
        with tarfile.open(packed) as tar:
            try:
                return json.load(tar.extractfile("key.json"))
            except KeyError:
                return None
    return None


def attempts() -> list[dict]:
    path = ME / "progress" / "attempts.json"
    return load(path) if path.exists() else []


def check() -> int:
    g, problems = genres(), []
    for ex in exercises():
        name = ex.get("name", "?")
        missing = REQUIRED - ex.keys()
        if missing:
            problems.append(f"{name}: missing {sorted(missing)}")
        for field, vocab in (("format", g["formats"]), ("platform", g["platforms"]),
                             ("difficulty", g["difficulty"]), ("domain", g["domains"])):
            if ex.get(field) not in vocab:
                problems.append(f"{name}: {field} '{ex.get(field)}' not in vocabulary")
        key = private_key(name)
        if key is None:
            problems.append(f"{name}: no key.json")
            continue
        for bug in key.get("bugs", []):
            if bug.get("class") not in g["bug_classes"]:
                problems.append(f"{name}: bug class '{bug.get('class')}' not in genres.json")
        for trait in key.get("traits", []):
            if trait not in g["traits"]:
                problems.append(f"{name}: trait '{trait}' not in genres.json")
    print("\n".join(problems) or f"ok: {len(exercises())} exercises")
    return 1 if problems else 0


def table(rows: list[dict]) -> str:
    head = "| Exercise | Format | Platform | Round | Difficulty | Domain | Problem family | Task |\n|---|---|---|---|---|---|---|---|\n"
    return head + "\n".join(
        f"| `{e['name']}` | {e['format']} | {e['platform']} | {e['round']} | {e['difficulty']} | "
        f"{e['domain']} | {e['problem_family']} | {e['task_id']}: {e['title']} |"
        for e in rows
    )


def list_cmd() -> None:
    done = {a["exercise"] for a in attempts()}
    for e in exercises():
        mark = "done" if e["name"] in done else "new "
        print(f"{mark}  {e['name']:<16} {e['format']:<15} {e['difficulty']:<9} {e['domain']:<16} {e['problem_family']}")


def suggest() -> None:
    g, exs = genres(), exercises()
    done = {a["exercise"] for a in attempts()}
    used_classes = set()
    for e in exs:
        key = private_key(e["name"]) or {}
        used_classes |= {b.get("class") for b in key.get("bugs", [])}

    def unused(field: str, vocab) -> list[str]:
        return sorted(set(vocab) - {e[field] for e in exs})

    print("Formats with no exercise yet:   ", ", ".join(unused("format", g["formats"])) or "(none)")
    print("Platforms with no exercise yet: ", ", ".join(unused("platform", g["platforms"])) or "(none)")
    print("Domains with no exercise yet:   ", ", ".join(unused("domain", g["domains"])) or "(none)")
    print("Bug classes never used:         ", ", ".join(sorted(set(g["bug_classes"]) - used_classes)) or "(none)")
    print("Problem families already used:  ", ", ".join(sorted({e["problem_family"] for e in exs})))
    new = [e["name"] for e in exs if e["name"] not in done]
    print("Library exercises not attempted:", ", ".join(new) or "(none)")


def index() -> None:
    rows = sorted(exercises(), key=lambda e: (e["format"], e["round"], e["name"]))
    rows = [e for e in rows if e["_source"] == "library"]
    text = (
        "# Exercise library\n\n"
        "Generated by `python3 -I tools/catalog.py index` from each `exercise.json`. No spoilers here: bug\n"
        "classes and traps live in each exercise's `key.tar.gz`.\n\n"
        "Install one with `sh tools/install_exercise.sh <name>`, or ask Claude to run it.\n\n"
        + table(rows) + "\n"
    )
    (LIBRARY / "README.md").write_text(text)
    print(f"wrote library/README.md ({len(rows)} exercises)")


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        list_cmd()
    elif cmd == "check":
        return check()
    elif cmd == "suggest":
        suggest()
    elif cmd == "index":
        index()
    elif cmd == "json":
        public = [{k: v for k, v in e.items() if not k.startswith("_")} for e in exercises()]
        print(json.dumps({"genres": genres(), "exercises": public}, indent=2))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
