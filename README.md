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

### Keep this repo SHA-1 — do not create it with SHA-256

**The GitHub repo must be created with the default SHA-1 object format.** This
was learned the hard way; don't repeat it.

The remote was first created with the SHA-256 object format. A SHA-1 clone can
neither push to nor fetch from a SHA-256 remote — the formats do not
interoperate in either direction — which is what this means:

```
fatal: the receiving end does not support this repository's hash algorithm
```

Converting the local repo to SHA-256 fixed the push, but then broke Pages.
`actions/checkout` runs a plain `git init` with no `--object-format`, so it
builds a SHA-1 working repo and then asks the SHA-256 remote for a 64-char
object:

```
fatal: couldn't find remote ref 49f2de54...09060
```

`checkout` exposes no input to change this, so it cannot clone a SHA-256 repo
at all. The deck was reverted to SHA-1 and the remote recreated.

If you ever need SHA-256 here, Actions is not an option — switch Pages to
"Deploy from a branch" and commit rendered output instead.

### Regenerating the LinkedIn QR

`images/linkedin-qr.svg` is generated, not hand-drawn. It was produced locally
(deliberately — an online QR service would mean handing a third party a
personal profile URL):

```bash
python3 -m venv /tmp/qrvenv && /tmp/qrvenv/bin/pip install segno
/tmp/qrvenv/bin/python -c "
import segno
segno.make('https://www.linkedin.com/in/ganesh-kathiresan/', error='Q').save(
    'images/linkedin-qr.svg', scale=10, border=4, dark='#141a22', light='#ffffff')"
```

Error level `Q` costs the same 33 modules as `M` for this URL, so it is free
robustness. Dark modules on a white tile, not inverted — inverted codes are
unreliable on some scanners, which is not a risk worth taking from a projector.

Verified by decoding it back out of a screenshot of the *rendered* slide, not
just the source SVG, so the check covers the base64 inlining too.

## Structure (4 acts, timings in speaker notes)

| Act | Content | Ends at |
|---|---|---|
| Intro | demo, the six fields that pack bits, the Hamming one-liner worked by hand, timeline | 4 min |
| I | the high bar for new names, the mailing list verdict, merged with an asterisk | 8.5 min |
| II | three questions: what type comes out (with an audience quiz), the fallback ladder, SWAR walked through step by step, what breaks | 13.5 min |
| III | JAX/CuPy adoption, downstream users in the wild | 15 min |
| IV | how it compares to the real alternatives, and the kernel behind it | 17 min |
| Close | five takeaways; the people-vs-code point is spoken, not on the slide | 18.5 min |

### Cut for time

All recoverable from git history if the talk is ever given in a longer form:

- **The 17-month wait** (a whole act) — the ufunc PR sitting unreviewed, the
  `bit_count` vs `bitwise_count` naming argument, and the phantom
  `ndarray.bitwise_count` that survived in the type stubs. The timeline slide
  still carries the dates, so the shape of the wait remains visible.
- **The NumPy 2.0 dependency floor** — every observed user pinned above 2.0,
  and the adoption-latency payoff that followed from it.
- **"The whole feature is a seven-line form"** — the `generate_umath.py`
  `Ufunc(...)` entry, with `out='B'` and `TD(P, f='bit_count')` annotated.
  Interesting as codegen trivia, but it argued nothing the talk still needs:
  the `uint8` proof stands on its own slide, and Python parity now lands on
  the Zen of Python slide instead.
