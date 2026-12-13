# The Great Egg Jailbreak v3

One image: inside a fridge at 3 a.m., eggs escape their carton under a warm bulb. A hero egg climbs a spoon ladder, a lookout shades its eyes, a rope pair makes its descent in the centre-right, sleepers doze in the carton and among the bottles, and below — closer than before, tied to the escape by bright fall lines — the one who didn't make it: a cracked splat with X X eyes and a bright yolk.

The v3 fixes aim at thumbnail readability: the lower shelf is raised to kill the dead middle band, the hanging egg fills that band, the rope is thick pale spaghetti, the spoon leans steeply as a ladder, and the shelf light pools are lifted while keeping the night mood.

Program: `main.py`, Python standard library only. It hand-rolls a raster toolkit (filled ellipses, polygons, thick lines, rounded rectangles, radial glow, painter's order back-to-front) into a 1024x1024 framebuffer and writes a valid PNG with `zlib` + `struct` to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`). Deterministic, no randomness, no text.
