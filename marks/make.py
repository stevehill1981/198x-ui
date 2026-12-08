#!/usr/bin/env python3
"""Build the kit's wordmark artwork from the family logo suite.

    python3 marks/make.py ~/Projects/198x/docs/plans/2026-10-05-logo-suite/vectors/assets

For each project it copies the suite's on-black and light wordmarks unchanged,
and writes a gloss variant of the on-black one for the masthead (record §7):
a highlight across the upper 46% of the letters at 42% white, clipped by the
letters' own outlines. The gloss is drawn inside the artwork, never laid over
it in CSS: an overlay sat out of line with the letters in Safari.

Each project's initial tile (its monogram in a rounded square, record §1) is
copied in colour, black and white, as are the family's `x` favicon and `8x`
tile. Code also gets its full "Code Like It's 198x" lockup. index.json records each
file's size so Wordmark.astro can reserve its box. Standard library only.
"""
import json, pathlib, re, shutil, sys

PROJECTS = ["code", "emu", "asm", "cat", "build", "debug", "isa", "play", "format", "studio"]
GLOSS_HEIGHT = 0.46
GLOSS_OPACITY = 0.42


def gloss(svg: str) -> str:
    m = re.match(r"(<svg[^>]*>)(.*)(</svg>)\s*$", svg, re.S)
    if not m:
        raise SystemExit("not a single-root SVG")
    head, body, tail = m.groups()
    shapes = re.sub(r"<title>.*?</title>", "", body, flags=re.S)
    if "<path" not in shapes:
        raise SystemExit("no outlines to clip the gloss to")
    clip = re.sub(r'\sfill="[^"]*"', "", shapes)
    w, h = size(head)
    return (f'{head}{body}<defs><clipPath id="g">{clip}</clipPath></defs>'
            f'<rect width="{w:g}" height="{h * GLOSS_HEIGHT:.2f}" fill="#fff" '
            f'fill-opacity="{GLOSS_OPACITY}" clip-path="url(#g)"/>{tail}')


def size(svg: str) -> tuple[float, float]:
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not vb:
        raise SystemExit("no viewBox")
    return float(vb.group(1)), float(vb.group(2))


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    src = pathlib.Path(sys.argv[1]).expanduser()
    out = pathlib.Path(__file__).parent
    index = {}
    jobs = [(p, f"{p}-colour.svg", f"{p}-light.svg") for p in PROJECTS]
    jobs.append(("code-full", "code-full-horizontal-colour.svg", "code-full-horizontal-light.svg"))
    for key, colour, light in jobs:
        on_black = (src / colour).read_text()
        (out / f"{key}-on-black.svg").write_text(on_black)
        (out / f"{key}-gloss.svg").write_text(gloss(on_black))
        shutil.copyfile(src / light, out / f"{key}-light.svg")
        w, h = size(on_black)
        index[key] = {"width": round(w, 2), "height": round(h, 2)}
    icons = [f"{p}-icon-{v}.svg" for p in PROJECTS for v in ("colour", "black", "white")]
    icons += [f"family-{k}-{v}.svg" for k in ("icon", "favicon") for v in ("colour", "black", "white")]
    for name in icons:
        shutil.copyfile(src / name, out / name)
    (out / "index.json").write_text(json.dumps(index, indent=2) + "\n")
    print(f"{len(jobs) * 3} wordmarks and {len(icons)} tiles written to {out}")


if __name__ == "__main__":
    main()
