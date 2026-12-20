# Comfortable wallpaper-derived terminal colors

This policy makes terminal and editor text calmer without lowering the readability floor. The adapter extracts the wallpaper, derives restrained accent hues from the extracted palette, checks contrast before exporting, and uses the same correction for future wallpapers and restores.

## Why the old palette was uncomfortable

The supplied terminal and Vim screenshots show pure red, magenta, cyan and yellow competing across ordinary syntax. The old generator deliberately used HLS saturation 1 and maximized distance among twelve accents. It also retained cyan ordinary text. High contrast can make text distinguishable without establishing a useful hierarchy or comfortable sustained reading. The visible browser/background detail remains possible with translucent terminal background; Kitty currently configures opacity 0.7, and opacity and fonts are unchanged here.

[WCAG's contrast guidance](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum/) supports a legibility floor; it does not score subjective comfort. [Visual Presentation](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html) also emphasizes user-adjustable presentation. [Nord's design guidelines](https://www.nordtheme.com/docs/colors-and-palettes/) describe dimmed pastel colors, semantic grouping and uncluttered highlighting. [Kanagawa's actual source palette](https://raw.githubusercontent.com/rebelot/kanagawa.nvim/master/lua/kanagawa/colors.lua) provides concrete restrained Dragon colors alongside brighter diagnostic colors. [OKLab's author](https://bottosson.github.io/posts/oklab/) explains separating perceived lightness, chroma and hue. These are references, not a claim that a named theme guarantees comfort.

Measured with the adapter's OKLab transform:

| Reference sample | Chroma range | Lightness range |
| --- | --- | --- |
| Nord Aurora: BF616A, A3BE8C, EBCB8B, B48EAD | .062–.121 | .606–.855 |
| Kanagawa Dragon: C4746E, 87A987, C4B28A, 8992A7 | .033–.102 | .645–.769 |
| Current normal accents (red/black wallpaper) | .170–.171 | .541–.590 |
| Current bright accents (red/black wallpaper) | .169–.170 | .570–.618 |

These comparisons motivate, rather than scientifically prescribe, a chroma target of .17 reduced only by sRGB gamut mapping. Accent lightness starts at the contrast floor instead of a fixed pastel lightness, so a dark red wallpaper yields dark saturated reds while still meeting the 3:1 accent contrast requirement on the 10%-white bound. Neutral text roles retain the 4.5:1 floor and reading roles 7:1. Earlier revisions kept fixed semantic red/green/yellow/blue/magenta/cyan hues; that forced unrelated colors onto monochromatic wallpapers, so hue now follows the extraction while max chroma, lightness and distinct-pair bounds prevent neon or collapsed results.

## Generator and verifier contract

- ANSI 1–6 use a center hue computed as the chroma-weighted circular mean of the extracted accent colors 1–6 in OKLab; near-neutral source colors below chroma .02 are ignored. If none remain, the background hue is used when it has chroma at least .005, otherwise the neutral default is 35°. The center is quantized to 5° so restoring an already repaired palette is idempotent. Accents use a symmetric zero-mean narrow arc at offsets −10°, −6°, −2°, +2°, +6° and +10° when its brightest accent stays at or below OKLab lightness .63; otherwise the generator falls back to the wider symmetric ±15° arc offsets −15°, −9°, −3°, +3°, +9° and +15°. Symmetry keeps cached restores idempotent, and a red/black wallpaper yields dark red/crimson accents rather than a fixed green, blue or pink role; diverse wallpapers keep their own local hue cluster.
- ANSI 9–14 share those six hue families, .03 higher in lightness. There are six color families, not twelve unrelated attention colors.
- Normal lightness searches upward from .40 and stops at the first value reaching 3.0:1 contrast against the dark background's 10%-white sRGB bound, so dark wallpapers get the darkest passing saturated accents instead of a fixed pastel lightness. If a new pair sits closer than .0205 OKLab to an earlier accent, its lightness rises in small steps until distinct, trading away surplus contrast rather than collapsing neighboring hues. Gamut mapping reduces chroma rather than clipping channels. Verification requires chroma .06–.175, lightness at most .88, twelve unique RGB values and pair distance at least .02. Brights must be lighter and remain within .07 OKLab of their normal partner.
- Ordinary body/cursor/color7 text uses neutral #D8DADF, adjusted upward only if needed for 7:1 contrast. Other neutral ANSI roles use neutral grays and 4.5:1 minimum contrast. This removes the old cyan wash.
- ANSI accent slots remain at least 3.0:1 over the dark background's 10%-white sRGB bound; neutral and body roles remain at least 4.5:1, and reading roles (color7, foreground, cursor) remain at least 7:1. Verification also evaluates the black/white 0.9-opacity composites as the declared envelope rather than the configured 0.7 Kitty opacity. Already-supported dark backgrounds are preserved; other backgrounds darken by a black mix until the white-composite headroom is 10:1. That leaves room for subdued text instead of forcing near-white accents. The current #0F0403 background stays unchanged (10%-white bound #271D1C).
- Fresh extraction, cached extraction, -R and legacy -r restore all run through the shared pre-export boundary. Kitty, Xresources, Vim, shell exports and terminal sequences receive the repaired colors. Background-specific export roles, sparse extraction and GIMP XCF decoding remain intact.

These limits are design judgments. They use a 10% white sRGB bound rather than exact per-pixel compositing at the configured 0.7 Kitty opacity, and they do not guarantee medical eye-strain relief, color-vision equivalence, arbitrary selection backgrounds or application-owned truecolor.

## Reproduction, activation and rollback

Use `~/scripts/apply-pywal-theme -R -n` to restore the current theme through the policy. Wallpaper shortcuts use the same installed adapter. Run `python3 scripts/executable_verify-wallpaper-merge --report /tmp/pywal-comfort-new-report.json` from the checkout for a fresh recursive library check; the report path must not already exist. It preserves source files, source metadata and the active cache, and retains exact paths, extraction palettes, repaired palettes, per-role measurements and raw subprocess diagnostics in its JSON report.

Inspect real fish command highlighting and `lsd -F --group-dirs first --size short`, then a Python buffer in Vim/Neovim with folds opened. Compare strings, types, comments, functions and keywords, and check neutral body text. Also check a fresh Kitty window. Visual judgment remains part of acceptance; the numerical checks alone are insufficient.

Current task evidence, activation status and rollback paths are recorded in [the execution plan](../plans/pywal-comfortable-terminal-palette.md). Full refresh can stop at an unrelated duplicate MIME target; scoped pywal installation must be reported separately from a successful full refresh. Restoring only a cached old palette through the new adapter re-applies the new policy; an actual old-policy rollback requires the backed-up old adapter and cache together.
