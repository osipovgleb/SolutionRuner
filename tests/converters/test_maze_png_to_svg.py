"""Recover passage topology from pixels independently of saved answers."""

import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image
from xml.etree import ElementTree as ET

from solution_runner.converters import maze_geometry
from solution_runner.converters.maze_symbols import identify_symbols, load_letter_templates
from solution_runner.converters.maze_render import render_maze_svg
from solution_runner.converters.maze_components import parent_components

ASSETS = Path(__file__).parents[2] / "src/solution_runner/pipelines/probability/assets"
EVIDENCE = json.loads((ASSETS / "maze_diagrams.json").read_text())


@pytest.mark.parametrize("asset", [k for k, v in EVIDENCE.items() if v["extension"] == ".png"])
@pytest.mark.parametrize("scale", [1, 0.6])
def test_pixels_recover_every_audited_corridor_and_boundary_opening(asset, scale):
    entry = EVIDENCE[asset]
    image = Image.open(ASSETS / (asset + ".png")).convert("RGBA")
    if scale != 1:
        image = image.resize(tuple(round(v * scale) for v in image.size))
    graph = maze_geometry.analyze_walls(np.asarray(image))
    expected = np.asarray(entry["nodes"]) * scale
    actual = np.asarray(graph["nodes"])
    assert len(actual) == len(expected)
    distances = np.linalg.norm(actual[:, None, :] - expected[None, :, :], axis=2)
    matches = distances.argmin(axis=1)
    assert len(set(matches)) == len(expected)
    # The old hand transcription used approximate pixel centers (up to 12 px).
    assert distances.min(axis=1).max() < 14 * scale
    assert {tuple(sorted((int(matches[a]), int(matches[b])))) for a, b in graph["edges"]} == {
        tuple(sorted(edge)) for edge in entry["edges"]
    }


def test_empty_or_unstructured_image_is_rejected():
    with pytest.raises(ValueError, match="wall|grid"):
        maze_geometry.analyze_walls(np.full((300, 400, 4), 255, dtype=np.uint8))


@pytest.mark.parametrize("asset", [k for k, v in EVIDENCE.items() if v["extension"] == ".png"])
@pytest.mark.parametrize("scale", [1, 0.6])
def test_exit_letters_and_spider_are_recognized_independently_of_saved_answers(asset, scale):
    image = Image.open(ASSETS / (asset + ".png")).convert("RGBA")
    if scale != 1:
        image = image.resize(tuple(round(v * scale) for v in image.size))
    graph = identify_symbols(image, maze_geometry.analyze_walls(image), load_letter_templates())
    entry = EVIDENCE[asset]
    for node, letter in graph["destinations"].items():
        nearest = min(range(len(entry["nodes"])), key=lambda i: np.linalg.norm(
            np.asarray(graph["nodes"][node]) - np.asarray(entry["nodes"][i])*scale))
        assert entry["destinations"][str(nearest)] == letter
    assert np.linalg.norm(np.asarray(graph["nodes"][graph["start"]]) - np.asarray(entry["nodes"][entry["start"]])*scale) < 14*scale
    svg = render_maze_svg(graph)
    root = ET.fromstring(svg)
    assert "<image" not in svg and "href=" not in svg and "clip-path" not in svg
    assert len(root.findall(".//*[@id='spider']")) == 1
    assert set(n.get("id") for n in root.findall(".//*[@id]")) >= {
        "walls", "label-A", "label-B", "label-C", "label-D", "label-entrance"
    }
    # The SVG contains the original spider paths, not a substitute icon.
    assert all(path.get("d") in svg for path in parent_components()["spider"]["paths"])


def test_erased_spider_does_not_produce_a_successful_recognition():
    asset = "5a06b63b-b7a3-4479-a05a-84b279d30f2c"
    image = np.asarray(Image.open(ASSETS / (asset + ".png")).convert("RGBA")).copy()
    graph = maze_geometry.analyze_walls(image)
    image[345:414, 567:634] = 255
    with pytest.raises(ValueError, match="spider"):
        identify_symbols(image, graph, load_letter_templates())


def test_an_obstructed_corridor_is_rejected_instead_of_copying_the_old_graph():
    image = np.asarray(Image.open(ASSETS / "5a06b63b-b7a3-4479-a05a-84b279d30f2c.png").convert("RGBA")).copy()
    image[185:232, 145:259] = (0, 0, 0, 255)
    with pytest.raises(ValueError, match="disconnected|openings"):
        maze_geometry.analyze_walls(image)


def test_batch_keeps_original_svg_bytes_and_rejects_unknown_svg(tmp_path):
    from solution_runner.converters.maze_png_to_svg import convert_directory
    import shutil

    source = tmp_path / "input"
    source.mkdir()
    asset = "e3f8ce57-d538-4523-8a07-059b58b51138"
    original = ASSETS / (asset + ".svg")
    shutil.copyfile(original, source / original.name)
    (source / "unknown.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
    (tmp_path / "output/svg").mkdir(parents=True)
    (tmp_path / "output/svg/unknown.svg").write_text("stale conversion")
    records = convert_directory(source, tmp_path / "output")
    assert records[0]["status"] == "converted"
    assert records[1]["status"] == "failed"
    assert (tmp_path / "output/svg" / original.name).read_bytes() == original.read_bytes()
    assert not (tmp_path / "output/svg/unknown.svg").exists()


def test_solution_marks_only_the_two_real_choices_on_the_path_to_d():
    from solution_runner.pipelines.probability.walk_graphs import forward_paths

    asset = "5a06b63b-b7a3-4479-a05a-84b279d30f2c"
    image = Image.open(ASSETS / (asset + ".png")).convert("RGBA")
    graph = identify_symbols(image, maze_geometry.analyze_walls(image), load_letter_templates())
    route = next(path for leaf, path, _ in forward_paths(len(graph["nodes"]), graph["edges"], graph["start"])
                 if graph["destinations"].get(leaf) == "D")
    root = ET.fromstring(render_maze_svg(graph, route=route))
    markers = root.findall(".//*[@id='solution-choices']/{http://www.w3.org/2000/svg}circle")
    assert len(markers) == 2
    points = [(float(n.get("cx")), float(n.get("cy"))) for n in markers]
    for expected in (EVIDENCE[asset]["nodes"][8], EVIDENCE[asset]["nodes"][9]):
        assert min(np.linalg.norm(np.asarray(p)-expected) for p in points) < 14
    assert all(n.get("fill") == "#FF0000" for n in markers)
    assert "solution-choices" not in render_maze_svg(graph)


def test_adjacent_entrance_and_exit_keep_the_short_wall_between_them():
    models = json.loads((ASSETS / "maze_models.json").read_text())
    model = next(m for m in models if "27568e8f-2b4e-4ea8-95ec-7d0a858b35fe" in m["condition_filename"])
    graph = {**model["graph"], "destinations": {int(k):v for k,v in model["graph"]["destinations"].items()},
             "label_regions": {int(k):v for k,v in model["graph"]["label_regions"].items()}}
    root = ET.fromstring(render_maze_svg(graph))
    x, y = graph["xs"][-1]-graph["step"]*0.1, graph["ys"][1]
    rects = root.findall(".//*[@id='walls']/{http://www.w3.org/2000/svg}rect")
    assert any(float(r.get("x")) <= x <= float(r.get("x"))+float(r.get("width")) and
               float(r.get("y")) <= y <= float(r.get("y"))+float(r.get("height")) for r in rects)
