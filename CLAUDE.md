# Project context for Claude Code

This repo generates a parametric spacer ring to fit a Seiko NH35 automatic
movement into a case built for the discontinued Seiko 5M42 Kinetic caliber
(reference **5M42-0B09**, Kinetic Sports 100, 40mm case, 1997).

## Background

- The 5M42 is a Seiko Kinetic (AGS/auto-generating) caliber. Seiko
  discontinued the caliber; movements are getting scarce. Capacitor failures
  (most common fault) are fixable with an MT920 rechargeable cell retrofit —
  that's a separate, non-destructive repair and doesn't need this repo.
- This repo is for the case where the goal is either a dead movement beyond
  repair, or a deliberate move off Kinetic to a mechanical automatic.
- The NH35 was chosen as the replacement candidate because it's the closest
  widely-available movement in physical footprint:

  | Spec | 5M42 | NH35 |
  |---|---|---|
  | Diameter | 27.6mm | 27.40mm |
  | Casing diameter | 27mm | 27mm (shared lineage: 7S26 → 4R35/36 → NH35/36) |
  | Height | 4.3mm | 5.32mm |

  The ~1mm height difference is what the spacer ring exists to absorb.

## Open/unverified items (do not assume these are solved)

- **The case's actual interior dimensions are unverified.** No published
  source (Seiko's own 5M42 service manual, Caliber Corner, watch forums)
  gives the 5M42-0B09 case's inner ledge diameter or ledge depth — those are
  movement specs, not case specs. The ring's default dimensions in
  `make_ring_stl.py` are placeholders derived only from the movement specs
  above, not from a measured case.
- Before fabricating anything real: measure the case's inner ledge diameter
  and depth with calipers (movement/holder removed), and dry-stack the bare
  NH35 + hands against the crystal to confirm the actual height gap, not the
  nominal 1.0mm implied by the spec sheet alone.
- User is handling dial re-drilling/re-gluing, hands, and stem length
  themselves — out of scope for this repo's script.

## Files

- `make_ring_stl.py` — pure-Python (stdlib only) STL generator for the
  spacer ring. Parameters are at the top of the file: `outer_dia`,
  `bore_dia`, `ring_height`, `step_outer_dia`, `step_height`, `segments`.
  Run with `python3 make_ring_stl.py`, writes `spacer_ring.stl`.
- `check_stl.py` — stdlib-only watertight check (edge manifoldness, winding,
  positive volume). `make_ring_stl.py` runs it after writing the STL; run it
  alone with `python3 check_stl.py spacer_ring.stl`.
- `spacer_ring.stl` — output of the script at its current placeholder
  parameters. Visualization only, not a verified fit.
- `README.md` — fuller usage notes and the measurement checklist.

## Guidance for future work in this repo

- Treat any dimension not sourced from an actual caliper measurement of the
  physical case as unverified, and say so plainly rather than presenting a
  guess as a fit-ready number.
- If asked to "finalize" or "generate the real file," check whether the
  parameters in `make_ring_stl.py` have been updated from the placeholder
  values documented above before treating the output as fabrication-ready.
- Recommend a test print in cheap PLA and a dry fit before anything is cut
  in metal or the original dial is modified — this is a one-way door on a
  vintage case.
