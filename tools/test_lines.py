"""Run every command line of a chapter in each shell on this computer and compare what comes out.

  python tools/test_lines.py en/01-other-side-of-the-earth.ipynb [--work DIR] [--wsl Debian] [--until "## 2."]
  python tools/test_lines.py --habits

The lines are the contents of the chapter's %%line cells, unchanged. For every shell found (cmd, Windows PowerShell,
PowerShell 7, Git Bash; sh, bash and zsh on macOS and Linux) they run in order in a new folder. What each line prints
and what is in the files it leaves must be the same in all shells. GeoPackages are compared by their features, because
the files hold a time stamp. Files in folders count, too.

Lines in a `%%line live` cell ask for the news of today. They must end well, but their output and the files they write
are not compared. A cell with oneline.jobs("file") stands for a loop over the lines of that file: each shell runs the
loop that the chapter shows for it, in the code blocks under the headings "## cmd", "## PowerShell 7" and so on before the cell.

--wsl NAME  also hand the lines to bash and zsh in that WSL distribution, with the GDAL programs replaced by a stub
            that prints its arguments, and compare them with the arguments cmd passes. This tests quoting only; it
            needs no GDAL there.

Run it with the Python of the chapters' environment. Exit code 1 if anything differs.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from oneline import PROGRESS, environment, lines_of  # noqa: E402


class Live(str):
    """A line whose output changes from day to day."""


class Loop(str):
    """A loop over the lines of a file: the name of the file, and the form for each shell."""
    forms: dict[str, str] = {}


SHELL_TABS = {"cmd": "cmd", "Windows PowerShell": "Windows PowerShell", "PowerShell 7": "PowerShell 7",
              "Git Bash": "bash", "bash": "bash", "zsh": "bash", "sh": "bash"}     # shell -> start of the heading of its tab


def chapter_lines(nb: Path, until: str | None = None) -> list[str]:
    """The lines of the %%line cells, or only those before the first heading that starts with `until`."""
    out, text = [], ""
    for c in json.loads(nb.read_text(encoding="utf-8"))["cells"]:
        src = "".join(c["source"])
        if until and c["cell_type"] == "markdown" and src.startswith(until):
            break
        if c["cell_type"] == "code" and src.startswith("%%line"):
            head, body = src.split("\n", 1)
            out += [Live(t) if head.split()[1:] == ["live"] else t for t in lines_of(body)]
        elif c["cell_type"] == "code" and (m := re.search(r'oneline\.jobs\("([^"]+)"', src)):
            loop = Loop(m.group(1))
            loop.forms = {k: v.strip() for k, v in re.findall(r"^## ([^\n]+)\n+```\w*\n(.*?)```", text, re.M | re.S)}
            out.append(loop)
        elif c["cell_type"] == "markdown":
            text = src
    return out


def form(loop: Loop, shell: str) -> str:
    return next(v for k, v in loop.forms.items() if k.startswith(SHELL_TABS[shell]))


def stamps(folder: Path) -> dict[str, float]:
    return {f.relative_to(folder).as_posix(): f.stat().st_mtime_ns for f in folder.rglob("*") if f.is_file()}


def shells() -> dict[str, tuple[str, list[str]]]:
    """name -> (file extension, command that runs a script file)"""
    if os.name != "nt":
        return {s: ("sh", [s]) for s in ("sh", "bash", "zsh") if shutil.which(s)}
    found = {"cmd": ("bat", ["cmd", "/d", "/c"]),
             "Windows PowerShell": ("ps1", ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"])}
    if shutil.which("pwsh"):
        found["PowerShell 7"] = ("ps1", ["pwsh", "-NoProfile", "-File"])
    git = shutil.which("git")
    bash = next((p / "bin" / "bash.exe" for p in Path(git).parents if (p / "bin" / "bash.exe").exists()), None) if git else None
    if bash:
        found["Git Bash"] = ("sh", [str(bash)])
    return found


def clean(data: bytes) -> str:
    text = data.decode("utf-8", "replace").replace("\r\n", "\n")
    return "\n".join(t.rstrip() for t in text.split("\n") if not PROGRESS.match(t)).strip()


def content(f: Path, env: dict) -> str:
    """A hash of a file's bytes, or of what is inside if the file also stores the time it was made."""
    if f.suffix == ".gpkg":
        layers = subprocess.run(["ogrinfo", "-q", "-json", str(f)], env=env, capture_output=True, shell=False)
        names = [x["name"] for x in json.loads(layers.stdout)["layers"]]
        h = hashlib.sha1()
        for n in sorted(names):
            p = subprocess.run(["ogr2ogr", "-f", "CSV", "/vsistdout/", str(f), n, "-lco", "GEOMETRY=AS_WKT"],
                               env=env, capture_output=True)
            h.update(n.encode() + p.stdout.replace(b"\r\n", b"\n"))
        return h.hexdigest()[:12]
    if f.suffix in (".zip", ".kmz", ".xlsx"):         # the members, without their times
        h = hashlib.sha1()
        with zipfile.ZipFile(f) as z:
            for n in sorted(z.namelist()):
                h.update(n.encode() + (b"" if n == "docProps/core.xml" else z.read(n)))
        return h.hexdigest()[:12]
    if f.suffix == ".nc":                              # the values; the notes say when the file was made
        p = subprocess.run(["gdalinfo", "-json", "-checksum", str(f)], env=env, capture_output=True)
        d = json.loads(p.stdout)
        return hashlib.sha1(json.dumps([d["size"], d.get("geoTransform"), [b.get("checksum") for b in d["bands"]],
                                        sorted(k for k in d["metadata"].get("SUBDATASETS", {}))]).encode()).hexdigest()[:12]
    data = f.read_bytes()
    return hashlib.sha1(data if f.suffix in (".png", ".tif") else data.replace(b"\r\n", b"\n")).hexdigest()[:12]


