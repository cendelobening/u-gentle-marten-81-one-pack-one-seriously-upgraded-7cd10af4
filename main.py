#!/usr/bin/env python3
"""One Pack, One Seriously Upgraded Bowl.

Writes the upgraded instant-noodle recipe to <output_dir>/entry.txt.

Pure standard library only. Run: python3 main.py [output_dir]
(output_dir defaults to the OUTPUT_DIR env var, else "output").
"""

import os
import sys
import tempfile

RECIPE = """SMOKY GARLIC-BUTTER MISO RAMEN - one pack, seriously upgraded.

BROTH BOOST (400 ml water): 1 tbsp miso, 1 tsp soy sauce, 1/2 tsp sesame oil, 1 tsp butter, 1 clove garlic, grated, 1/4 tsp smoked paprika, 1 tsp chilli crisp.
PROTEIN: 60 g chicken thigh, thinly sliced.
VEG: 1 spring onion, sliced; 40 g spinach; 30 g sweetcorn.
EGG: 1 egg, soft-boiled 6.5 min.
TOPPINGS: 1 tsp sesame seeds, extra chilli crisp.

METHOD (10 min): 1. Boil water; whisk in miso, soy, sesame oil, paprika, seasoning sachet. 2. Add noodles and chicken; medium heat, 3 min, stir once. 3. Add spinach and corn; 1 min more. 4. Boil egg 6.5 min, cool, halve. 5. Bowl up; top with egg, onion, sesame, chilli crisp.

VARIATIONS: (1) Prawns not chicken, last 2 min, plus lime. (2) Veggie: tofu and mushrooms, 1 tsp peanut butter in broth.

TIPS: (1) Cook noodles in the boosted broth, not plain water. (2) Four minutes total keeps noodles springy, never soggy. (3) Finish with acid: lime lifts the richness."""

MAX_CHARS = 1000


def main(argv):
    # Resolve the output directory: argv, then env, then "output".
    if len(argv) > 1:
        out_dir = argv[1]
    elif os.environ.get("OUTPUT_DIR"):
        out_dir = os.environ["OUTPUT_DIR"]
    else:
        out_dir = "output"

    text = RECIPE.strip() + "\n"
    # Gate: /output/entry.txt must be UTF-8 text of 1..1000 chars, not
    # only whitespace. Validate before writing anything.
    if not (1 <= len(text) <= MAX_CHARS):
        raise SystemExit(f"recipe length {len(text)} chars, must be 1..{MAX_CHARS}")
    if not text.strip():
        raise SystemExit("recipe is only whitespace")

    data = text.encode("utf-8")
    os.makedirs(out_dir, exist_ok=True)
    final_path = os.path.join(out_dir, "entry.txt")

    # Atomic write via a temp file in the same directory, world-readable.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        os.chmod(tmp_path, 0o644)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, final_path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(final_path, 0o644)

    # Read back and verify byte-for-byte equality and mode 0644.
    with open(final_path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise SystemExit("read-back mismatch: entry.txt differs from recipe")
    mode = os.stat(final_path).st_mode & 0o777
    if mode != 0o644:
        raise SystemExit(f"entry.txt mode is {oct(mode)}, expected 0o644")

    print(f"Wrote {final_path} ({len(data)} bytes, {len(text)} chars, mode 0644)")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
