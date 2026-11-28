#!/usr/bin/env python3
"""
Parametric movement spacer/holder ring generator (ASCII STL output).

Produces a stepped washer: a wide outer step that registers against the
watch case's movement ledge, and a narrower inner bore that the NH35
movement's body passes through and rests inside.

*** ALL DEFAULT NUMBERS BELOW ARE PLACEHOLDERS BASED ONLY ON PUBLISHED ***
*** MOVEMENT SPECS. THEY ARE NOT MEASUREMENTS OF YOUR ACTUAL CASE.    ***
*** MEASURE YOUR CASE WITH CALIPERS AND EDIT THE VALUES BEFORE YOU    ***
*** PRINT OR MACHINE ANYTHING.                                       ***

Measurements you need to take off the real case (not the movement), and
the variable each one goes into:
  outer_dia        - inner diameter of the step/ledge the movement
                      holder currently sits on (where the OLD 5M42
                      holder registers against the case wall)
  bore_dia         - NH35 body diameter (27.4mm) plus the clearance you
                      want (0.1-0.2mm is typical for a slip fit, not a
                      worked one)
  ring_height      - how much extra height you need under the NH35 to
                      bring its dial/hand stack back up to where the
                      crystal expects it (NH35 ~5.32mm vs 5M42 ~4.3mm
                      is roughly a ~1.0mm difference, but your actual
                      number depends on where the crystal sits in YOUR
                      case, which you should check with a stacked
                      mock-up, not trust this number blindly)
  (ledge depth)    - how far down from the crystal seat that ledge sits.
                      There is no variable for this. Use it with the
                      dry-stack to decide ring_height + step_height.

Edit the PARAMETERS block below, then run:
    python3 make_ring_stl.py
This writes spacer_ring.stl in the same folder and runs the watertight
check in check_stl.py on the result.
"""

import struct

# ---------------- PARAMETERS (placeholders -- replace with your own) ----------------
outer_dia      = 29.5   # mm - case ledge diameter (UNVERIFIED GUESS, measure yours)
bore_dia       = 27.6   # mm - NH35 (27.4mm) + ~0.2mm clearance
ring_height    = 1.0    # mm - shim height to make up the 5M42->NH35 height difference
step_outer_dia = 28.5   # mm - optional upper lip that can support a re-cut dial
step_height    = 0.3    # mm - thickness of that lip, 0 to omit the step
segments       = 128    # smoothness of the circle approximation
# --------------------------------------------------------------------------------------

def profile():
    """Closed cross-section of the ring as (radius, z) points, counter-clockwise
    when viewed with radius on the x-axis and z up. Revolving this one profile
    gives a single closed surface, so there are no internal or overlapping faces
    where the lip meets the body."""
    r_out = outer_dia / 2.0
    r_bore = bore_dia / 2.0
    r_step = step_outer_dia / 2.0
    z_mid = ring_height
    z_top = ring_height + step_height

    if not (0 < r_bore < r_out):
        raise ValueError("bore_dia must be > 0 and smaller than outer_dia")
    if ring_height <= 0:
        raise ValueError("ring_height must be > 0")

    pts = [(r_bore, 0.0), (r_out, 0.0), (r_out, z_mid)]
    if step_height > 0:
        if not (r_bore < r_step <= r_out):
            raise ValueError("step_outer_dia must be > bore_dia and <= outer_dia")
        if r_step < r_out:
            pts.append((r_step, z_mid))   # shoulder where the OD steps in
        pts.append((r_step, z_top))
        pts.append((r_bore, z_top))
    else:
        pts.append((r_bore, z_mid))
    return pts

def build_solid():
    """Revolve the profile around the z-axis. Every vertex is computed once and
    shared by neighbouring faces, so the mesh is watertight and consistently
    wound (normals point outward)."""
    import math
    n = segments
    prof = profile()
    m = len(prof)
    cos_sin = [(math.cos(2*math.pi*k/n), math.sin(2*math.pi*k/n)) for k in range(n)]
    grid = [[(r*c, r*s, z) for (c, s) in cos_sin] for (r, z) in prof]

    tris = []
    for j in range(m):
        j2 = (j + 1) % m
        for k in range(n):
            k2 = (k + 1) % n
            a, b = grid[j][k], grid[j][k2]
            c, d = grid[j2][k2], grid[j2][k]
            tris.append((a, b, c))
            tris.append((a, c, d))
    return tris

def write_stl_ascii(tris, path, name="spacer_ring"):
    def normal(a, b, c):
        ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
        nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
        length = (nx**2+ny**2+nz**2) ** 0.5 or 1.0
        return nx/length, ny/length, nz/length

    with open(path, "w") as f:
        f.write(f"solid {name}\n")
        for a, b, c in tris:
            nx, ny, nz = normal(a, b, c)
            f.write(f"  facet normal {nx:.6f} {ny:.6f} {nz:.6f}\n")
            f.write("    outer loop\n")
            for v in (a, b, c):
                f.write(f"      vertex {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
            f.write("    endloop\n")
            f.write("  endfacet\n")
        f.write(f"endsolid {name}\n")

if __name__ == "__main__":
    tris = build_solid()
    out_path = "spacer_ring.stl"
    write_stl_ascii(tris, out_path)
    print(f"Wrote {out_path} with {len(tris)} triangles")
    print(f"Params used: outer_dia={outer_dia}mm bore_dia={bore_dia}mm "
          f"ring_height={ring_height}mm step_outer_dia={step_outer_dia}mm step_height={step_height}mm")

    from check_stl import check, read_ascii_stl
    result = check(read_ascii_stl(out_path))
    if result["ok"]:
        print(f"Mesh check: PASS (watertight, volume {result['volume_mm3']:.3f} mm^3)")
    else:
        print(f"Mesh check: FAIL ({result['bad_edges']} bad edges, "
              f"{result['bad_winding']} bad winding)")
        raise SystemExit(1)
