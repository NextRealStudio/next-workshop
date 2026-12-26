# Magnetic badge · six sets

How many badges can you assemble after other projects take their share? Can both magnets enter their pockets before the cover goes on? This example separates a stock check from a local geometry check. Neither changes inventory.

## Plan the hardware

[The bill of materials](bom.csv) includes one [base](badge-base.stl) and one [full cover](badge-cover.stl) per badge. Print availability is a separate constraint. The six-copy [hardware plan](plan.json) needs 24 M3 × 10 mm socket cap screws, 24 M3 nuts, 12 block magnets and **one shared 2.5 mm hex key**.

1. Copy [stock.csv](stock.csv) outside the repository. Fill in whole on-hand quantities, including reserved units. Enter `0` for known empty bins. Blank quantities are unknown and will fail validation.
2. To preview that copy with [Next Workshop](https://github.com/NextRealStudio/next-workshop), review the package first. With Node.js 22.14+ and npm, this command downloads the client if needed and parses the file locally. It does not create an account or upload stock.

```sh
npx --yes --ignore-scripts https://workshop.nexteverything.io/downloads/next-workshop-0.3.0.tgz import /path/to/filled-stock.csv
```

3. Preview does not populate a workspace. For an existing authorized workspace, confirm its stock and reservations, match the SKUs and verify that `BIT-25` is a tool. Send the contents of `plan.json` as the arguments to `plan_build`, or run the installed CLI from this directory. The request sends the plan online. It does not reserve or consume anything.

```sh
next-workshop plan "$(cat plan.json)"
```

An unknown SKU requires a mapping check. Do not silently substitute a different screw length. For local estimates, subtract reservations once before dividing available parts by the per-badge counts.

## Check both insertion paths

The [OpenSCAD source](badge.scad) produces the two printable pieces and a [10 × 3 × 2 mm reference magnet](magnet-reference.stl). The magnet mesh represents purchased hardware. Each check moves one magnet straight down 5 mm into the uncovered base until its top is flush.

Use the **full ZIP** from [Print Check 0.5.0-beta.1](https://github.com/NextRealStudio/print-check/releases/tag/v0.5.0-beta.1). Follow its `examples/fit/README.md` setup with Python 3.12. The desktop MCPB only checks sliced exports. From this badge directory, point `kit` to the prepared kit root.

```sh
kit=/absolute/path/to/print-check
export PRINT_CHECK_PYTHON="$kit/.venv/bin/python"
node "$kit/bin/print-check.mjs" assembly --root "$PWD" --spec left.json
node "$kit/bin/print-check.mjs" assembly --root "$PWD" --spec right.json
```

Both supplied paths returned `clear` across 13 poses each, with a swept-hull lower bound and final gap of **0.25 mm**. The requested minimum is 0.20 mm. After a CAD change, export fresh meshes, review both transforms and update the SHA-256 values in [left.json](left.json) and [right.json](right.json).

## Before a batch

The 4 mm base and 1.6 mm cover leave 4.4 mm of screw length for the nut and protrusion. A 2.4 mm nut would leave about 2 mm exposed. Check the actual nut, screw length, thread engagement, printed tolerances, magnet polarity and retention on one prototype. The path checks exclude the cover, fastening and magnetic forces.

© Next Everything Inc. Original example geometry, OpenSCAD source, exported meshes and planning files. No third-party CAD assets are bundled.
