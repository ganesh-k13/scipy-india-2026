# Inside NumPy's `np.bitwise_count` — SciPy India 2026

Slides for the accepted talk ([DFQA9E](https://cfp.scipy.in/scipy-india-2026/talk/DFQA9E/)):
**20 Dec 2026, 10:45, T.T. Jagannathan Auditorium (Hall 1), IIT Madras.**
30-minute slot: ~23 min talk + Q&A.

## Build

```bash
quarto render                     # → _site/index.html (single self-contained file)
quarto preview slides.qmd         # live-reload while editing
```

`embed-resources: true` inlines reveal.js, the theme and all assets into one
HTML file, so `_site/index.html` can be copied to a USB stick or opened on a
borrowed laptop with no network and no Quarto install. Useful as a fallback on
the day.

## Present

- `quarto preview`, then press `s` in the browser for speaker view
  (speaker notes are embedded on every slide).
- `f` fullscreen · `.` blackout · `Esc` overview.
- PDF export: open `_site/index.html?print-pdf` in Chrome → Print → Save as PDF.

## Publish (GitHub Pages)

`.github/workflows/publish.yml` renders the deck and deploys it on every push
to `main`, so the published slides can never drift from source. Output is named
`index.html`, so the deck is served at the Pages root URL with no redirect.

One-time setup in the GitHub repo: **Settings → Pages → Source: GitHub Actions.**
The workflow fails until that is set.

Render output is gitignored — `main` stays source-only.

## Structure (4 acts, timings in speaker notes)

| Act | Content | Ends at |
|---|---|---|
| Intro | demo, why popcount, timeline | 3 min |
| I | the high bar for new names, mailing list, "silence is an answer" | 8 min |
| II | three questions: what type comes out (with an audience quiz), the fallback ladder + SWAR, what breaks | 13 min |
| III | JAX/CuPy adoption, downstream users in the wild | 13 min |
| IV + close | the 22× win, the scalar kernel behind it, the handoff | 15 min |

### Cut for time

All recoverable from git history if the talk is ever given in a longer form:

- **The 17-month wait** (a whole act) — the ufunc PR sitting unreviewed, the
  `bit_count` vs `bitwise_count` naming argument, and the phantom
  `ndarray.bitwise_count` that survived in the type stubs. The timeline slide
  still carries the dates, so the shape of the wait remains visible.
- **The NumPy 2.0 dependency floor** — every observed user pinned above 2.0,
  and the adoption-latency payoff that followed from it.
- **The quantified performance gap** — the Muła/Kurz/Lemire 2× result, the
  VPOPCNTDQ probe in `_simd/checks/cpu_avx512_icl.c`, and the ufunc-fusion
  benchmarks.

Note the last one: the closing slide still asserts that NumPy detects
VPOPCNTDQ without using it, but the slide that *showed* that code is gone.
The speaker notes flag this — be ready to back the claim verbally.

Act II is built around three signposted questions rather than a code tour, and
includes an audience-participation beat (`np.bitwise_count(np.int8(-1))` — show
of hands for `8` vs `1`) before the reveal.

### Slide density tiers

Sparse slides run at the full 38px root size for back-of-room legibility; only
dense slides opt down, via a class on the heading:

| Class | Size | Used for |
|---|---|---|
| *(none)* | 38px | most slides — quotes, single points, act dividers |
| `{.mid}` | 0.92em | moderate tables and code+prose slides |
| `{.tight}` | 0.84em | the two densest tables (long tail, fusion) |

Tiers are calibrated so dense slides fill ~520px of the ~620px content box,
matching the visual weight of the full-size slides. Verified by screenshotting
each tier headless — see "Checking for overflow" below.

Note: the tier classes are deliberately **not** named `.smaller`. Quarto ships
`.reveal .slides section.smaller{font-size:0.7em}`, which outranks a custom
`.reveal section.smaller` on specificity and silently wins.

### Checking for overflow

```bash
quarto render
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --window-size=1050,700 \
  --screenshot=/tmp/slide.png \
  "file://$PWD/_site/index.html?fragments=false#/4/4"
```

`?fragments=false` reveals all incremental content at once, so the screenshot
shows the fullest state of the slide. Slide coordinates are `#/h/v` — Quarto
nests `##` slides under `#` act dividers, so navigation is two-dimensional.

## Verification

Claims on the adoption slides are re-checked against live sources rather than
notes. Last swept 16 Dec 2026: all seven project links return HTTP 200 with the
`bitwise_count` usage present in the named file.

One row was dropped in that sweep: a quantum chemistry project whose repo had
been taken down since the proposal was written. Worth re-running the sweep
shortly before the talk.

## Attribution

Reviewers and users are referred to by role — "a maintainer", "a user",
"a downstream maintainer" — not by GitHub handle. The quotes are verbatim from
public PR threads, so they remain checkable via the PR links on the final slide.

## Before the conference (TODO)

- [ ] Benchmark the loops on ARM (M3 Pro / NEON `CNT`) — either a bonus slide
      or a stronger closing invitation. Use the `np-test` venv + `spin bench`.
- [ ] Fill in the slides link on the final slide once published.
- [ ] Dry run against the clock; Act II is the most compressible if over.

## Sources

All quotes are from public PR threads: numpy/numpy#19355, #21429, gh-16325.
Code snippets are verbatim from `numpy` `main` (Dec 2026): `generate_umath.py`,
`loops_autovec.dispatch.c.src`, `npy_math_internal.h.src`,
`_simd/checks/cpu_avx512_icl.c`. Benchmarks: seiko2plus on #21429 (AVX2/GCC 13.2)
and softwaredoug.com (LSH in C). Paper: Muła, Kurz & Lemire, arXiv:1611.07612.
