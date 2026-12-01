"""Read complete numeric-diagram questions before constructing the solid."""

import re

from ..core.errors import ContentPlanError
from .orthogonal_shapes import build
from .orthogonal_sources import DATA, source_bytes
from .prism_input import text


def read(html, source, *, quantity="volume"):
    if quantity not in {"volume", "surface"}:
        raise ContentPlanError("an explicit reviewed solid quantity is required")
    target = "объем" if quantity == "volume" else "площадь поверхности"
    raw = text(html, source)
    review = DATA["figures"].get(source)
    angles = r"двугранные углы (?:многогранника )?прямые"
    question = (
        rf"Найдите {target} пространственного креста, изображенного на рисунке и составленного из единичных кубов\."
        if review and review["shape"] == "unit_cross"
        else (
            rf"Найдите {target} многогранника, изображенного на рисунке"
            rf"(?: \(все {angles}\)|\. Все {angles}|, все двугранные углы которого прямые)\."
        )
    )
    if not re.fullmatch(question, raw):
        raise ContentPlanError(
            "one complete reviewed orthogonal quantity question is required"
        )
    source_bytes(source)
    review = DATA["figures"][source]
    return build(review["shape"], review["given"]), review["shape"]
