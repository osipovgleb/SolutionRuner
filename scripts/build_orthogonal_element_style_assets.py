"""Render reviewed orthogonal-element layouts as matching condition and solution SVGs."""

import argparse
import json
from pathlib import Path

from solution_runner.pipelines.solids.orthogonal_element_style import build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--task", action="append")
    args = parser.parse_args()
    data = json.loads(args.layout.read_text())
    layouts = data["layouts"]
    args.output.mkdir(parents=True, exist_ok=True)
    for task in args.task or layouts:
        for role, diagram in zip(
            ("condition", "solution"), build(layouts[task], data["frames"]), strict=True
        ):
            (args.output / f"{task}-{role}.svg").write_text(diagram)


if __name__ == "__main__":
    main()
