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

Measurements you need to take off the real case (not the movement):
  case_ledge_dia   - inner diameter of the step/ledge the movement
                      holder currently sits on (where the OLD 5M42
                      holder registers against the case wall)
  case_ledge_depth - how far down from the crystal seat that ledge sits
  bore_clearance   - how much extra over the NH35's 27.4mm body you
                      want for the bore (0.1-0.2mm is typical for a
                      press/slip fit, not a worked one)
  shim_height      - how much extra height you need under the NH35 to
                      bring its dial/hand stack back up to where the
                      crystal expects it (NH35 ~5.32mm vs 5M42 ~4.3mm
                      is roughly a ~1.0mm difference, but your actual
                      number depends on where the crystal sits in YOUR
                      case, which you should check with a stacked
                      mock-up, not trust this number blindly)

Edit the PARAMETERS block below, then run:
    python3 make_ring_stl.py
This writes spacer_ring.stl in the same folder.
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

def circle_pts(radius, z, n):
    import math
    return [(radius * math.cos(2*math.pi*i/n), radius * math.sin(2*math.pi*i/n), z) for i in range(n)]

def ring_tris(r_outer, r_inner, z0, z1, n, outer_pts0=None, outer_pts1=None, inner_pts0=None, inner_pts1=None):
    """Build a tube wall (outer cyl, inner cyl, top annulus, bottom annulus) between z0 and z1."""
    tris = []
    o0 = outer_pts0 or circle_pts(r_outer, z0, n)
    o1 = outer_pts1 or circle_pts(r_outer, z1, n)
    i0 = inner_pts0 or circle_pts(r_inner, z0, n)
    i1 = inner_pts1 or circle_pts(r_inner, z1, n)
    for k in range(n):
        k2 = (k+1) % n
        # outer wall
        tris.append((o0[k], o0[k2], o1[k2]))
        tris.append((o0[k], o1[k2], o1[k]))
        # inner wall
        tris.append((i0[k2], i0[k], i1[k]))
        tris.append((i0[k2], i1[k], i1[k2]))
        # top annulus
        tris.append((o1[k], o1[k2], i1[k2]))
        tris.append((o1[k], i1[k2], i1[k]))
        # bottom annulus
        tris.append((i0[k], i0[k2], o0[k2]))
        tris.append((i0[k], o0[k2], o0[k]))
    return tris

def build_solid():
    n = segments
    r_out = outer_dia / 2.0
    r_bore = bore_dia / 2.0
    r_step = step_outer_dia / 2.0

    z_base = 0.0
    z_mid = ring_height
    z_top = ring_height + step_height

    tris = []
    # main body: outer_dia OD, bore_dia ID, from z_base to z_mid
    tris += ring_tris(r_out, r_bore, z_base, z_mid, n)

    if step_height > 0:
        # upper lip: step_outer_dia OD, bore_dia ID, from z_mid to z_top
        tris += ring_tris(r_step, r_bore, z_mid, z_top, n)
        # exposed shoulder where OD steps down from r_out to r_step at z_mid
        o_wide = circle_pts(r_out, z_mid, n)
        o_narrow = circle_pts(r_step, z_mid, n)
        for k in range(n):
            k2 = (k+1) % n
            tris.append((o_wide[k], o_wide[k2], o_narrow[k2]))
            tris.append((o_wide[k], o_narrow[k2], o_narrow[k]))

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