def run_in(name: str, ext: str, cmd: list[str], lines: list[str], folder: Path, env: dict, inputs: list[Path]) -> dict:
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for f in inputs:
        shutil.copy(f, folder)
    if name == "Git Bash":
        env = env | {"MSYS_NO_PATHCONV": "1"}        # Chapter 1 tells Git Bash users to set this once
    printed, failed, changing = [], [], set()
    with tempfile.TemporaryDirectory() as tmp:
        for i, line in enumerate(lines):
            before = stamps(folder) if isinstance(line, Live) else {}
            if isinstance(line, Loop) and ext == "bat":           # as typed: in a .bat file, % would have to be %%
                p = subprocess.run("cmd /d /c " + form(line, name), cwd=folder, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                printed.append(clean(p.stdout))
                failed += [i] if p.returncode else []
                continue
            line = form(line, name) if isinstance(line, Loop) else line
            script = Path(tmp) / f"line.{ext}"
            script.write_text(("@echo off\n" if ext == "bat" else "") + line + "\n" + ("exit $LASTEXITCODE\n" if ext == "ps1" else ""),
                              encoding="utf-8")
            p = subprocess.run([*cmd, str(script)], cwd=folder, env=env, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            printed.append("" if before and not p.returncode else clean(p.stdout))
            if before:
                changing |= {f for f, t in stamps(folder).items() if before.get(f) != t}
            if p.returncode:
                failed.append(i)
    skip = {x.name for x in inputs} | changing
    files = {f: content(folder / f, env) for f in sorted(stamps(folder)) if f not in skip}
    return {"printed": printed, "failed": failed, "files": files}


STUB = 'for a in "$@"; do printf "%s\\n" "$a"; done; echo "=="'


def args_wsl(distro: str, lines: list[str]) -> dict[str, list[str]]:
    """The arguments bash and zsh pass, read from a stub that stands in for the GDAL programs."""
    progs = sorted({line.split()[0] for line in lines})
    body = "\n".join(f"{p}() {{ {STUB}; }}" for p in progs) + "\n" + "\n".join(lines) + "\n"
    return {sh: subprocess.run(["wsl", "-d", distro, "--", sh, "-s"], input=body.encode(), capture_output=True)
            .stdout.decode().split("==\n")[:-1] for sh in ("bash", "zsh")}


def args_cmd(lines: list[str]) -> list[str]:
    """The arguments cmd passes: each line with its program replaced by a Python that prints them."""
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        show = Path(tmp) / "show.py"
        show.write_text("import sys\nsys.stdout.reconfigure(newline='\\n', encoding='utf-8')\nfor a in sys.argv[1:]: print(a)\n")
        for line in lines:
            bat = Path(tmp) / "a.bat"
            bat.write_text(f'@"{sys.executable}" "{show}" {line.split(" ", 1)[1]}\n', encoding="utf-8")
            out.append(subprocess.run(["cmd", "/d", "/c", str(bat)], capture_output=True).stdout.decode())
    return out


HABITS = {                                    # what Chapter 1 section 5 says to avoid, and the form it recommends
    "single quotes": ("'a b'", '"a b"'),
    "bare address": ("http://x/?a=1&b=2", '"http://x/?a=1&b=2"'),
    "comma": ("A,B", "A, B"),
    "other marks": ("a;b", "(a)", "{a}", "@a", "#a", '"a;b (a) {a} @a #a"'),
    "dollar": ('"$HOME"', None),
    "backtick": ('"a`tb"', None),
    "percent": ('"%OS%"', None),
    "escaped quotes": ('"say \\"a b\\" now"', None),
}


def habits() -> None:
    """Print the arguments a program receives for each form, in each shell."""
    with tempfile.TemporaryDirectory() as tmp:
        show = Path(tmp) / "show.py"
        show.write_text("import sys\nprint('ARGS', sys.argv[1:])\n")
        for name, forms in HABITS.items():
            for form in filter(None, forms):
                print(f"{name}: {form}")
                for shell, (ext, cmd) in shells().items():
                    f = Path(tmp) / f"p.{ext}"
                    call = "& " if ext == "ps1" else "@" if ext == "bat" else ""
                    f.write_text(f'{call}"{sys.executable if ext != "sh" else Path(sys.executable).as_posix()}" "{show.as_posix()}" {form}\n')
                    out = subprocess.run([*cmd, str(f)], capture_output=True, stdin=subprocess.DEVNULL, cwd=tmp).stdout.decode("utf-8", "replace")
                    got = next((t[5:] for t in out.splitlines() if t.startswith("ARGS")), "did not run")
                    print(f"    {shell:20s} {got}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notebook", type=Path, nargs="?")
    ap.add_argument("--habits", action="store_true", help="show how each shell reads the forms Chapter 1 warns about")
    ap.add_argument("--work", type=Path, help="folder for the runs (default: a temporary one)")
    ap.add_argument("--wsl", metavar="NAME")
    ap.add_argument("--until", metavar="HEADING", help='only the lines before this heading, e.g. "## 1." for the warm-up')
    args = ap.parse_args()
    if args.habits:
        return habits()
    if not args.notebook:
        ap.error("give a chapter notebook, or --habits")
    lines, env = chapter_lines(args.notebook, args.until), environment()
    os.environ["PATH"] = env["PATH"]
    ch = args.notebook.name[:2]
    inputs = sorted((ROOT / "sample-data" / f"ch{ch}").glob("*"))
    work = args.work or Path(tempfile.mkdtemp())
    version = subprocess.run(["gdalinfo", "--version"], env=env, capture_output=True, text=True).stdout.strip()
    print(f"{args.notebook.name}: {len(lines)} lines | {version} | {sys.platform}")

    risky = [(i + 1, c) for i, t in enumerate(lines) if not isinstance(t, Loop) for c in "%$`" if c in t]
    if risky:                                     # Chapter 1 section 5: these mean something else in some shell
        for i, c in risky:
            print(f"  line {i} contains {c} : {lines[i - 1][:90]}...")
        sys.exit("test_lines: not run. Rewrite these lines first")

    results = {n: run_in(n, ext, cmd, lines, work / n.replace(" ", "_"), env, inputs) for n, (ext, cmd) in shells().items()}
    first, ref = next(iter(results.items()))
    bad = 0
    for name, r in results.items():
        diff = [i + 1 for i, (a, b) in enumerate(zip(ref["printed"], r["printed"])) if a != b]
        files = sorted(k for k in ref["files"].keys() | r["files"].keys() if ref["files"].get(k) != r["files"].get(k))
        bad += bool(diff or files or r["failed"])
        print(f"  {name:20s} failed {str([i + 1 for i in r['failed']] or 'none'):6} | printed differently from {first}: "
              f"{diff or 'none'} | files that differ: {files or 'none'} ({len(r['files'])} compared)")
        for i in r["failed"][:3]:
            print(f"      line {i + 1}: {r['printed'][i][:200]!r}")
    if args.wsl:
        lines = [t for t in lines if not isinstance(t, Loop)]
        want = args_cmd(lines)
        for sh, got in args_wsl(args.wsl, lines).items():
            diff = [i + 1 for i, (a, b) in enumerate(zip(want, got)) if a != b]
            ok = len(got) == len(want) and not diff
            bad += not ok
            print(f"  {sh} in WSL {args.wsl}, arguments only: {len(got)} lines, differ from cmd: {diff or 'none'}")
    print("test_lines: ok" if not bad else "test_lines: DIFFERENCES")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
