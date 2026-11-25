"""Export a Claude Code session log (.jsonl) as a readable Markdown transcript.

    python3 -I tools/export_transcript.py SESSION OUT.md [--title TITLE]
        [--end-before TEXT] [--outputs] [--outputs-from TEXT] [--ide] [--tools]

SESSION is a session id (looked up in ~/.claude/projects/<this repo's project dir>/) or a path
to a .jsonl session log. Paths inside the repo are shown relative to the repo root.
By default only the human-readable conversation is kept: user messages and
Claude's replies. Thinking, system reminders and bookkeeping records are always
dropped.

  --outputs        add the output of commands that matter (test runs, git, code
                   checks), with pytest noise trimmed; file writes, notes and
                   memory bookkeeping are skipped
  --outputs-from   only add outputs after the first user message containing TEXT
                   (e.g. the candidate's first reply, to skip exercise setup)
  --ide            add which files were opened/selected in the IDE
  --tools          add every tool call in full (debugging)
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_PREFIX = str(ROOT) + "/"
MAX_TOOL_LINES = 60
MAX_OUTPUT_LINES = 80

IDE_OPENED = re.compile(r"<ide_opened_file>The user opened the file (.+?) in the IDE\..*?</ide_opened_file>", re.S)
IDE_SELECTION = re.compile(
    r"<ide_selection>The user selected the lines (\d+) to (\d+) from (.+?):\n(.*?)\n*"
    r"This may or may not be related to the current task\.</ide_selection>",
    re.S,
)
SYSTEM_REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)

# Bash commands whose output is bookkeeping rather than part of the conversation.
SKIP_COMMAND = re.compile(
    r"interviewer_notes|me/keys|key\.tar\.gz|\.claude/projects|export_transcript|transcripts/|^\s*mkdir |^\s*date\b"
)
PYTEST_SEPARATOR = re.compile(r"^={5,}")
PYTEST_FAILURE_HEADER = re.compile(r"^_{5,} .+ _{5,}$")
PYTEST_NOISE = re.compile(
    r"^(platform |cachedir:|rootdir:|configfile:|plugins:|collecting |collected |\(\d+ durations"
    r"|[.FEsx]+\s+\[\s*\d+%\]$|\S+\.py:\d+: \w+$)"
)
PYTEST_DIFF_NOISE = re.compile(r"^E\s+(\.\.\.Full output|Omitting|$)|use -vv")
PYTEST_FULL_DIFF = re.compile(r"^E\s+Full diff")
PYTEST_COUNTS = re.compile(r"\d+ (passed|failed|errors?)")


def session_path(arg: str) -> Path:
    """Accept a .jsonl path or a bare session id for a session started in this repo."""
    path = Path(arg).expanduser()
    if path.exists():
        return path
    project = re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    return Path.home() / ".claude" / "projects" / project / f"{arg}.jsonl"


def short_path(path: str) -> str:
    return path.replace(WORKSPACE_PREFIX, "")


def local_time(stamp: str | None) -> str:
    if not stamp:
        return ""
    return datetime.fromisoformat(stamp).astimezone().strftime("%H:%M")


def truncate(text: str, max_lines: int = MAX_TOOL_LINES) -> str:
    lines = text.rstrip().splitlines()
    if len(lines) <= max_lines:
        return "\n".join(lines)
    return "\n".join(lines[:max_lines] + [f"... ({len(lines) - max_lines} more lines)"])


def fence(text: str, lang: str = "") -> str:
    ticks = "````" if "```" in text else "```"
    return f"{ticks}{lang}\n{text}\n{ticks}"


def blocks(content) -> list[dict]:
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return content or []


def result_text(content) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", f"[{b.get('type')}]") for b in content or [])


def condense_output(text: str) -> str:
    """Keep what a reader needs from command output: results, assertions, git/script output."""
    kept: list[str] = []
    in_failure = in_full_diff = False
    for line in short_path(text).splitlines():
        if line.startswith("Shell cwd was reset"):
            continue
        if in_full_diff and line.startswith("E "):
            continue
        in_full_diff = bool(PYTEST_FULL_DIFF.match(line))
        if in_full_diff:
            continue
        if PYTEST_FAILURE_HEADER.match(line):
            in_failure = True
            continue
        if PYTEST_SEPARATOR.match(line):
            in_failure = False
            if PYTEST_COUNTS.search(line):
                kept.append(line.strip("= "))
            continue
        if PYTEST_NOISE.match(line) or PYTEST_DIFF_NOISE.search(line):
            continue
        if in_failure and not line.startswith("E "):
            continue
        if line.strip() or (kept and kept[-1].strip()):
            kept.append(line)
    return truncate("\n".join(kept).strip(), MAX_OUTPUT_LINES)


def render_user_text(text: str) -> tuple[list[str], str]:
    """Split a user text block into IDE-context notes and the message itself."""
    notes = []
    for match in IDE_OPENED.finditer(text):
        notes.append(f"*IDE: opened `{short_path(match.group(1))}`*")
    for match in IDE_SELECTION.finditer(text):
        first, last, path, selected = match.groups()
        quoted = "\n".join(f"> {line}" for line in truncate(selected.strip("\n"), 12).splitlines())
        notes.append(f"*IDE: selected lines {first}–{last} of `{short_path(path)}`*\n{quoted}")
    text = IDE_SELECTION.sub("", IDE_OPENED.sub("", SYSTEM_REMINDER.sub("", text)))
    return notes, text.strip()


def render_tool_input(name: str, data: dict) -> str:
    if name == "Bash":
        return fence(data.get("command", ""), "sh")
    if name == "Write":
        return f"`{short_path(data.get('file_path', ''))}`\n\n" + fence(truncate(data.get("content", "")))
    if name == "Edit":
        return (
            f"`{short_path(data.get('file_path', ''))}`\n\n"
            + fence("- " + truncate(data.get("old_string", ""), 20).replace("\n", "\n- ")
                    + "\n+ " + truncate(data.get("new_string", ""), 30).replace("\n", "\n+ "), "diff")
        )
    if name == "Read":
        return f"`{short_path(data.get('file_path', ''))}`"
    return fence(truncate(json.dumps(data, indent=2)), "json")


def tool_summary(name: str, data: dict) -> str:
    if data.get("description"):
        return data["description"]
    if "file_path" in data:
        return short_path(data["file_path"])
    return name


def export(
    session: Path,
    out: Path,
    title: str,
    end_before: str | None,
    include_ide: bool,
    include_outputs: bool,
    outputs_from: str | None,
    include_tools: bool,
) -> int:
    records = [json.loads(line) for line in session.read_text().splitlines() if line.strip()]
    records = [r for r in records if not r.get("isSidechain")]

    results = {}
    for record in records:
        if record.get("type") == "user":
            for block in blocks(record["message"]["content"]):
                if block.get("type") == "tool_result":
                    results[block["tool_use_id"]] = block.get("content")

    first_stamp = next((r["timestamp"] for r in records if r.get("timestamp")), None)
    started = datetime.fromisoformat(first_stamp).astimezone().strftime("%Y-%m-%d %H:%M %Z") if first_stamp else ""
    lines = [f"# {title}", "", f"*Session `{session.stem}` · started {started} · exported from the Claude Code session log*", ""]
    speaker = None
    turns = 0
    outputs_on = outputs_from is None

    def header(who: str, stamp: str | None) -> None:
        nonlocal speaker
        if who != speaker:
            lines.extend(["---", "", f"### {who} · {local_time(stamp)}", ""])
            speaker = who

    for record in records:
        kind = record.get("type")
        stamp = record.get("timestamp")

        if kind == "attachment":
            attachment = record.get("attachment") or {}
            if attachment.get("type") == "queued_command" and attachment.get("humanTurn"):
                text = " ".join(b.get("text", "") for b in blocks(attachment.get("prompt")))
                if end_before and end_before in text:
                    break
                header("You", stamp)
                lines.extend(["*(sent while Claude was working)*", "", text.strip(), ""])
                turns += 1
            continue

        if kind == "user":
            content = blocks(record["message"]["content"])
            if any(b.get("type") == "tool_result" for b in content) or record.get("isMeta"):
                continue
            notes, message_parts = [], []
            for block in content:
                if block.get("type") == "text":
                    block_notes, text = render_user_text(block["text"])
                    notes.extend(block_notes)
                    if text:
                        message_parts.append(text)
            message = "\n\n".join(message_parts)
            if end_before and end_before in message:
                break
            if not message:
                continue
            if outputs_from and outputs_from in message:
                outputs_on = True
            header("You", stamp)
            if include_ide:
                for note in notes:
                    lines.extend([note, ""])
            lines.extend([message, ""])
            turns += 1
            continue

        if kind == "assistant":
            for block in blocks(record["message"]["content"]):
                if block.get("type") == "text" and block["text"].strip():
                    header("Claude", stamp)
                    lines.extend([block["text"].strip(), ""])
                elif block.get("type") == "tool_use":
                    name, data = block["name"], block.get("input") or {}
                    if include_tools:
                        header("Claude", stamp)
                        lines.extend([
                            f"<details><summary>🔧 {name}: {tool_summary(name, data)}</summary>",
                            "",
                            render_tool_input(name, data),
                            "",
                            "**Result**",
                            "",
                            fence(truncate(short_path(result_text(results.get(block["id"]))) or "(no output)")),
                            "",
                            "</details>",
                            "",
                        ])
                    elif (
                        include_outputs
                        and outputs_on
                        and name == "Bash"
                        and not SKIP_COMMAND.search(data.get("command", ""))
                    ):
                        output = condense_output(result_text(results.get(block["id"])))
                        if output:
                            header("Claude", stamp)
                            lines.extend([f"**Output: {tool_summary(name, data)}**", "", fence(output), ""])

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).rstrip() + "\n")
    return turns


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("session", help="session id or path to a .jsonl session log")
    parser.add_argument("out", type=Path)
    parser.add_argument("--title", default="Claude Code session transcript")
    parser.add_argument("--end-before", help="stop before the first user message containing this text")
    parser.add_argument("--outputs", action="store_true", help="include trimmed output of commands that matter")
    parser.add_argument("--outputs-from", help="only include outputs after the first user message containing this text")
    parser.add_argument("--ide", action="store_true", help="include files opened/selected in the IDE")
    parser.add_argument("--tools", action="store_true", help="include every tool call in full")
    args = parser.parse_args()
    session = session_path(args.session)
    if not session.exists():
        raise SystemExit(f"no session log at {session}\n(pass a session id from a chat started in this repo, or a path to a .jsonl)")
    turns = export(
        session, args.out, args.title, args.end_before,
        args.ide, args.outputs, args.outputs_from, args.tools,
    )
    print(f"wrote {args.out} ({turns} user messages)")


if __name__ == "__main__":
    main()
