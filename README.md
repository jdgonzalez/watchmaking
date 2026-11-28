# NH35 → Seiko 5M42 Movement Spacer Ring

Parametric spacer/movement-holder ring generator for fitting a **Seiko NH35**
automatic movement into a case originally built for a **Seiko 5M42 Kinetic**
movement (e.g. ref. 5M42-0B09, Kinetic Sports 100).

## Why

The 5M42 Kinetic caliber is discontinued and movements are getting scarce.
The NH35 is the closest widely-available, similarly-sized replacement:

| | 5M42 | NH35 |
|---|---|---|
| Diameter | 27.6mm | 27.4mm |
| Casing diameter | 27mm | 27mm (7S26/4R35 family lineage) |
| Height | 4.3mm | 5.32mm |

The movements are close enough in footprint that a 3D-printed or machined
spacer ring can take up the height difference and center the NH35 in the
original case, rather than needing a whole new case.

## ⚠️ Before you print or cut anything

**The default parameters in `make_ring_stl.py` are placeholders based only on
published movement specifications — they are NOT measurements of any actual
5M42-0B09 case.** Nobody has published the case's interior dimensions (ledge
diameter, ledge depth, crystal clearance), so the stock STL in this repo is
for visualizing the shape only.

Before fabricating a ring you intend to actually install:

1. Remove the old movement/holder and measure the case's inner ledge
   diameter and depth with calipers.
2. Dry-stack the bare NH35 + hands next to your crystal to find the real
   height gap you need to shim.
3. Edit the parameters at the top of `make_ring_stl.py` with your real
   numbers.
4. Re-run the script, print a test ring in cheap PLA, and dry-fit before
   committing to metal or touching the dial.

A vintage case is a one-way door if a ring is machined too tight — measure
twice.

## Usage

```bash
python3 make_ring_stl.py
```

Generates `spacer_ring.stl` in the working directory, then checks that the
mesh is watertight. No dependencies beyond the Python 3 standard library.

To check any STL on its own:

```bash
python3 check_stl.py spacer_ring.stl
```

It fails if any edge is not shared by exactly two triangles, if the winding
is inconsistent, or if the volume is not positive.

### Parameters (edit in the script)

| Variable | Meaning |
|---|---|
| `outer_dia` | Case ledge inner diameter (what centers the ring in the case). Measure it. |
| `bore_dia` | Movement body diameter + clearance (NH35 is 27.4mm, add 0.1-0.2mm) |
| `ring_height` | Shim thickness to make up the height difference. Confirm with a dry-stack. |
| `step_outer_dia` / `step_height` | Optional lip to support a re-cut dial |
| `segments` | Circle smoothness (triangle count) |

The case ledge depth has no variable. Use it with the dry-stack to choose
`ring_height` and `step_height`.

## License

Public domain / do whatever you want with it. No warranty — this is a
repair aid, not a certified fit.
