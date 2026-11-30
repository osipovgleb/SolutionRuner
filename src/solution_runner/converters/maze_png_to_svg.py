"""Offline batch conversion of maze images with an auditable SVG gallery.

Run: python -m solution_runner.converters.maze_png_to_svg SOURCE --output OUTPUT
Optional --problems points to a saved get_problem_batch items array.
"""

import argparse
from fractions import Fraction
import hashlib
from html import escape
import json
from pathlib import Path
import shutil

from bs4 import BeautifulSoup
from PIL import Image

from .maze_geometry import analyze_walls
from .maze_render import overlay_original_svg, render_maze_svg
from .maze_symbols import ASSETS, identify_symbols, load_letter_templates
from ..pipelines.probability.walk_graphs import forward_paths


def describe_graph(graph):
    adjacency = [set() for _ in graph["nodes"]]
    for a, b in graph["edges"]:
        adjacency[a].add(b)
        adjacency[b].add(a)
    kinds = []
    for node, neighbors in enumerate(adjacency):
        if node == graph["start"]:
            kind = "entrance"
        elif node in graph["destinations"]:
            kind = "exit"
        elif len(neighbors) == 1:
            kind = "dead_end"
        elif len(neighbors) > 2:
            kind = "fork"
        else:
            a, b = [graph["nodes"][i] for i in neighbors]
            kind = "straight" if abs(a[0]-b[0]) < 1 or abs(a[1]-b[1]) < 1 else "turn"
        kinds.append(kind)
    probabilities, paths = {}, {}
    dead_ends = Fraction(0)
    total = Fraction(0)
    for leaf, path, factors in forward_paths(len(adjacency), graph["edges"], graph["start"]):
        value = Fraction(1)
        for factor in factors:
            value *= factor
        total += value
        if leaf in graph["destinations"]:
            letter = graph["destinations"][leaf]
            probabilities[letter] = str(value)
            paths[letter] = path
        else:
            dead_ends += value
    if total != 1 or set(probabilities) != set("ABCD"):
        raise ValueError("terminal probabilities do not form the complete sample space")
    return {"node_types": kinds, "probabilities": probabilities, "dead_end_probability": str(dead_ends), "paths": paths}


def _question(problem):
    sections = problem["normalized_content"]["sections"]
    condition = BeautifulSoup(next(s["html"] for s in sections if s["key"] == "condition"), "html.parser")
    identifiers = condition.select("[data-inline-latex],var")
    targets = [(n.get("data-inline-latex") or n.get_text()).strip() for n in identifiers]
    targets = [t for t in targets if t in set("ABCD")]
    if len(targets) != 1:
        raise ValueError("condition must identify exactly one target exit")
    answer = BeautifulSoup(next(s["html"] for s in sections if s["key"] == "answer"), "html.parser").get_text().strip()
    return targets[0], answer


