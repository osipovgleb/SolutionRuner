"""Publish verified maze SVGs and the approved explanation of sequential choices."""

from dataclasses import replace
from fractions import Fraction
import hashlib
import json
from pathlib import Path

from bs4 import BeautifulSoup

from solution_runner.converters.maze_render import overlay_original_svg, render_maze_svg
from solution_runner.pipelines.core.numbers import format_answer
from solution_runner.pipelines.core.content_readback import _presentation_html

from . import solution_diagrams
from .bernoulli import fmt
from .common import UnsupportedCondition, line, normalize, require_content, rewrite
from .walk_graphs import _MAZE, forward_paths

ASSETS = Path(__file__).with_name("assets")
MODELS = json.loads((ASSETS / "maze_models.json").read_text())
BY_HASH = {digest: model for model in MODELS for digest in (model["source_sha256"], model["condition_sha256"])}
KEY = "generated_maze_route"
ALT = "Путь к выбранному выходу; красные точки отмечают развилки с выбором"


def _read(context, data):
    if not isinstance(data, bytes):
        raise UnsupportedCondition("current maze image bytes are required")
    model = BY_HASH.get(hashlib.sha256(data).hexdigest())
    if model is None:
        raise UnsupportedCondition("maze image needs verified passage recognition")
    svg = (ASSETS / model["condition_filename"]).read_text()
    if hashlib.sha256(svg.encode()).hexdigest() != model["condition_sha256"]:
        raise UnsupportedCondition("verified maze SVG changed")
    content = context.get("normalized_content") or {}
    condition = next((s for s in content.get("sections", []) if s.get("key") == "condition"), None)
    if condition is None or len(condition.get("asset_keys", [])) != 1:
        raise UnsupportedCondition("one maze condition diagram is required")
    assets = [a for a in content.get("assets", []) if a["asset_key"] in condition["asset_keys"]]
    if len(assets) != 1:
        raise UnsupportedCondition("one current maze asset is required")
    asset = assets[0]
    soup = BeautifulSoup(condition["html"], "html.parser")
    images = soup.find_all("img")
    if len(images) != 1 or images[0].get("data-asset-id") != asset["asset_id"] or images[0].get("data-asset-key") != asset["asset_key"]:
        raise UnsupportedCondition("visible maze does not match the attached image")
    images[0].decompose()
    for node in soup.find_all("var"):
        if node.get("data-math-identifier") != node.get_text():
            raise UnsupportedCondition("invalid exit identifier")
        node.unwrap()
    clean = {**condition, "html": str(soup), "asset_keys": []}
    stripped = {**context, "normalized_content": {**content, "assets": [], "sections": [clean if s is condition else s for s in content["sections"]]}}
    _, _, answer, solution, text = require_content(stripped)
    match = _MAZE.fullmatch(normalize(text))
    if match is None:
        raise UnsupportedCondition("unsupported complete maze condition")
    graph = {**model["graph"], "destinations": {int(k):v for k,v in model["graph"]["destinations"].items()}}
    if "label_regions" in graph:
        graph["label_regions"] = {int(k):v for k,v in graph["label_regions"].items()}
    target = match["target"]
    selected = [(path, factors) for leaf, path, factors in forward_paths(len(graph["nodes"]), graph["edges"], graph["start"])
                if graph["destinations"].get(leaf) == target]
    if len(selected) != 1:
        raise UnsupportedCondition("target must be one unique boundary exit")
    route, factors = selected[0]
    solution_svg = overlay_original_svg(svg, graph, route) if model["original_svg"] else render_maze_svg(graph, route=route)
    return content, condition, asset, answer, solution, graph, target, factors, svg, solution_svg


def diagram_specs(context, *, condition_asset_bytes=None):
    *_, condition_svg, solution_svg = _read(context, condition_asset_bytes)
    condition = next(s for s in context["normalized_content"]["sections"] if s["key"] == "condition")
    return (solution_diagrams.spec(condition["asset_keys"][0], condition_svg), solution_diagrams.spec(KEY, solution_svg))


