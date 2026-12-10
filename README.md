# 198x-ui

Shared design tokens and Astro components for the 198x family sites — Asm198x,
Build198x, Cat198x, Debug198x, Emu198x, Format198x, Play198x and Code198x.

One canonical copy, consumed by checkout, no registry. Same posture as
[`house-style`](https://github.com/stevehill1981/house-style), which does the
same job for prose. The two names differ for historical reasons and that is
deliberate — renaming `house-style` would churn nine pinned configs to fix
nothing, and the style inside it is called `House198x` either way.

## What is here

| | |
|---|---|
| `tokens.css` | Page palette (white, light only), the masthead tokens, the spot ink, the magazine tokens, the type roster, the ten project colours |
| `components/Plate.astro` | The family wordmark — `[ ASM \| 198x ]` |
| `components/SiteNav.astro` | Top-level navigation |
| `components/FamilyStrip.astro` | The footer family strip |
| `components/Screen.astro` | One capture, at a whole multiple of its true grid |
| `components/Button.astro` | Primary, secondary and quiet; a link or a button; the arrow in its own cell |
| `components/Eyebrow.astro` | The small boxed label above a heading, in title case |
| `components/Shell.astro` | The double bezel: `device` (an object, rounded) or interface (square) |
| `components/ThemeToggle.astro` | Auto / Light / Dark, with `ThemeBoot.astro` for the document head. Dormant in v1 (light only until the dark spec; sites should not mount it). |
| `components/Tabs.astro` | Accessible tabs, or a segmented control without panels |
| `components/Listing.astro` | Program listings: syntax colour, line numbers, keyboard-reachable scrolling |
| `components/Kbd.astro` | A keycap, or a combination as separate caps |
| `components/Tile.astro` | A door into a site: the site's glyph, a name, one line, the arrow in its cell |
| `components/Figure.astro` | A capture (through Screen) or a photograph, with a Nebula Sans italic caption |
| `components/Breadcrumbs.astro` | The trail above a page, the current page marked for screen readers |
| `components/Chip.astro` | A square label, link, or filter toggle (`aria-pressed`, inverse when on) |
| `components/SearchField.astro` | A labelled search landmark with an optional key hint; the site does the searching |
| `components/Loading.astro` | What each machine showed while it loaded, from `loading-looks.ts`, every value sourced |
| `components/layout/` | The layout primitives: Stack, Box, Center, Cluster, Sidebar, Switcher, Grid, Cover, Reel, Frame |
| `layout.css` | The primitives' classes, unlayered, for a site to import into a layer of its own |
| `catalogue/` | Every component in its variants, for a site to mount in development |
| `machines.json` | Machine → colour, for all 156 systems |
| `marks/` | The family wordmarks from the logo suite, per project: light, on black, and on black with the masthead gloss; and each project's initial tile in colour, black and white. Built by `marks/make.py` |
| `wordmarks/` | Legacy: the ten plates, and each project's stacked and compact tile, as SVG and PNG, light and dark |
| `wordmarks/glyphs.json` | JetBrains Mono outlines, shared by `Plate.astro` and the generator |
| `fonts.css`, `fonts/` | The three house faces, self-hosted and range-split |
| [`WORDMARK.md`](WORDMARK.md) | Wordmark spec — geometry, colours, and what not to do |
| [`AGENTS.md`](AGENTS.md) | How to work on the kit — verification, governance, release |

**Components, not layouts.** Shared components survive sites diverging. Shared
layouts are how you end up unable to change one site without negotiating with
every other.

## Use it in a site

The consuming site fetches this repo into a gitignored `_198x-ui/` and imports
from it. One mechanism for local work and CI alike, so `npm run dev` needs no
workflow:

```jsonc
// package.json
"scripts": {
  "ui:fetch": "./scripts/fetch-ui.sh",   // clones or moves _198x-ui to the pinned tag
  "predev": "npm run ui:fetch",
  "prebuild": "npm run ui:fetch"
}
```

```jsonc
// tsconfig.json
"paths": { "@198x-ui/*": ["_198x-ui/*"] }
```

```astro
---
import '@198x-ui/tokens.css';
import SiteNav from '@198x-ui/components/SiteNav.astro';
---
<SiteNav
  prefix="asm"
  project="asm"
  version="0.0.15"
  items={[
    { label: 'Why', href: '/why' },
    { label: 'Install', href: '/install' },
    { label: 'Reference', href: '/reference', current: true },
  ]}
/>
```

`asm198x.github.io` carries a working `scripts/fetch-ui.sh` to copy.

A site that uses the layout primitives also imports `layout.css`, once, into a
layer of its own: `@import '../../_198x-ui/layout.css' layer(composition);`.

### Cascade layers

Every component's styles sit in a cascade layer named `kit-components`. A
site that uses layers places it in its own order: after its element defaults
and layout, so a component keeps its look over a site's `a` or `button`
defaults, and before the layers where the site styles components, so those
can override one without out-specifying it. The tokens and fonts go in a
separate layer first, since everything reads them:

```css
@layer kit, base, composition, kit-components, blocks;
@import '../../_198x-ui/tokens.css' layer(kit);
@import '../../_198x-ui/fonts.css' layer(kit);
```

A site that does not use layers needs no change to load the kit, but it should
know the consequence: CSS outside every layer beats every layer, so **any** of
its own rules now outranks a component's, whatever the specificity. A broad
`a { color: … }` or `button { … }` will restyle Button, Chip or SiteNav. Check
for such rules when moving a site's pin past this change, or put the site's
CSS in layers first. Two things stay unlayered on purpose: `layout.css`, so the
site picks its layer, and Tabs' `<noscript>` fallback, which must beat the
component's own rules when scripts are off.

Pin to a tag rather than tracking `main`. Without that, a change here can break
every site at once with nothing in between to catch it.

## Screen

A capture, shown as the machine showed it (`family-visual-identity.md` §7):

```astro
---
import Screen from '@198x-ui/components/Screen.astro';
---
<Screen src="/images/…/step-02.png" alt="The Spectrum after RUN: Hello, then 0 OK." width={352} height={296} />
<Screen src="/images/…/signal.png" alt="Signal on an Amiga 500." width={640} height={512} grid={{ w: 320, h: 256 }} />
<Screen src="/images/…/dash.png" alt="Dash on an NTSC NES." width={256} height={240} maxScale={2} />
```

It renders at a whole multiple of the true grid, never a fraction, and only a
cell narrower than the grid at 1x (a phone) scales it down. A capture stored
with every column or row doubled is detected and halved. The Amiga cannot be
detected, because its pixels do not always pair up, so it declares its grid.
With `crt` on (the default) there is one scanline per source line, drawn in
whole device pixels, a gentle falloff and a faint bloom. A line has to cover at
least two device pixels to hold a dark band, so scanlines are off at 1x on a 1x
display and at a fractional fallback scale; they follow page zoom. The bloom is a separate blurred copy
of the capture, so the capture itself is never filtered or tinted. `crt={false}`
leaves the capture in its bezel and nothing else.

`alt` is required. An empty one throws unless you also pass `decorative`,
because a capture is evidence and usually needs describing. The component file
header documents every prop.

The fitting runs in the browser, once per page however many screens it holds.
Detection reads the pixels, so a capture has to be same-origin. A site that adds
screens after load calls `window.fitScreens()`.

## Loading

A loading state shows what *that* machine showed while it was busy, quoted from
a source, never borrowed from another machine (`family-visual-identity.md` §7):

```astro
---
import Loading from '@198x-ui/components/Loading.astro';
---
<Loading machine="sinclair-zx-spectrum" />
<Loading machine="commodore-64" media="disk" label="Loading Bricks…" />
<Loading machine="commodore-amiga" />
<Loading machine="nintendo-entertainment-system" />   <!-- renders nothing: a cartridge never loaded -->
```

Each machine's look is data in `components/loading-looks.ts`, with the source
of every colour, band height and message beside it. A machine with no entry
fails the build: there is no default look, because a default would be another
machine's. To add one, find what its stock loader put on screen in a primary
source or an Emu198x capture of an official ROM, and cite it there.

Whatever the machine printed is a real Emu198x capture in
`components/loading-captures/`, shown at whole multiples of its grid by the same
rule as `Screen`; never text set in a font. What changed too fast to capture
(the Spectrum's border stripes, the C64's blanked screen, the Amiga's greys) is
drawn in the same box. Every capture is of a program called `GAME`, so there is
no `name` prop: passing one fails the build. Say what is really loading in
`label`. The scripts and media that make the captures are in
`loading-captures/source/`, and `loading-looks.ts` says how each was made.

The root is `role="status"`; the picture is aria-hidden. Sequences play once
and hold the busy state; under `prefers-reduced-motion: reduce` that state is
one still frame. The Spectrum's stripes drift slower than the machine's, so no
point flashes more than twice a second (WCAG 2.3.1); the file says why.

## Layout primitives

After [Every Layout](https://every-layout.dev): components that arrange what a
site puts in them and have no look of their own (`family-visual-identity.md`
§6). Each renders one element with an `l-` class from `layout.css` and writes
its settings as custom properties. Spacing props take a step of the §6 scale
(`space={4}` is `var(--h-space-4)`), and every prop is typed, so a wrong value
fails the site's type check.

| Component | Does | Reach for it instead of |
|---|---|---|
| `Stack` | Vertical rhythm: one gap between children | Margins on each element |
| `Box` | Padding, and with `border` the hairline | Ad hoc padded panels |
| `Center` | A capped, centred measure; the cap includes the gutters | `max-width` with `margin-inline: auto` |
| `Cluster` | Rows of items that wrap | `flex-wrap` rows |
| `Sidebar` | Two panes that stack when the main one gets too narrow | Two-column grids with a breakpoint |
| `Switcher` | A row that becomes a column, all at once, below a threshold | Grids that drop to one column at a breakpoint |
| `Grid` | As many columns of a minimum width as fit, optionally capped | Fixed-column grids and their breakpoints |
| `Cover` | One child centred in a minimum height | Hero and opening bands |
| `Reel` | A row that scrolls sideways | Hand-built overflow rows |
| `Frame` | An illustration or photograph cropped to a ratio | `object-fit` boxes |

`Center` caps at the kit's reading measure unless given a length or a site's
own token: a site's page frame is
`<Center max="var(--site-frame-width)" gutters="var(--page-gutter)">`.

Two guards fail the build rather than leave a mistake to a screenshot:

- **Sidebar, Switcher and Reel** pass their settings to their children by
  inheritance, so each refuses another of its own kind as a direct child
  (`nesting.ts`). Wrap the inner one in an element.
- **Frame never holds a capture.** It crops to fill a box, which §7 forbids for
  a capture (`frame.ts`). It refuses `Screen` and a `Figure` of kind
  `capture`, and anything a site marks with `data-capture`; a site's own
  capture components should carry that attribute on their root.

## The catalogue

`catalogue/Catalogue.astro` shows every component in its variants, each with
the call that produces it and the rule it embodies. It has a Light/Dark switch
and width presets of 390, 768, 1280 and full. Each entry sits in a resizable
frame, which is an `<iframe>` so that a 390-pixel frame really is a 390-pixel
viewport and the components' media queries fire.

The kit cannot run it, so a site mounts it on a route that exists only in
development:

```astro
---
// src/pages/catalogue/[...slug].astro
import '@198x-ui/tokens.css';
import '@198x-ui/fonts.css';
import Catalogue from '@198x-ui/catalogue/Catalogue.astro';
import { catalogueEntries } from '@198x-ui/catalogue/entries';

export function getStaticPaths() {
  if (import.meta.env.PROD) return [];   // nothing reaches dist/
  return [{ params: { slug: undefined } },
          ...catalogueEntries.map((e) => ({ params: { slug: e.slug } }))];
}
const { slug } = Astro.params;
---
<html lang="en-GB">
  <head><meta charset="UTF-8" /><meta name="robots" content="noindex" /><title>198x-ui catalogue</title></head>
  <body><Catalogue base="/catalogue" entry={slug} /></body>
</html>
```

The kit ships no images. The Screen entry shows captures by URL, and the
defaults in `catalogue/samples.ts` are files `code198x.com` serves: a Spectrum
screen, the column-doubled BBC Micro poster, an Amiga screen stored at 640x512
and an NES screen. Any other site passes its own set as `samples`, with the same
shapes, because each one is there to prove one of Screen's rules.

## Spot ink

Each page has one spot ink, which marks figures, kickers and emphasis
(the 198x family's decision *the family visual identity — a manual, a magazine voice, and one spot ink per page* (private) §3). `tokens.css` exposes it as two
tokens: `--h-spot` is the fill (white text on it clears 4.5:1) and
`--h-spot-ink` is the same colour set as text (4.5:1 or better on the white page). The
default is ink, so a page with no project and no machine has no colour.

A project's own pages opt in from the HTML, with the same name the plate takes:

```astro
<html lang="en" data-project="build">
```

A machine page sets both tokens inline on `<html>`, from the machine's derived
values. Machine colours are curated, and each ink is derived against the panel,
the darkest light surface, never written down as a brand value (§3a):

```astro
<html lang="en" style="--h-spot: #c00000; --h-spot-ink: #c00000">
```

Colour never means two things on one page: machine content takes the spot ink,
and the project colour appears only where no machine is the subject. The
`--h-accent*` names remain as aliases of the spot, so v0 components keep working.

## Governance

Everything here is the concrete form of
the 198x family's decision *the family visual identity — a manual, a magazine voice, and one spot ink per page* (private). **Change the record first, then this
repo.** In particular:

- **White pages; light only until the dark spec.** Every colour token is a single
  value (§4). A stored or preferred dark theme gets the light page. Dark is designed in
  its own spec; the dark theme and the glow stay on the previous kit version.
- **One spot ink per page** (§3). Machine first, then the project, then no
  colour. Never a second spot ink, and never a colour for a section, category or
  feature: use a mark.
- **The plate frame is constant**, never the project colour (§1). The project
  colour fills the prefix cell and nothing else on the plate.
- **`--h-ink-faint` and `--h-line` are decorative, never text.** Rules, grid
  lines and ornament only. Muted text is `--h-ink-muted` (5.26:1).
- **Set text in `--h-spot-ink` (or `--h-accent-ink`), never `--h-spot`.** The
  spot is the fill. Text on the fill is `--h-ink-on-accent`.
- **The magazine face is for magazine containers only** (§4): masthead,
  prediction panel, pull quote, stat box, teaser. Never body text, never below
  20px. `--h-mag-yellow` is a fill only; on white it is 1.52:1.
- **Three faces, three jobs.** Nebula Sans for reading and interface, Fira Sans
  Condensed for the magazine voice, JetBrains Mono for anything the
  machine said. A fourth face is a drift trigger, not a decision.
- **Every text pair is measured.** `contrast-pairs.json` lists them and
  `node scripts/check-contrast.mjs` fails on any pair under its minimum.

## About `machines.json`

Extracted from `Code198x/website/src/content/systems/*.yaml`, which remains the
source. Regenerate rather than hand-edit.

Two things to know before relying on it:

- **Colour is not a key.** 156 machines carry 139 distinct colours; twelve
  colours are shared by more than one machine, four machines on `#b22222` alone.
  It identifies character, not identity.
- **Some entries look like placeholders.** Several are CSS keyword colours —
  `firebrick`, `saddlebrown`, `darkred`, `royalblue` — which is unlikely to be
  anyone's considered choice of livery.

The colours here are the **declared** brand values. They are rarely what
renders: text and fills are derived from them against a contrast floor, and a
machine colour that fails AA is darkened until it passes. Never treat a value
here as the colour a reader will see, and never write a derived value down.

## Licence

MIT — see [`LICENSE`](LICENSE). That is the content side of
the 198x family's decision *CC BY for prose, MIT for code samples, GPL-2.0-or-later for code* (private): this is a presentation kit
for the family's own sites, not a shipped tool, and nothing in it derives from a
GPL source.

Two carve-outs, both in `LICENSE`. **`fonts/` is not ours** — Nebula Sans,
Fira Sans Condensed and JetBrains Mono are redistributed under the SIL OFL 1.1, and the
licence has to travel with them if you redistribute them further. And MIT grants
copyright, not trade marks: use the plate to say *this is a 198x site*, not to
badge something unaffiliated.

The capture PNGs in `components/loading-captures/` are screenshots of the
machines, made in Emu198x, not code of ours, and MIT does not cover them. They
stand where the lesson screenshots on the family sites stand: output, not ROMs
(the 198x family's decision *System-ROM sourcing — C64 + Amiga bring-your-own, Spectrum shipped, NES needs none* (private)). No ROM, character set or font is in
this repo.
