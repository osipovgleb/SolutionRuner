"""Replay exact condition repairs reviewed against original rendered formulas."""

import json
from dataclasses import replace
from pathlib import Path

from ..core.condition_transcriptions import transcribe_condition
from ..probability.common import rewrite
from ..triangles.isosceles.planner import _normalized_content, _section
from . import common

_REVIEWED = {
    row["condition_sha256"]: row
    for row in json.loads(
        Path(__file__).with_name("verified_condition_transcriptions.json").read_text()
    )
}


def repair(context):
    original = _section(_normalized_content(context), "condition")
    if original is None:
        return context, None, None
    prepared, corrected = transcribe_condition(
        context, original, _REVIEWED, validate=common.read
    )
    return prepared, original, corrected


def with_repair(plan, original, corrected):
    if corrected is None:
        return plan
    change = rewrite(original, "condition", "Условие", corrected)
    return replace(
        plan,
        condition_html=corrected,
        transformations=(change, *plan.transformations),
    )
