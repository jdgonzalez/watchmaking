#!/usr/bin/env python3
"""
Watertight check for an ASCII STL (stdlib only).

Checks that:
  - every edge is shared by exactly two triangles (no holes, no overlaps),
  - each shared edge is used once in each direction (consistent winding),
  - the enclosed volume is positive (normals point outward).

Usage:
    python3 check_stl.py [spacer_ring.stl]
Exits 0 if the mesh passes, 1 if it does not.
"""

import sys
from collections import Counter


def read_ascii_stl(path):
    verts = []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if parts and parts[0] == "vertex":
                verts.append(tuple(float(p) for p in parts[1:4]))
    if len(verts) % 3:
        raise ValueError("vertex count is not a multiple of 3")
    return [tuple(verts[i:i+3]) for i in range(0, len(verts), 3)]


def check(tris, decimals=5):
    def key(v):
        return tuple(round(c, decimals) for c in v)

    directed = Counter()
    for tri in tris:
        ks = [key(v) for v in tri]
        for i in range(3):
            directed[(ks[i], ks[(i + 1) % 3])] += 1

    undirected = Counter()
    for (a, b), c in directed.items():
        undirected[frozenset((a, b))] += c

    bad_count = sum(1 for c in undirected.values() if c != 2)
    bad_winding = sum(1 for (a, b), c in directed.items()
                      if c != 1 or directed.get((b, a), 0) != 1)

    vol = 0.0
    for a, b, c in tris:
        vol += (a[0] * (b[1] * c[2] - b[2] * c[1])
                - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0

    return {
        "triangles": len(tris),
        "edges": len(undirected),
        "bad_edges": bad_count,
        "bad_winding": bad_winding,
        "volume_mm3": vol,
        "ok": bad_count == 0 and bad_winding == 0 and vol > 0,
    }


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "spacer_ring.stl"
    r = check(read_ascii_stl(path))
    print(f"{path}: {r['triangles']} triangles, {r['edges']} edges, "
          f"{r['bad_edges']} bad edges, {r['bad_winding']} bad winding, "
          f"volume {r['volume_mm3']:.3f} mm^3")
    print("PASS: watertight" if r["ok"] else "FAIL: mesh is not watertight")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