def convert_directory(source, output, *, problems=()):
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("source and output directories must be separate siblings")
    output.mkdir(parents=True, exist_ok=True)
    for name in ("source", "svg", "solution"):
        (output / name).mkdir(exist_ok=True)
    templates = load_letter_templates()
    evidence = json.loads((ASSETS / "maze_diagrams.json").read_text())
    by_asset = {a["asset_id"]: p for p in problems for a in p["normalized_content"]["assets"]}
    files = sorted(p for p in source.iterdir() if p.suffix.lower() in (".png", ".svg"))
    if not files:
        raise ValueError("source directory contains no PNG or SVG images")
    records = []
    for path in files:
        asset = path.stem
        for folder in ("svg", "solution"):
            (output / folder / (asset + ".svg")).unlink(missing_ok=True)
        problem = by_asset.get(asset)
        record = {"asset_id": asset, "source": f"source/{path.name}", "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                  "task": problem["source_problem_id"] if problem else asset}
        shutil.copyfile(path, output / record["source"])
        try:
            if path.suffix.lower() == ".svg":
                entry = evidence.get(asset)
                if not entry or entry["sha256"] != record["source_sha256"]:
                    raise ValueError("SVG requires a matching audited graph; source is preserved")
                graph = {**entry, "destinations": {int(k):v for k,v in entry["destinations"].items() if v != "dead_end"}}
                svg = path.read_text()
                record["conversion"] = "original_svg"
            else:
                with Image.open(path) as image:
                    rgba = image.convert("RGBA")
                    graph = identify_symbols(rgba, analyze_walls(rgba), templates)
                svg = render_maze_svg(graph)
                record["conversion"] = "converted_png"
            description = describe_graph(graph)
            record.update(description)
            record["graph"] = graph
            record["svg"] = f"svg/{asset}.svg"
            # Existing SVG bytes are retained exactly, including declarations.
            if record["conversion"] == "original_svg":
                shutil.copyfile(path, output / record["svg"])
            else:
                (output / record["svg"]).write_text(svg)
            record["status"] = "converted"
            if problem:
                target, answer = _question(problem)
                record.update(target=target, saved_answer=answer, calculated_answer=description["probabilities"][target])
                record["answer_matches"] = Fraction(record["calculated_answer"]) == Fraction(answer.replace(",", "."))
                if not record["answer_matches"]:
                    record.update(status="needs_review", reason="recovered graph probability differs from saved answer")
                record["solution_svg"] = f"solution/{asset}.svg"
                route = description["paths"][target]
                figure = overlay_original_svg(svg, graph, route) if record["conversion"] == "original_svg" else render_maze_svg(graph, route=route)
                (output / record["solution_svg"]).write_text(figure)
        except (ValueError, KeyError, OSError) as error:
            record.update(status="failed", reason=str(error))
        records.append(record)
    missing = sorted(set(by_asset) - {r["asset_id"] for r in records})
    if missing:
        records.extend({"asset_id":asset, "task": by_asset[asset]["source_problem_id"], "status":"failed", "reason":"source image missing"} for asset in missing)
    (output / "report.json").write_text(json.dumps(records, ensure_ascii=False, indent=2))
    _gallery(records, output)
    return records


def _gallery(records, output):
    cards = []
    for r in sorted(records, key=lambda r: r["task"]):
        details = r.get("reason", "Исходный SVG сохранён" if r.get("conversion") == "original_svg" else "PNG преобразован в SVG")
        if "calculated_answer" in r:
            details += f" · P({r['target']})={r['calculated_answer']} · в каталоге: {r['saved_answer']}"
        images = "".join(f'<figure><figcaption>{title}</figcaption><a href="{escape(r[key])}"><img src="{escape(r[key])}" loading="lazy"></a></figure>'
                         for key, title in (("source", "Исходник"), ("svg", "SVG"), ("solution_svg", "Путь к выбранному выходу")) if key in r)
        cards.append(f'<article class="{r["status"]}"><h2>{escape(r["task"])}</h2><p>{escape(details)}</p><div>{images}</div></article>')
    counts = {s:sum(r["status"] == s for r in records) for s in ("converted", "needs_review", "failed")}
    (output / "index.html").write_text('<!doctype html><html lang="ru"><meta charset="utf-8"><title>Лабиринты 320212 — проверка SVG</title>'
        '<style>body{font:16px system-ui;margin:24px;background:#f3f4f6;color:#172033}article{background:white;padding:18px;margin:18px 0;border:2px solid #d8e1eb;border-radius:12px}'
        'article.needs_review,article.failed{border-color:#c62f36}article>div{display:flex;flex-wrap:wrap;gap:18px}figure{margin:0;flex:1;min-width:240px}figcaption{margin-bottom:10px;color:#536278}img{width:100%;height:400px;object-fit:contain;background:white}h2{margin:0}</style>'
        f'<h1>Лабиринты группы 320212</h1><p>Всего {len(records)} · обработано: {counts["converted"]} · требуют проверки: {counts["needs_review"]} · ошибки: {counts["failed"]}.</p>'
        '<p>Проходы восстановлены из изображений. Ответы каталога использованы только для проверки. Зелёная линия показывает путь к запрошенному выходу, красные точки — места выбора на этом пути; тупики сохранены.</p>' + "".join(cards) + '</html>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--problems", type=Path)
    args = parser.parse_args()
    problems = json.loads(args.problems.read_text()) if args.problems else ()
    records = convert_directory(args.source, args.output, problems=problems)
    print(json.dumps({"total": len(records), "png_converted": sum(r.get("conversion") == "converted_png" for r in records),
        "svg_preserved": sum(r.get("conversion") == "original_svg" for r in records), "needs_review": [r["task"] for r in records if r["status"] == "needs_review"],
        "failed": [r["task"] for r in records if r["status"] == "failed"], "gallery": str(args.output / "index.html")}, ensure_ascii=False))
    return int(any(r["status"] in ("failed", "needs_review") for r in records))


if __name__ == "__main__":
    raise SystemExit(main())
