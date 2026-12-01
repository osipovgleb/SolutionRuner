"""Canonicalize audited source renderings of kilonewton metres per second."""

import re

from bs4 import BeautifulSoup

from ..probability.common import UnsupportedCondition

UNIT = r"\frac{\text{кН}\cdot\text{м}}{\text{с}}"
TRUNCATED = r"\left(\frac{\mathrm{kH}\cdot\mathrm{M}}{\mathrm{C}}\right)\cdot"


def _compact(unit):
    unit = unit.replace(r"\,", "").replace("·", r"\cdot")
    unit = re.sub(r"\\mathrm\{([мс])\}", r"\1", unit)
    return re.sub(r"\s+", "", unit)


_SOURCE_VARIANTS = frozenset(
    _compact(unit)
    for unit in (
        r"\frac{K_HH\cdotM}{C}",
        r"\frac{K\,\text{Н·м}}{\text{с}}",
        r"\frac{KH\cdotM}{C}",
        r"\frac{КН\cdotМ}{с}",
        r"\frac{\mathrm{КН}\cdot\mathrm{М}}{\mathrm{С}}",
        r"\frac{K\text{Н}\cdot\text{м}}{\text{с}}",
        r"\frac{KHH\cdotM}{C}",
        r"\frac{\mathrm{кН}\cdot\mathrm{м}}{\mathrm{с}}",
        r"\frac{K\,Н\cdotМ}{C}",
        r"\frac{\mathrm{кНН}\cdot\mathrm{м}}{\mathrm{с}}",
    )
)


def needs_repair(tail):
    compact = _compact(tail)
    if compact == TRUNCATED:
        return True
    unit, closing = compact[:-2], compact[-2:]
    if closing != ")." or unit not in _SOURCE_VARIANTS | {UNIT}:
        raise UnsupportedCondition(
            "the power unit must be kilonewton metres per second"
        )
    return unit != UNIT


def repaired(html):
    soup = BeautifulSoup(html, "html.parser")
    matches = [
        tag
        for tag in soup.select("[data-inline-latex]")
        if _compact(tag["data-inline-latex"]) in _SOURCE_VARIANTS | {TRUNCATED}
    ]
    if len(matches) != 1:
        raise UnsupportedCondition(
            "exactly one audited malformed power unit is required"
        )
    tag = matches[0]
    if _compact(tag["data-inline-latex"]) == TRUNCATED:
        tag.insert_after(").")
    tag["data-inline-latex"] = UNIT
    return str(soup)
