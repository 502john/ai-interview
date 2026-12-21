"""Exercise catalog: list the library, show what has been practiced, suggest something new.

    python3 -I tools/catalog.py list            # library exercises (spoiler-free)
    python3 -I tools/catalog.py check           # validate every exercise.json / key.json and the session log
    python3 -I tools/catalog.py suggest         # unused tasks, domains, bug classes (spoiler-free)
    python3 -I tools/catalog.py index           # rewrite library/README.md from exercise.json files
    python3 -I tools/catalog.py json            # published exercises as one JSON document (--include-private adds me/)
    python3 -I tools/catalog.py site [out]      # build the library page (default _site/index.html) and catalog.json beside it
    python3 -I tools/catalog.py site --demo 30  # same, padded with 30 fake exercises to test layout at scale

Sources (all paths relative to the repo root):
  .claude/skills/mock-interview/genres.json   vocabulary (rounds, sizes, difficulty, fix, domains, bug classes, traits)
  .claude/skills/mock-interview/tasks/*.md    task ids        platforms/*.md  platform ids
  library/<name>/exercise.json                public metadata, safe to show the candidate
  me/keys/<name>/exercise.json                public metadata of an exercise not yet published
  me/keys/<name>/key.json                     private: bugs and traits (never printed by `list`)
  me/progress/sessions.jsonl                  the user's session log: one JSON object per line, append-only
`suggest` counts bug classes from private keys but prints only the classes NOT yet used, so it never
reveals what an existing exercise contains.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude/skills/mock-interview"
LIBRARY = ROOT / "library"
ME = ROOT / "me"
SESSIONS = ME / "progress" / "sessions.jsonl"

# exercise.json, schema 2
REQUIRED = {"schema", "name", "long_name", "title", "round", "tasks", "size", "difficulty", "platform",
            "profile", "language", "domain", "problem_family", "task_id", "minutes", "version", "added"}

# One line of sessions.jsonl, schema 1. Only shareable facts: no prose, no transcript text.
SESSION_REQUIRED = {"schema", "at", "exercise", "version", "attempt", "drill", "tasks", "size", "difficulty",
                    "score", "rubric", "minutes", "hints", "hidden", "fix", "explained_back", "transcript"}
AT = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}([+-]\d{2}:\d{2})?)?$")
HIDDEN = re.compile(r"^\d+/\d+")
# Same rule as publish_exercise.py: hand-outs must be the original, not a retry's rewrite.
ATTEMPT_STATE = re.compile(r"\b(?:\w+ sitting|on your branch|attempt_\d+|(?:is|are) (?:done|fixed) and|tickets? remain(?:s|ing)?)\b", re.I)
RUBRIC_LINE = re.compile(r"^([A-Z][^.]*?) \.{2,} ?(\d+)")


def load(path: Path):
    return json.loads(path.read_text())


def genres() -> dict:
    g = load(SKILL / "genres.json")
    g["tasks"] = sorted(p.stem for p in (SKILL / "tasks").glob("*.md"))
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


def packed_key(name: str) -> dict | None:
    packed = LIBRARY / name / "key.tar.gz"
    if not packed.exists():
        return None
    with tarfile.open(packed) as tar:
        try:
            return json.load(tar.extractfile("key.json"))
        except KeyError:
            return None


def private_key(name: str) -> dict | None:
    local = ME / "keys" / name / "key.json"
    return load(local) if local.exists() else packed_key(name)


def rubrics() -> list[dict]:
    """Every rubric block in interviewer.md and tasks/*.md, as {category: max points}."""
    found = []
    for path in [SKILL / "interviewer.md", *sorted((SKILL / "tasks").glob("*.md"))]:
        cur = {}
        for line in path.read_text().splitlines():
            m = RUBRIC_LINE.match(line.strip())
            if m:
                cur[m.group(1).strip()] = int(m.group(2))
            elif cur:
                found.append(cur)
                cur = {}
    return found


def sessions() -> list[dict]:
    if not SESSIONS.exists():
        return []
    return [json.loads(line) for line in SESSIONS.read_text().splitlines() if line.strip()]


def check_exercise(ex: dict, g: dict) -> list[str]:
    name, problems = ex.get("name", "?"), []
    missing = REQUIRED - ex.keys()
    if missing:
        problems.append(f"{name}: missing {sorted(missing)}")
    for field, vocab in (("round", g["rounds"]), ("size", g["sizes"]), ("platform", g["platforms"]),
                         ("difficulty", g["difficulty"]), ("domain", g["domains"])):
        if ex.get(field) not in vocab:
            problems.append(f"{name}: {field} '{ex.get(field)}' not in vocabulary")
    tasks = ex.get("tasks")
    if not isinstance(tasks, list) or not tasks or any(t not in g["tasks"] for t in tasks):
        problems.append(f"{name}: tasks {tasks!r} must be a non-empty list of files in tasks/")
    if not isinstance(ex.get("version"), int) or ex.get("version", 0) < 1:
        problems.append(f"{name}: version must be an integer >= 1")
    keys = []
    if (ME / "keys" / name / "key.json").exists():
        keys.append(("local key", load(ME / "keys" / name / "key.json")))
    if ex.get("_source") == "library":
        for f in [LIBRARY / name / "TICKET.md", *sorted((LIBRARY / name / "tickets").glob("*.md"))]:
            if f.is_file():
                for m in ATTEMPT_STATE.finditer(f.read_text()):
                    problems.append(f"{name}: {f.relative_to(LIBRARY)} describes a practice attempt ({m.group(0)!r})")
        packed = packed_key(name)
        if packed is None:
            problems.append(f"{name}: library key.tar.gz is missing or has no key.json")
        else:
            keys.append(("published key", packed))
    if not keys:
        return problems + [f"{name}: no key.json"]
    for label, key in keys:
        for bug in key.get("bugs", []):
            if bug.get("class") not in g["bug_classes"]:
                problems.append(f"{name} ({label}): bug class '{bug.get('class')}' not in genres.json")
        for trait in key.get("traits", []):
            if trait not in g["traits"]:
                problems.append(f"{name} ({label}): trait '{trait}' not in genres.json")
    return problems


def check_sessions(g: dict) -> list[str]:
    problems, last, seen = [], "", set()
    known = {e["name"]: e for e in exercises()}
    known_rubrics = rubrics()
    is_int = lambda v, lo: isinstance(v, int) and not isinstance(v, bool) and v >= lo
    for i, s in enumerate(sessions(), 1):
        where = f"sessions.jsonl line {i}"
        bad = lambda msg: problems.append(f"{where}: {msg}")
        missing, extra = SESSION_REQUIRED - s.keys(), s.keys() - SESSION_REQUIRED
        if missing or extra:
            bad(f"missing {sorted(missing)} extra {sorted(extra)}")
            continue
        try:
            if not AT.match(str(s["at"])):
                raise ValueError
            when = datetime.fromisoformat(s["at"])
            if when.date() > datetime.now().date():
                bad(f"at {s['at']} is in the future")
        except ValueError:
            bad(f"at {s['at']!r} is not a real YYYY-MM-DD or YYYY-MM-DDTHH:MM[+HH:MM]")
        else:
            if s["at"][:16] < last[:16]:
                bad("out of order (append sessions in time order)")
            last = max(last, s["at"])
        ex = known.get(s["exercise"])
        if ex is None:
            bad(f"exercise {s['exercise']!r} is not in the catalog")
        elif not is_int(s["version"], 1) or s["version"] > ex["version"]:
            bad(f"version {s['version']!r} must be 1..{ex['version']}")
        if not is_int(s["attempt"], 1):
            bad("attempt must be an integer >= 1")
        elif (s["exercise"], s["attempt"]) in seen:
            bad(f"duplicate attempt {s['attempt']} of {s['exercise']}")
        seen.add((s["exercise"], s["attempt"]))
        if not isinstance(s["drill"], bool) or s["explained_back"] not in (True, False, None):
            bad("drill must be true/false; explained_back true/false/null")
        if not isinstance(s["tasks"], list) or not s["tasks"] or any(t not in g["tasks"] for t in s["tasks"]) \
                or s["size"] not in g["sizes"] or s["difficulty"] not in g["difficulty"] or s["fix"] not in g["fix"]:
            bad("tasks, size, difficulty or fix not in vocabulary")
        if not is_int(s["minutes"], 0) or s["minutes"] > 600 or not is_int(s["hints"], 0):
            bad("minutes must be 0-600 and hints >= 0, as integers")
        if s["hidden"] is not None and not (isinstance(s["hidden"], str) and HIDDEN.match(s["hidden"])):
            bad("hidden must be null or start with passed/total, like 46/46")
        if s["transcript"] is not None and not (ME / "transcripts" / str(s["transcript"])).is_file():
            bad(f"transcript {s['transcript']!r} not found in me/transcripts/")
        if s["score"] is not None and not (is_int(s["score"], 0) and s["score"] <= 100):
            bad("score must be an integer 0-100 or null")
        r = s["rubric"]
        if r is not None:
            match = next((k for k in known_rubrics if set(k) == set(r or {})), None)
            if not isinstance(r, dict) or match is None:
                bad("rubric categories must be exactly those of one rubric in interviewer.md or tasks/*.md")
            elif any(not is_int(v, 0) or v > match[c] for c, v in r.items()):
                bad("a rubric category is over its maximum")
            elif sum(r.values()) != s["score"]:
                bad(f"rubric adds up to {sum(r.values())}, score is {s['score']}")
    return problems


def check() -> int:
    g = genres()
    problems = [p for ex in exercises() for p in check_exercise(ex, g)] + check_sessions(g)
    print("\n".join(problems) or f"ok: {len(exercises())} exercises, {len(sessions())} sessions")
    return 1 if problems else 0


def table(rows: list[dict]) -> str:
    head = ("| Exercise | Name | Round | Tasks | Size | Difficulty | Domain | Ticket |\n"
            "|---|---|---|---|---|---|---|---|\n")
    return head + "\n".join(
        f"| `{e['name']}` | {e['long_name']} | {e['round']} | {', '.join(e['tasks'])} | {e['size']} | "
        f"{e['difficulty']} | {e['domain']} | {e['task_id']}: {e['title']} |"
        for e in rows
    )


def list_cmd() -> None:
    done = {s["exercise"] for s in sessions()}
    for e in exercises():
        mark = "done" if e["name"] in done else "new "
        print(f"{mark}  {e['name']:<16} {e['long_name']:<30} {'+'.join(e['tasks']):<26} {e['size']:<6} {e['difficulty']}")


def suggest() -> None:
    g, exs = genres(), exercises()
    done = {s["exercise"] for s in sessions()}
    used_classes = set()
    for e in exs:
        key = private_key(e["name"]) or {}
        used_classes |= {b.get("class") for b in key.get("bugs", [])}

    def unused(field: str, vocab) -> list[str]:
        return sorted(set(vocab) - {e[field] for e in exs})

    print("Tasks with no exercise yet:     ", ", ".join(sorted(set(g["tasks"]) - {t for e in exs for t in e["tasks"]})) or "(none)")
    print("Rounds with no exercise yet:    ", ", ".join(unused("round", g["rounds"])) or "(none)")
    print("Platforms with no exercise yet: ", ", ".join(unused("platform", g["platforms"])) or "(none)")
    print("Domains with no exercise yet:   ", ", ".join(unused("domain", g["domains"])) or "(none)")
    print("Bug classes never used:         ", ", ".join(sorted(set(g["bug_classes"]) - used_classes)) or "(none)")
    print("Problem families already used:  ", ", ".join(sorted({e["problem_family"] for e in exs})))
    new = [e["name"] for e in exs if e["name"] not in done]
    print("Library exercises not attempted:", ", ".join(new) or "(none)")


def index() -> None:
    order = list(genres()["difficulty"])
    rows = sorted((e for e in exercises() if e["_source"] == "library"),
                  key=lambda e: (e["round"], e["size"], order.index(e["difficulty"]), e["name"]))
    text = (
        "# Exercise library\n\n"
        "Generated by `python3 -I tools/catalog.py index` from each `exercise.json`. No spoilers here: bug\n"
        "classes and traps live in each exercise's `key.tar.gz`.\n\n"
        "Install one with `sh tools/install_exercise.sh <name>`, or ask Claude to run it.\n\n"
        + table(rows) + "\n"
    )
    (LIBRARY / "README.md").write_text(text)
    print(f"wrote library/README.md ({len(rows)} exercises)")


def handout(e: dict) -> list | None:
    """The hand-out as [[file name, text], ...]: TICKET.md, or each file in tickets/ (brief first). None for explain."""
    if "explain" in e["tasks"]:  # an explain round starts with no ticket
        return None
    base = LIBRARY / e["name"]
    if (base / "TICKET.md").exists():
        return [["TICKET.md", (base / "TICKET.md").read_text()]]
    if (base / "tickets").is_dir():
        files = sorted((base / "tickets").glob("*.md"), key=lambda f: (f.name != "README.md", f.name))
        return [[f"tickets/{f.name}", f.read_text()] for f in files] or None
    return None


def themes() -> dict | None:
    """Colour palettes for the page's picker (site/wada-themes.json): id, colours, light and dark roles."""
    path = ROOT / "site/wada-themes.json"
    if not path.exists():
        return None
    w = load(path)
    keys = ("background", "text", "accent", "onAccent")
    return {"credits": w["credits"], "names": w["names"],
            "palettes": [[pid, p["colors"], [p["light"][k] for k in keys], [p["dark"][k] for k in keys]]
                         for pid, p in w["palettes"].items()]}


def readme(name: str) -> str | None:
    """README.md from the published repo's main branch (it's part of the hand-out), or None."""
    bundle = LIBRARY / name / "repo.bundle"
    if not bundle.exists():
        return None
    with tempfile.TemporaryDirectory() as tmp:
        if subprocess.run(["git", "clone", "-q", "--bare", str(bundle), tmp], capture_output=True).returncode:
            return None
        shown = subprocess.run(["git", "--git-dir", tmp, "show", "main:README.md"], capture_output=True)
        return shown.stdout.decode(errors="replace") if shown.returncode == 0 else None


def public(rows: list[dict]) -> list[dict]:
    return [{k: v for k, v in e.items() if not k.startswith("_")} for e in rows]


SITE_URL = "https://502john.github.io/ai-interview/"
REPO_URL = "https://github.com/502john/ai-interview"


def llms_txt(rows: list) -> str:
    """A plain-text summary for LLMs and crawlers: the page itself is built in JavaScript. No spoilers, only public metadata."""
    lines = [
        "# AI-assisted coding interview practice", "",
        "> Mock interviews for AI-assisted coding rounds, run by Claude Code inside real, runnable repos. "
        "Claude plays the interviewer and, when asked, the in-interview AI assistant. The exercises are invented for practice "
        "and are not any company's real interview questions.", "",
        "## Get started", "",
        f"- [Repository and README]({REPO_URL}): clone it and open it in Claude Code. Requires Claude Code, Python 3.10+ and git.",
        f"- [Library page]({SITE_URL}): browse exercises and read each ticket.",
        f"- [What is an AI interview?]({SITE_URL}#what): the round, its types and what interviewers judge.",
        f"- [Documentation]({SITE_URL}#docs): what to type, the AI assistant's rules and scoring.",
        f"- [Machine-readable catalog]({SITE_URL}catalog.json): every exercise's public metadata as JSON.", "",
        f"## Exercises ({len(rows)})", "",
    ]
    for r in rows:
        lines.append(f"- [{r['long_name']}]({SITE_URL}#{r['name']}): {r['difficulty']}, {r['size']}, {', '.join(r['tasks'])}. "
                     f"{r['task_id']}: {r['title']}. Run with `/mock-interview run {r['name']}`.")
    return "\n".join(lines) + "\n"


def site(out: Path, demo: int = 0) -> None:
    """Fill site/shelf.html with published exercises only: their metadata and ticket, never keys or me/."""
    g = genres()
    tasks = []
    for t in g["tasks"]:
        text = (SKILL / "tasks" / f"{t}.md").read_text()
        start = text.find("**The task:**")
        about = text[start + len("**The task:**"):].split("\n\n")[0] if start >= 0 else ""
        tasks.append({"id": t, "about": " ".join(about.replace("**", "").split())})
    rows = []
    for e in exercises():
        if e["_source"] != "library":
            continue
        rows.append({k: v for k, v in e.items() if not k.startswith("_")} | {"ticket": handout(e), "readme": readme(e["name"])})
    domains = ["payments", "auth", "inventory", "scheduling", "messaging", "analytics"]
    for i in range(demo):  # layout testing only: never deploy a --demo build
        rows.append({"name": f"demo-{i + 1:02d}", "long_name": f"Sample exercise {i + 1}",
                     "title": f"Sample ticket number {i + 1} for layout testing", "round": "existing-code",
                     "tasks": ["bug-hunt"], "size": ["small", "large"][i % 2], "platform": "local",
                     "difficulty": ["easy", "medium", "hard"][i % 3], "domain": domains[i % len(domains)],
                     "problem_family": "sample", "task_id": f"DEMO-{i + 1}", "minutes": 45, "version": 1,
                     "added": "2026-12-18", "ticket": None})
    notes = {f.stem: f.read_text() for f in sorted((ROOT / "site/content").glob("*.md")) if f.read_text().strip()}
    data = {"rounds": g["rounds"], "sizes": g["sizes"], "difficulty": list(g["difficulty"]),
            "tasks": tasks, "exercises": rows, "notes": notes, "themes": themes()}
    out.parent.mkdir(parents=True, exist_ok=True)
    # Inline the sprites so they inherit the page's colour scheme and palette.
    template = re.sub(r"<!-- ((?:advice/)?[a-z-]+\.svg) -->",
                      lambda m: (ROOT / "site" / m[1]).read_text(),
                      (ROOT / "site/shelf.html").read_text())
    out.write_text(template.replace("/*DATA*/null", json.dumps(data).replace("</", "<\\/")))
    if not demo:  # the public catalog other tools can fetch next to the page
        lean = [{k: v for k, v in r.items() if k not in ("ticket", "readme")} for r in public(rows)]
        (out.parent / "catalog.json").write_text(json.dumps({"schema": 2, "exercises": lean}, indent=2) + "\n")
        (out.parent / "llms.txt").write_text(llms_txt(public(rows)), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out} ({len(rows)} exercises)")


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
    elif cmd == "site":
        args = sys.argv[2:]
        demo = int(args[args.index("--demo") + 1]) if "--demo" in args else 0
        rest = [a for i, a in enumerate(args) if a != "--demo" and (i == 0 or args[i - 1] != "--demo")]
        site(Path(rest[0]).resolve() if rest else ROOT / "_site/index.html", demo)
    elif cmd == "json":
        rows = [e for e in exercises() if "--include-private" in sys.argv or e["_source"] == "library"]
        print(json.dumps({"genres": genres(), "exercises": public(rows)}, indent=2))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