def _explanation(target, factors, figure):
    choices = [f for f in factors if f != 1]
    value = Fraction(1)
    for factor in choices:
        value *= factor
    words = {2:"двух развилок", 3:"трёх развилок", 4:"четырёх развилок", 5:"пяти развилок", 6:"шести развилок"}
    html = f"<p>Красными точками отмечены развилки на пути к выходу {target}, где пауку нужно сделать выбор.</p>" + figure
    html += "<p>Паук не может возвращаться назад. "
    if choices and all(f == Fraction(1,2) for f in choices):
        where = "на отмеченной развилке" if len(choices) == 1 else "на каждой из этих " + words.get(len(choices), str(len(choices))+" развилок")
        html += f"Поэтому {where} у него остаётся два возможных продолжения, из которых только одно ведёт к выходу {target}. Вероятность правильного выбора на каждой развилке равна:</p>"
    elif choices:
        html += f"После исключения обратного хода на последовательных развилках остаётся {', '.join(str(f.denominator) for f in choices)} возможных продолжения. На каждой из них только один путь ведёт к выходу {target}. Вероятности правильного выбора равны:</p>"
    else:
        html = f"<p>Зелёной линией отмечен путь к выходу {target}.</p>" + figure + "<p>Паук не может возвращаться назад. На всём пути у него только одно продолжение, поэтому он обязательно придёт к нужному выходу.</p>"
    if choices:
        if len(set(choices)) == 1:
            html += line("=".join(f"P_{i}" for i in range(1, len(choices)+1))+"="+fmt(choices[0]))
        else:
            html += line(r",\quad ".join(f"P_{i}="+fmt(f) for i,f in enumerate(choices,1)))
    if choices:
        html += f"<p>Чтобы попасть к выходу {target}, нужно правильно выбрать путь на всех отмеченных развилках. По правилу умножения вероятностей:</p>"
    answer = format_answer(value)
    steps = [r"\cdot ".join(fmt(f) for f in choices) or "1", fmt(value), answer.replace(",", "{,}")]
    html += line(f"P({target})=" + "=".join(s for i,s in enumerate(steps) if i == 0 or s != steps[i-1]))
    html += "<p>Повороты без разветвления не меняют вероятность: в таких местах у паука только один путь вперёд.</p>"
    return answer, html


def build_context_repair_plan(context, *, condition_asset_bytes=None, generated_solution_assets=()):
    content, condition, asset, answer, solution, _, target, factors, condition_svg, solution_svg = _read(context, condition_asset_bytes)
    figure, key, changes = solution_diagrams.image(content, KEY, ALT, svg=solution_svg, generated=generated_solution_assets)
    value, html = _explanation(target, factors, figure)
    html = _presentation_html(html)
    if solution:
        solution = {**solution, "html": _presentation_html(solution["html"])}
    plan = solution_diagrams.repair(condition, answer, solution, value, html, (key,), changes)
    if condition_svg.encode() == condition_asset_bytes:
        return plan
    digest = hashlib.sha256(condition_svg.encode()).hexdigest()
    prepared = [a for a in generated_solution_assets if a["asset_key"] == asset["asset_key"] and a["sha256"] == digest]
    if len(prepared) != 1:
        raise UnsupportedCondition("verified condition SVG must be prepared before replacement")
    new = prepared[0]
    soup = BeautifulSoup(condition["html"], "html.parser")
    image = soup.find("img")
    image["data-asset-id"], image["src"] = new["source_asset_id"], new["url"]
    image["alt"] = "Лабиринт с входом и выходами A, B, C, D"
    asset_change = {"transformation_target_id":"asset:"+asset["asset_key"], "operation":"rewrite", "value": {
        "asset_key":asset["asset_key"], "asset_id":new["source_asset_id"], "url":new["url"], "kind":"ordinary_image",
        "alt":image["alt"], "parent_target_id":"section:"+condition.get("section_id", "condition:1"), "position":0, "html":str(image)}}
    condition_change = rewrite(condition, "condition", condition.get("title", "Условие"), str(soup))
    condition_change["value"]["asset_keys"] = list(condition["asset_keys"])
    return replace(plan, transformations=(asset_change, condition_change, *plan.transformations))
