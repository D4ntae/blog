---
target: src/pages/index.astro
total_score: 33
p0_count: 0
p1_count: 0
timestamp: 2026-06-22T15-07-40Z
slug: src-pages-index-astro
---
## Design Health Score

| # | Heuristic | Score | Key Issue |
|---|-----------|-------|-----------|
| 1 | Visibility of System Status | 3 | Active nav states clear; no loading states needed (static) |
| 2 | Match System / Real World | 4 | Copy precise throughout; "Subscribe" terminology correct |
| 3 | User Control and Freedom | 3 | Three per-collection browse links; archive capped at 5 |
| 4 | Consistency and Standards | 4 | Token system and interaction patterns uniform |
| 5 | Error Prevention | 4 | 404 exists; focusPosts empty-state guarded |
| 6 | Recognition Rather Than Recall | 3 | Collection links labeled; subscribe hint links invisible at rest |
| 7 | Flexibility and Efficiency | 2 | No search, no tag filtering |
| 8 | Aesthetic and Minimalist Design | 4 | Eyebrow gone, social icon duplication removed from desktop |
| 9 | Error Recovery | 3 | 404 page handles dead links |
| 10 | Help and Documentation | 3 | Subscribe hint present; RSS and email labeled |
| **Total** | | **33/40** | **Good** |

## Anti-Patterns Verdict

Detector: zero findings. LLM: no AI slop tells. Hero opens on serif name + single sentence tagline, no preamble or kicker. Focus panel dot system is quiet and specific. Three honest per-collection browse links. Clean overall.

## Overall Impression

Strong improvement over the session. One concrete regression: three "Browse:" collection links are inline 11px text — well below touch target requirements on mobile.

## What's Working

1. Hero after eyebrow removal — confident, no preamble
2. Three-link browse footer — honest per-collection navigation
3. Focus panel dot color system — self-teaching collection indicator

## Priority Issues

**[P2] "Browse:" collection links are 11px inline text — inadequate mobile tap targets**
Regression from previous single link. Three inline `<a>` in a `<p>` at 11px — touch target ~16-18px, below 44px WCAG minimum.
Fix: `display: inline-flex; padding: 8px 10px; margin: -8px -10px 0;` on `.archive-more a` to expand touch target without shifting visual alignment.
Command: /impeccable adapt

**[P3] Subscribe hint links invisible at rest**
`color: var(--text-3)` + `text-decoration-color: transparent` = link indistinguishable from surrounding text. On mobile, hover doesn't exist.
Fix: set rest color to `var(--text-2)` or make underline visible at rest.
Command: /impeccable polish

**[P3] Duplicate .focus-kicker CSS rule block**
Two separate rule blocks for same selector from distill pass cleanup. Merge into one.
Command: /impeccable polish

**[P3] No intentional motion**
Site ships with zero entrance animations. Reduced-motion block already in place. One opacity + translateY on hero copy would feel purposeful without violating restraint principle.
Command: /impeccable animate

## Persona Red Flags

Jordan (First-Timer): Clicks RSS → raw XML → confused. Email implies mailing list that may not exist.
Casey (Mobile): "Browse:" links too small to tap. Subscribe hint links invisible on touch devices.

## Minor Observations

- hero-inner align-items: end now creates more balanced column heights after eyebrow removal — improved
- subscribe-hint letter-spacing (0.04em) vs archive-more (0.06em) — adjacent elements with same font/size should align tracking
- HTML comments add no information beyond class names
