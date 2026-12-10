# 198x-ui — agent context

Shared design tokens and Astro components for the 198x family sites. Human
documentation is [`README.md`](README.md) and [`WORDMARK.md`](WORDMARK.md);
this file is the operational context for working *on* the kit.

This repo sits beside the 198x family's private coordination repository rather than inside it — it is
`stevehill1981/198x-ui`, not a `*198x` org repo, the same posture as
[`house-style`](https://github.com/stevehill1981/house-style). It is still bound
by the 198x family's decisions, which are private and not part of this repository.

## The one thing to understand first

**Nothing in this repo builds or runs.** There is no `package.json` and no CI;
the only tests are the contrast checker's, in `scripts/`. It is consumed by *checkout*: each site clones this repo into
a gitignored `_198x-ui/` at a pinned tag and imports from it.

Two consequences, and they are the whole shape of working here:

- **A change is unverified until a consuming site builds against it.** "It looks
  right" is the entire feedback loop this repo offers on its own. Use the recipe
  below instead.
- **A change moves every site at once, on their next pin bump.** There is no
  intermediate place for a mistake to be caught. That is why sites pin tags
  rather than tracking `main`.

## Verifying a change

Start with the tests and the contrast gate. The tests cover the contrast
checker and the layout primitives' build-time guards; the gate measures every
text pair in `contrast-pairs.json` against `tokens.css`:

```bash
node --test scripts/*.test.mjs && node scripts/check-contrast.mjs
```

Then build a consuming site, below.

Build a real consuming site against your working copy. `play198x.github.io` is
the cheapest — one route, and it carries the family's accessibility gate:

```bash
SITE=<path to your play198x.github.io checkout>
WORK=$(mktemp -d)
rsync -a --exclude node_modules --exclude dist --exclude _198x-ui --exclude .git "$SITE/" "$WORK/"
ln -s "$SITE/node_modules" "$WORK/node_modules"
rsync -a --exclude .git ~/Projects/198x-ui/ "$WORK/_198x-ui/"   # your working copy

cd "$WORK"
npx astro build            # not `npm run build` — its prebuild would overwrite _198x-ui
node scripts/a11y-sweep.mjs
```

`a11y-sweep.mjs` runs axe over every built route in **light and dark passes** and exits
non-zero on anything serious or critical. Half this family's contrast defects
exist in only one pass, which is why it sweeps both; in v1, both passes must render the light page (a reader who prefers dark gets it until the dark spec). It needs Chromium:
`npx playwright install chromium` once.

**Reproduce the defect before fixing it.** Point `_198x-ui/` at the pre-fix
component, confirm the sweep fails, then swap in the fix and confirm it passes.
A gate that was never seen red has measured nothing.

### The catalogue is the other half of the recipe

The sweep proves a change breaks nothing; it does not show you the change.
`catalogue/` does. Mount it in a site worktree (see README, "The catalogue";
Code198x/website carries the route at `src/pages/catalogue/[...slug].astro`),
point that site's `_198x-ui` at your working copy with a symlink, and run
`npx astro dev`, not `npm run dev`: `predev` runs `ui:fetch`, which replaces a
symlink with a fresh clone at the pinned tag. Copy `fonts/` into the site's
`public/fonts` yourself, since `ui:fetch` is what normally does it.

A new component gets an entry in the same change: a file in
`catalogue/entries/`, a line in `catalogue/entries.ts` and one in the map in
`Catalogue.astro`. Show every variant the props allow, and say in each note
which section of the record it embodies.

The route is development-only, so check it stays that way: `astro build` should
leave no `catalogue/` in `dist/`.

## Component styles live in `@layer kit-components`

Every `<style>` block in `components/` and `catalogue/` wraps its rules in
`@layer kit-components { … }`, so a site that uses cascade layers can place
components in its own order and override them from its own layers. Tokens and
fonts are not in it: a site imports those into a lower layer (`kit`). A new component does the same. The exceptions are
deliberate: `layout.css` is unlayered so a site imports it into a layer of its
choosing, and Tabs' `<noscript>` fallback is unlayered so it beats the
component's own rules. An unlayered rule added by mistake outranks every
layered rule on every site that pins the kit; the README's "Cascade layers"
says what that means for a site without layers.

## Governance — the record comes first

Everything here is the concrete form of the
198x family's decision *the family visual identity — a manual, a magazine voice, and one spot ink per page* (private). **Change the record
first, then this repo.**

The rule has been kept: on 2026-08-27 the palette moved to `L 0.50` and grew to
eleven colours in the record at 15:53 and 16:33, and in this repo at 15:53 and
16:34 — record first, kit within the minute, both times.

Verify a claim *about* the record against the record itself, on that repository's
`main`.

### The palette lives in four places

A project colour has to be changed in all of them together, or they drift:

| Where | What it holds |
|---|---|
| §2 of the 198x family's decision *the family visual identity* (private) | **The binding values.** Hex plus `oklch()`. |
| `tokens.css` | `--h-project-*`, and a `[data-project="…"]` rule per project |
| `wordmarks/generate.py` | `PROJECTS`, for the rendered assets |
| `WORDMARK.md` | The table humans read |

Plus two TypeScript unions that must list the same names —
`Project` in `components/Plate.astro` and `project?` in
`components/SiteNav.astro`. A name missing from the latter is a nav a sibling
cannot colour; that is exactly how Format198x and Studio198x were half-added.

After changing a colour, re-render: `python3 wordmarks/generate.py` (PNGs need
`rsvg-convert`; without it you get SVG only, silently).

### The rules that bite

Digested from the record and `README.md`; the record is the authority.

- **Light only.** The reading sites are light until the dark spec (§4). Every
  colour token is a single value, so `contrast-pairs.json` can measure it. Do not
  add `light-dark()`, a `data-theme` block or a glow.
- **One spot ink per page** (§3): machine first, then the project, then none. It
  arrives as `data-project` on `<html>`, or as `--h-spot`/`--h-spot-ink` set
  inline from a machine's derived values (§3a). A second spot ink, or a colour
  for a section or category, is a drift trigger.
- **Magazine face only in containers** (§4): masthead, prediction panel, pull
  quote, stat box, teaser. Never body text, never below 20px. Yellow is a fill
  only.
- **The plate frame is constant house brown**, never the project colour. The
  plate's colours are literals, `--h-plate-*`, not page tokens.
- **`--h-ink-faint` and `--h-line` are decorative**, never text.
- **Set text in `--h-accent-ink`, never `--h-accent`.** Both alias the spot, and
  the plain accent is the fill. Text on the fill is `--h-ink-on-accent`.
- **Three faces, three jobs.** A fourth face is a drift trigger, not a decision.

## Screen measures itself

`components/Screen.astro` measures itself in the browser, because the true grid
and the space a screen has are only known there. The whole-multiple rule lives
in `components/screen-fit.ts`, which `Loading.astro` uses too, so the two cannot
size screens differently. The rules it holds (§7) are easy to break by accident
while tidying its CSS:

- **Width comes from the script, never from the stylesheet.** Anything that
  sizes `.h-screen` to its container (`width: 100%`, `flex: 1`, a grid track that
  stretches it) makes the scale fractional. Resize the box around it, not the
  screen.
- **Nothing goes on the capture.** Scanlines and falloff are pseudo-elements and
  the bloom is a second `<img>` with `alt=""` and `aria-hidden`. A `filter`, blend
  mode or opacity on `.h-screen-img` is a breach of §7, whatever it looks like.
- **The bezel is dark.** It is hardware; its colours are the `--h-screen-*`
  tokens.

Verify a Screen change by measuring, not looking: in the catalogue each screen's
rendered size must be the grid times a whole k, and its `::before`
`background-size` must be `100% kpx`. The Screen entry prints the grid, k and
rendered size under each screen; read the scanline size from devtools.

## Loading quotes captures

`Loading` shows what each machine printed as real Emu198x captures in
`components/loading-captures/`, never as text in a font. To change or add one,
rerun or write the script in `loading-captures/source/`, keep the frame at the
emulator's native size with its border, and update the citation in
`loading-looks.ts` (emulator commit, ROM SHA1s, script). The C64 tape needed a
repair step because Emu198x's tape SAVE was out of phase (emu198x/emu198x#1565);
once that is fixed, the rephase script can go.

## Plate geometry is mirrored, not shared

`components/Plate.astro` and `wordmarks/generate.py` compute the same plate
independently — one in TypeScript for the sites, one in Python for the assets.
Both read their outlines from `wordmarks/glyphs.json`, so the *glyphs* cannot
drift; the geometry constants can. **Change both together.**

The type is emitted as outlines rather than live text on purpose: the geometry
is computed from JetBrains Mono's 600-unit advance and the divider sits at a
fixed offset, so a fallback mono would put the type and the divider in different
places.

## Accessibility

The gate is downstream, so defects here surface as failures on somebody else's
site — and get worked around there rather than fixed here. Both halves of that
are worth watching for.

The instructive case: an unlinked `Plate` rendered a bare `<span>` carrying
`aria-label`. `aria-label` only names elements whose role supports naming, so
the wordmark was not mislabelled — it was **absent from the accessibility tree**,
with both inner runs `aria-hidden`. Three sites had independently passed
`href="/"` to dodge it, turning a wordmark into a self-link to satisfy a gate.
Fixed by giving the unlinked case `role="img"`.

When a site works around a kit defect, fix the kit and revert the workaround.

## Releasing

1. Commit here.
2. Annotated tag, `vMAJOR.MINOR.PATCH`, subject in the house form —
   `v0.5.0 — the roster, self-hosted`.
3. Push the tag.
4. Bump `UI_REF` in each consuming site's `scripts/fetch-ui.sh`, one site at a
   time, building each. Sites are deliberately free to sit on older tags.

Current pins drift by design — check them before assuming a site has your change:

```bash
grep -rn 'REF:-' <your checkouts>/*198x.github.io/scripts/fetch-ui.sh
```

## About `machines.json`

Generated from `Code198x/website/src/content/systems/*.yaml`, which remains the
source — regenerate rather than hand-edit. Colour is **not** a key: 156 machines
carry 139 distinct colours. The values are *declared* brand colours, not what
renders; rendered inks are derived against a contrast floor. Never write a
derived value back into this file.
