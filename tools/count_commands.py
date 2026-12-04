"""Count what the command lines of the chapters use: lines, programs, commands of `gdal`, spatial SQL functions.

    python tools/count_commands.py

Reads the %%line cells of en/*.ipynb, and not the queries that are in files of their own. The home pages quote these numbers (see the source ledger).
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NESTED = {"raster", "vector", "mdim", "dataset", "vsi", "driver"}


def main() -> None:
    programs, commands, steps, functions, per_chapter = Counter(), Counter(), Counter(), Counter(), {}
    for path in sorted((ROOT / "en").glob("[0-9][0-9]-*.ipynb")):
        n = 0
        for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
            text = "".join(cell["source"])
            at = re.search(r"^%%line.*$", text, re.M)
            if cell["cell_type"] != "code" or not at:
                continue
            for line in filter(None, map(str.strip, text[at.end():].splitlines())):
                if line.startswith("#"):
                    continue
                n += 1
                words = line.split()
                programs[words[0]] += 1
                if words[0] == "gdal" and not words[1].startswith("-"):
                    commands[" ".join(words[1:3] if words[1] in NESTED else words[1:2])] += 1
                    if "pipeline" in words[1:3]:
                        steps.update(re.findall(r"(?:pipeline|\s!)\s+([a-z][a-z-]+)", line))
                functions.update("st_" + f.lower().removeprefix("st_") for f in re.findall(r"\b(st_\w+|makeline|makepoint|buildarea|makepolygon)\s*\(", line, re.I))
        per_chapter[path.name[:2]] = n
    print("lines:", sum(per_chapter.values()), per_chapter)
    for name, c in (("programs", programs), ("commands of gdal", commands), ("steps in pipelines", steps), ("spatial SQL functions", functions)):
        print(f"{name}: {len(c)}\n  " + ", ".join(f"{k} {v}" for k, v in c.most_common()))


if __name__ == "__main__":
    main()
