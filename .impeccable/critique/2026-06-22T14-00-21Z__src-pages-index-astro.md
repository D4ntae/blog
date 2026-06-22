---
target: src/pages/index.astro
total_score: 31
p0_count: 0
p1_count: 0
timestamp: 2026-06-22T14-00-21Z
slug: src-pages-index-astro
---
## Design Health Score

| # | Heuristic | Score | Key Issue |
|---|-----------|-------|-----------|
| 1 | Visibility of System Status | 3 | Active nav states, theme toggle, focus rings — all solid |
| 2 | Match System / Real World | 4 | Language clear throughout; focus panel shows real titled work |
| 3 | User Control and Freedom | 3 | Clean navigation; no traps |
| 4 | Consistency and Standards | 3 | Collection badges make types visible; --amber aliases pending migration |
| 5 | Error Prevention | 3 | Static site; external links secured |
| 6 | Recognition Rather Than Recall | 4 | Badges visible; focus panel links named; RSS/email subscribe surfaced |
| 7 | Flexibility and Efficiency | 3 | Focus panel items are direct links; subscribe hint present |
| 8 | Aesthetic and Minimalist Design | 3 | Focus panel cleaner without numbers; badges minimal |
| 9 | Error Recovery | 2 | No 404 page confirmed; empty states not exercised |
| 10 | Help and Documentation | 3 | Subscribe CTA present; focus panel links to real work |
| **Total** | | **31/40** | **Good — up from 28** |

## Anti-Patterns Verdict

**LLM assessment**: Numbered scaffolding gone. Side-stripe borders eliminated site-wide. Focus panel shows real work (3 recent research/notes posts, collection-colored dots). Post list badges readable at a glance. Subscribe hint added. No new anti-patterns. Still in the editorial-typographic lane, but the page is more self-assured.

**Deterministic scan**: All 5 files clean. Zero real findings. single-font in BaseLayout.astro is a false positive (suppressed in config).

## Overall Impression

Materially stronger than run 1. P1 eliminated, both P2 issues resolved, multiple P3 items fixed. Hero is credible — visitor sees real work titles, not abstract descriptions. What remains is fine-tuning.

## What's Working

1. Focus panel now earns its space: "Recent work" with real titled posts is better than abstract numbered areas
2. Collection badges on archive: five mixed posts distinguishable at a glance
3. Clean prose styles: blockquote tint and full-border code blocks are invisible in the right way

## Priority Issues

**[P3] "Research archive" heading mislabels mixed-collection content**
- Content includes blog, research, and notes — heading implies research-only
- Fix: Change to "Recent posts" or "Archive", or filter to research-only
- Command: /impeccable clarify src/pages/index.astro

**[P3] No 404 page**
- No src/pages/404.astro; inbound links to moved posts hit generic error
- Fix: Create on-brand 404.astro with collection links
- Command: /impeccable harden

**[P3] Unused Nav.astro**
- Dead code, imported nowhere, confuses navigation model
- Fix: Delete or wire up

**[P3] Mobile identity signal missing**
- Sidebar tagline hidden on mobile; sticky header shows only name
- Fix: Single-line subtitle in mobile header or more prominent hero tagline
- Command: /impeccable adapt src/layouts/BaseLayout.astro

## Persona Red Flags

**Jordan**: "Research archive" sets wrong expectation for mixed content; badges help but heading misleads first.
**Casey**: Tap targets resolved (44px). Focus panel collapses correctly. No new red flags.
**Danko (practitioner reader)**: Well-served — badges, focus panel links, subscribe hint all working.

## Minor Observations

- focusPosts may show all notes if no recent research (1 research vs 6 notes by date)
- --amber alias migration still pending (badge.tsx, button.tsx, MobileNav.tsx still reference old names)
- Grain texture SVG has hardcoded accent hex stroke, won't follow --accent token changes
