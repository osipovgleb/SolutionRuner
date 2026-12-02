"""Use the published arithmetic selection for reviewed exercises without a figure."""

from dataclasses import replace

import sympy as sp

from .exam_trigonometric_log_common import numeric_bases
from .power_arithmetic import clean

_ARITHMETIC_SELECTIONS = (
    # 484547 / 513713
    (r"\frac{2\cos^{2}x+3\sin x-3}{\cos x}=0", "5/2", "4"),
    # 500961 / 501195
    (r"2\sin^{2}(\frac{3\pi}{2}+x)=\cos x", "-3/2", "0"),
    # 500447 / 630694, 630701, 630708
    (r"\log_{(9)}(\sqrt{2}\sin x+\sin 2x+9)=1", "-7/2", "-2"),
    (r"\log_{(6)}(\sqrt{3}\cos x+\sin 2x+6)=1", "1", "5/2"),
    (r"\log_4(\sin x+\sin 2x+16)=2", "-4", "-5/2"),
    # 505236 / 517499
    (r"0{,}4^{\sin x}+2{,}5^{\sin x}=2", "2", "7/2"),
    # 547301 / 706631
    (r"\log_2\sin 2x+\log_{(\frac{1}{2})}\cos x=\frac{1}{2}", "-1/2", "3"),
    # 500637 / 519681, 661273, 661313
    (r"4\tg^{2}x-\frac{3}{\sin(\frac{3\pi}{2}+x)}+3=0", "5/4", "4"),
    (r"3\tg^{2}x-\frac{5}{\cos x}+5=0", "-3", "-3/2"),
    (r"5\tg^{2}x+\frac{3}{\cos x}+3=0", "-5/2", "-1"),
)


def retain_arithmetic_selection(analysis):
    if analysis.selection_method != "circle" or analysis.bounds[2:] != (True, True):
        return analysis
    formula = clean(numeric_bases(analysis.original))
    for candidate, lo, hi in _ARITHMETIC_SELECTIONS:
        if formula == clean(numeric_bases(candidate)) and analysis.bounds[:2] == (
            sp.Rational(lo),
            sp.Rational(hi),
        ):
            return replace(
                analysis,
                selection_method="inequalities",
                image_position="none",
                circle_note=False,
            )
    return analysis
