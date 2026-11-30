# Maze converter implementation plan

**Goal:** Convert every available condition image in group 320212 to SVG using the parents' vector components and automatically recovered corridors.

**Architecture:** Detect the rectilinear wall grid from pixels, reconstruct its passage graph, identify the entrance/spider and exit labels, and render walls with the SVG parent palette and original vector spider/letter components. Existing SVGs remain byte-for-byte originals. Save an offline report and gallery; this conversion run does not publish catalog changes.

**Tech stack:** Installed Pillow, OpenCV, NumPy, Python XML, existing probability graph arithmetic.

**Constraints:** Current checkout only; preserve other edits; never infer walls from the saved answer; reject ambiguous connectivity/labels. Saved answers are independent validation only.

## Tasks
- [x] Download all 51 materialized condition assets with manifest, hashes and MIME types.
- [x] Add tests: automatic extraction agrees with the two audited PNG diagrams, original SVG preservation, self-contained SVG, scaled/transparent rasters, corruption rejection.
- [x] Implement component extraction, raster wall/grid recognition, graph tracing and parent-style SVG rendering in focused converter modules.
- [x] Run every unique image, compare recovered target probabilities with all saved answers, inspect contact sheets and resolve recognition failures. Two answer disagreements remain explicitly flagged for source review.
- [x] Save JSON report, side-by-side HTML gallery and reproducible CLI instructions; run relevant converter and probability tests (2811 passed).

## Review focus
- Thin missing walls must not become passages.
- Spider and labels must not be mistaken for walls.
- Dead ends remain in the sample space.
- Exit letters and positions must be recovered independently of answers.
- Unknown image layout must produce a reported failure, never a guessed SVG.

## Publication follow-up

- [x] Fixed missing short outer-wall segments between adjacent openings, confirmed against all PNG boundary junctions, and added regression coverage for 322943.
- [x] Bound group 320212 to `probability-maze-walks`; retained the park handler separately.
- [x] Published the approved explanations, 51 solution diagrams, and 49 condition SVG replacements through the common launcher with existing-solution policy `rewrite`.
- [x] Corrected source answers for 322947 to 0,125 and 323021 to 0,25 after the user's explicit instruction.
- [x] Normalized transient server image attributes during readback; verified idempotence.
- [x] Final Apply: `var/grid-polygon/runs/20261130T144514Z-group-320212/summary.json`, completed 51/51, zero failed stages.
- [x] Independent final readback verified 102 SVG hashes, all 51 solutions, no pending transformations, and Helpers Ready for all 51 problems. Relevant tests: 2950 passed.
