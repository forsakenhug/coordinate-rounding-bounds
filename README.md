# Coordinate Rounding Bounds

A dependency-free Python CLI for one pair of already matched 3D points in the same coordinate frame. It reports the smallest and largest possible displacement given each export's known rounding step and a decision tolerance. It uses exact rational arithmetic for the squared distance bounds.

    python coordinate_bounds.py --a=1.0000,0,0 --a-step 0.0001 --a-unit in --b=25.401,0,0 --b-step 0.001 --b-unit mm --tolerance-mm 0.001

Here, a raw 0.001 mm difference could be a real edit or just export rounding. The result is **inconclusive**. A step of zero means the coordinates are known exact. Steps use their own point's units, and tolerance uses millimetres.

- Exit 0, **within**: every displacement consistent with the stated bounds is at most the tolerance.
- Exit 1, **outside**: every such displacement exceeds the tolerance.
- Exit 3, **inconclusive**: the bounds contain outcomes on both sides of the tolerance.
- Exit 2: invalid CLI input.

Assumes independent nearest rounding per axis to a known uniform step at each point. Do not infer the step from displayed digit count, or use these bounds for truncation, unknown exporter error, unmatched points, or transformed coordinate frames. This is a point-level fixture and not a STEP parser or a verdict on CAD geometry, topology or mirrored features.

## Verify

    python -m unittest -v