- **"In open source, silence is an answer."** — a standalone punchline slide
  closing Act I. The maintainer quote it rested on ("I interpret the lack of
  positive response as 'no support'") is still on the preceding slide and makes
  the same point in the maintainer's own words, so the restatement was
  redundant.
- **Everything pitching future contributions** — the missing AVX-512 build
  target, the `dtype=` promoter bug, the Muła/Kurz/Lemire 2× result, the
  ufunc-fusion benchmarks, and the "here is a good first issue" handoff. Cut
  as confusing: the performance argument needs more nuance than a 30-minute
  talk can carry, and half-explained it invites the wrong question.

The talk now ends on what the function costs and how it is built, not on an
ask. Note this diverges from the accepted abstract, which says the session
"ends with an open contribution for attendees to take on" — see below.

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

## Performance claims

Act IV's numbers are measured locally, not quoted from the PR. Script:
`bench/hamming_popcount.py`. M3 Pro, NumPy 2.5.1, gmpy2 2.3.2,
bitarray 3.13.0. Run-to-run variance is ~3%, so the slide rounds.

### Slide 26 — against the real alternatives

Task: total Hamming distance between two packed bit-vectors, i.e. the
`np.bitwise_count(a ^ b).sum()` idiom from slide 3, on 8 MB operands.
**Every method is asserted to return the identical distance before it is
timed.** Best of 15; ratios held at 1 / 8 / 32 MB.

| Method | 8 MB | vs ufunc |
|---|---|---|
| `bitarray.count()` | 0.39 ms | 0.74× |
| `gmpy2.popcount` | 0.40 ms | 0.77× |
| `int.bit_count()` on a bigint | 0.41 ms | 0.78× |
| **`np.bitwise_count(a ^ b).sum()`** | **0.52 ms** | **1.00×** |
| SWAR in NumPy array ops | 2.52 ms | 4.84× |
| 256-entry LUT, fancy index | 7.88 ms | 15.16× |
| `np.unpackbits(...).sum()` | 12.25 ms | 23.58× |
| Python loop over `int.bit_count()` | 51.30 ms | 98.73× |

The three faster rows are measured with the data **already** in their native
form. The conversion is what kills them: taking a NumPy array into a Python
bigint and counting there measured **15.7× slower** than the ufunc. That
caveat belongs on the slide whenever this table is quoted — without it the
0.8× row is misleading.

Why they win at all: they fuse XOR and popcount into a single pass over a
contiguous buffer, where NumPy materialises an intermediate array.

### Kernel headroom (now speaker-notes only)

Against `np.invert` — one operation, identical memory traffic — on 8 MB
cache-resident arrays, stable across 256 KB / 1 MB / 8 MB: `uint32` 1.01×,
`uint64` 1.31×, `uint8` 2.41× (throughputs 15.5 / 6.0 / 26.0 Gelem/s, where
Gelem/s counts array *elements*, not bytes, so it is not comparable between
rows). So counting the bits of a 32-bit word costs the same as inverting it
— the loop is at its floor. At 64 MB all three converge to memory bandwidth
and a faster kernel buys nothing.

Re-run everything before the talk if the machine changes.

Two findings from fact-checking. Neither is in the deck any more, but both
are worth keeping — the first is a trap, the second is a real open question.

- **The PR's 22× is not a user-visible speedup.** That comparison was
  `enh_16325_popcount_ufunc_before` against `enh_16325_popcount_ufunc` —
  both branches of the same unmerged PR. The 269 µs baseline never shipped,
  so quoting 22× implies an improvement users never experienced. Do not put
  it on a slide.
- **NumPy detects AVX-512 vector popcount and never builds `bitwise_count`
  for it.** `loops_autovec.dispatch.c.src` is compiled only for
  `X86_V3, X86_V2, NEON, VSX2, VX, LSX` (meson.build:1188) — no AVX-512
  target, so the instruction cannot be emitted for this loop regardless of
  compiler. The only `AVX512_ICL` build target in the tree is
  `use_intel_sort` (meson.build:981), and `NPY_CPU_FEATURE_AVX512_ICL` is a
  real runtime-detected feature. Whether VPOPCNTDQ would actually help is
  unmeasured; `uint32` is already at parity, so any win is likely confined
  to `uint8`/`uint64`. Genuine first-issue material if ever needed.

## Verification

Claims on the adoption slides are re-checked against live sources rather than
notes. Last swept 16 Dec 2026: all seven project links return HTTP 200 with the
`bitwise_count` usage present in the named file.

One row was dropped in that sweep: a quantum chemistry project whose repo had
been taken down since the proposal was written. Worth re-running the sweep
shortly before the talk.

Two scripts in `bench/` back the numeric slides, so nothing in Act II or IV is
asserted from memory:

| Script | Backs | Check it applies |
|---|---|---|
| `bench/hamming_popcount.py` | slide 26, the comparison table | asserts all nine methods return the same distance before timing |
| `bench/swar_walkthrough.py` | slides 18–19, the SWAR trace | reproduces the trace, then verifies all 65,536 16-bit inputs |

The SWAR constants on slide 18 are NumPy's own `MAGIC16`, read from
`numpy/_core/src/npymath/npy_math_internal.h.src:79` — not retyped from a
blog post.

## Attribution

Reviewers and users are referred to by role — "a maintainer", "a user",
"a downstream maintainer" — not by GitHub handle. The quotes are verbatim from
public PR threads, so they remain checkable via the PR links on the final slide.

## Before the conference (TODO)

- [ ] Benchmark the loops on ARM (M3 Pro / NEON `CNT`) — either a bonus slide
      or a stronger closing invitation. Use the `np-test` venv + `spin bench`.
- [x] Slides link on the final slide: <https://ganesh-k13.github.io/scipy-india-2026>
      — verify it actually serves once the remote is recreated and Pages is on.
- [ ] Dry run against the clock; Act II is the most compressible if over.

## Sources

All quotes are from public PR threads: numpy/numpy#19355, #21429, gh-16325.
Code snippets are verbatim from `numpy` `main` (Dec 2026):
`npy_math_internal.h.src` (on slides), `loops_autovec.dispatch.c.src` and
`meson.build` (speaker notes only),
`_simd/checks/cpu_avx512_icl.c`. Benchmarks: seiko2plus on #21429 (AVX2/GCC 13.2)
and softwaredoug.com (LSH in C). Paper: Muła, Kurz & Lemire, arXiv:1611.07612.
