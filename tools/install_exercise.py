"""Install a library exercise into your personal space (me/), ready to run. Works on macOS, Linux and Windows.

    python3 tools/install_exercise.py <name>     (macOS, Linux)
    py tools/install_exercise.py <name>          (Windows)

Creates me/exercises/<name> (git repo, main = handed-out state, you on attempt_1, .venv ready)
and me/keys/<name> (answer key, hidden from the IDE by .vscode/settings.json).
A failed install removes what it created, so it can simply be run again.
"""
import os
import shutil
import stat
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(*cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        sys.exit(f"command failed: {' '.join(map(str, cmd))}\n{(p.stdout or '') + (p.stderr or '')}")
    return p


def remove(path: Path) -> None:
    """rmtree that also works on Windows, where git marks its object files read-only."""
    def retry(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        shutil.rmtree(path, **({"onexc": retry} if sys.version_info >= (3, 12) else {"onerror": retry}))


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 tools/install_exercise.py <name>   (Windows: py ...; see library/README.md)")
    if sys.version_info < (3, 11):
        sys.exit(f"Python 3.11 or newer is needed; this is {sys.version.split()[0]}. Install a newer one from python.org.")
    name = sys.argv[1]
    lib, ex, key = ROOT / "library" / name, ROOT / "me/exercises" / name, ROOT / "me/keys" / name
    if not (lib / "repo.bundle").is_file():
        names = sorted(p.name for p in (ROOT / "library").iterdir() if p.is_dir())
        sys.exit(f"no library exercise '{name}'. Available:\n" + "\n".join(names))
    if ex.exists():
        sys.exit(f"{ex} already exists. To retry: git -C '{ex}' switch -c attempt_<N+1> main")

    new_key = False
    try:
        run("git", "clone", "-q", "-b", "main", str(lib / "repo.bundle"), str(ex))
        run("git", "-C", str(ex), "remote", "remove", "origin")

        if key.exists():
            print(f"keeping existing key at me/keys/{name}")
        else:
            new_key = True
            key.mkdir(parents=True)
            with tarfile.open(lib / "key.tar.gz") as t:
                t.extractall(key, filter="data") if hasattr(tarfile, "data_filter") else t.extractall(key)
            shutil.copy(lib / "exercise.json", key / "exercise.json")

        # The canonical hand-out lives in the key folder and is never edited during a run; retries restore from it.
        (key / "handout").mkdir(exist_ok=True)
        if (lib / "TICKET.md").is_file() and not (key / "handout/TICKET.md").exists():
            shutil.copy(lib / "TICKET.md", key / "handout/TICKET.md")
        if (lib / "tickets").is_dir() and not (key / "handout/tickets").exists():
            shutil.copytree(lib / "tickets", key / "handout/tickets")

        # The candidate's copy stays out of git. An explain round starts with no ticket: it waits in the key until phase 2.
        exclude = ex / ".git/info/exclude"
        if '"explain"' not in (lib / "exercise.json").read_text(encoding="utf-8"):
            for item in ("TICKET.md", "tickets"):
                src = key / "handout" / item
                if src.is_file():
                    shutil.copy(src, ex / item)
                elif src.is_dir():
                    shutil.copytree(src, ex / item)
                else:
                    continue
                with exclude.open("a", encoding="utf-8") as f:
                    f.write(item + ("/" if src.is_dir() else "") + "\n")

        run(sys.executable, "-m", "venv", str(ex / ".venv"))
        py = ex / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        for r in ("requirements-dev.txt", "requirements.txt"):
            if (ex / r).is_file():
                run(str(py), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(ex / r))
        run("git", "-C", str(ex), "switch", "-q", "-c", "attempt_1")

        # The handed-out tests must pass on the buggy code; if they don't, the install is broken.
        p = subprocess.run([str(py), "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ex,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = (p.stdout + p.stderr).strip().splitlines()
        if p.returncode:
            sys.exit("\n".join(out[-20:]) + "\nthe handed-out tests fail, so this package is broken.")
        print(f"installed {name}: me/exercises/{name} on attempt_1; {out[-1] if out else ''}")
    except BaseException:
        remove(ex)
        if new_key:
            remove(key)
        print(f"install of {name} failed; removed the partial install. Fix the error above and run it again.", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
