# Cubic extrema group 77419

Implement in the current checkout, without preview approval or extra worktrees.

- Read all 31 conditions; parse the complete question independently of saved answers.
- Register category 12 / theme cdaee0f0-03d2-46e9-b815-80293d4facac / group 33d813a2-a724-40e1-92a9-0f505159cc66 in calculus profiles.
- Add a polynomial extrema handler with exact derivative roots, ordered root alternatives, derivative signs and the requested maximum/minimum.
- Build all SVG diagrams in code from SVG primitives, retaining the parent's axis, green derivative signs, blue monotonicity arrows, labels and compact proportions. No static child pictures or parent-asset reuse.
- Normalize every condition to one paragraph containing the formula inline.
- Test alternative roots, minimum at 16, incorrect stored answers, unsupported functions, formula layout, dynamic SVG labels/signs, and repeat-apply readback.
- Perform a full read-only run and then Apply with all existing solutions rewritten, as requested without preview. Verify all 31 conditions, answers, solution SVGs and Helpers.

## Completed scope and verification

- The shared `function_sign_chart.py` renderer supports arbitrary point counts, repeated derivative roots without false extrema, interval/union domains, and angular above-axis restriction arrows. The ln(5x) example produces an open zero and a rightward corner arrow.
- Polynomial analysis supports degrees 2–6 and exact real derivative roots; ambiguous requested extrema fail closed. The group uses the shared renderer without static image reuse.
- Apply completed 31/31 with zero failed stages: `var/grid-polygon/runs/20261130T215710Z-group-77419/summary.json`.
- Independent readback verified all 31 single-paragraph conditions, root alternatives, generated SVG hashes, correct answers and absence of pending transformations. Helpers Ready: 31/31.
- Eight corrupted source answers were corrected, listed in `var/group-77419/answer-audit.json`.
- Relevant new and registry checks: 148 passed. A broader calculus run found the pre-existing unrelated 508348 registration expectation mismatch; confirmed unchanged in HEAD profiles and recorded in `docs/function-sign-chart.md`.
