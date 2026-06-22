---
target: src/pages/index.astro
total_score: 28
p0_count: 0
p1_count: 1
timestamp: 2026-06-22T13-43-32Z
slug: src-pages-index-astro
---
## Design Health Score

| # | Heuristic | Score | Key Issue |
|---|-----------|-------|-----------|
| 1 | Visibility of System Status | 3 | Active nav state clear; focus rings present; no loading states needed (static) |
| 2 | Match System / Real World | 4 | Language plain and direct throughout; no unexplained jargon |
| 3 | User Control and Freedom | 3 | Navigation clear; mobile nav escapable via Sheet; no user traps |
| 4 | Consistency and Standards | 3 | Backward-compatible --amber aliases live alongside --accent; unused Nav.astro; eyebrow class name varies |
| 5 | Error Prevention | 3 | External links have rel="noopener"; valid HTML; low error surface |
| 6 | Recognition Rather Than Recall | 3 | Nav text labels clear; icon actions have aria-label only, no visible tooltip |
| 7 | Flexibility and Efficiency | 2 | No search; no tag filtering from homepage; RSS hidden as icon only |
| 8 | Aesthetic and Minimalist Design | 3 | Mostly clean; hero copy + focus panel overlap in purpose |
| 9 | Error Recovery | 2 | No 404 page found; empty states styled but not confirmed |
| 10 | Help and Documentation | 2 | No contextual help; RSS undiscoverable to non-power-users; no subscribe path |
| **Total** | | **28/40** | **Good** |

## Anti-Patterns Verdict

**LLM assessment**: Sits in the saturated editorial-typographic lane (display serif + mono labels + restrained palette). Genuinely crafted within that lane. Hero eyebrow is one instance (acceptable). Focus panel uses 01/02/03 numbered scaffolding for non-sequential items (banned pattern). Four separate implementations of the same mono-uppercase-tracked eyebrow idiom across the site.

**Deterministic scan (detect.mjs)**: 4 findings. 2 real: side-tab accent borders at global.css:362 (.prose pre) and global.css:428 (.prose blockquote). 2 false positives: Fraunces flagged as overused (identity-preservation applies — already committed), single-font in BaseLayout (detector only saw scoped .mobile-logo style; project uses 3 families).

## Overall Impression

Genuinely crafted; avoids worst AI reflexes. Main weaknesses: two hardcoded side-stripe borders in prose styles, numbered scaffolding in focus panel, homepage tells rather than shows expertise. Biggest opportunity: lead with the work, not a description of the work.

## What's Working

1. Palette is distinctive: near-black bg + muted steel blue + category-specific hues (terracotta/teal/purple). Not beige-and-slate.
2. Sidebar layout creates a spatial grammar closer to a field notebook than a blog template.
3. Fraunces at weight 300 with -0.03em tracking reads authored, not generated; JetBrains Mono for labels is well-targeted.

## Priority Issues

**[P1] Side-stripe borders on prose code blocks and blockquotes**
- What: border-left: 3px solid var(--accent) on .prose pre (global.css:362) and .prose blockquote (global.css:428)
- Why: Most recognizable AI-generation tell in 2026. Affects every post page.
- Fix: Full border on pre; tinted background on blockquote. Let interior color carry the accent.
- Command: /impeccable polish src/styles/global.css

**[P2] Numbered scaffolding on non-sequential focus items**
- What: .focus-index (01/02/03) on items whose order carries no information
- Why: Numbers imply sequence. "web vulnerability research → recon automation → practical security notes" is not a sequence.
- Fix: Replace numeric index with · or — or remove marker entirely.
- Command: /impeccable polish src/pages/index.astro

**[P2] Homepage tells rather than shows expertise**
- What: Hero copy claims expertise; doesn't demonstrate it. Work is below the fold.
- Why: Cold visitors need proof, not description.
- Fix: Surface a compelling post title or pull-quote fragment above the fold.
- Command: /impeccable shape homepage-expertise-hero

**[P3] Four implementations of the same eyebrow idiom**
- What: .hero-eyebrow, .section-label, .focus-kicker, .page-header-label all do the same thing with slightly different tracking values
- Fix: Consolidate into a single .kicker utility class.
- Command: /impeccable extract src/styles/global.css

**[P3] RSS undiscoverable; subscribe path absent**
- What: RSS icon-only in two places; no visible text label; no subscribe affordance
- Fix: Add "RSS" text label or "Subscribe" CTA at end of recent posts.
- Command: /impeccable clarify src/pages/index.astro

## Persona Red Flags

**Jordan (First-Timer)**: RSS icon unrecognized; email icon suggests contact not subscription; no "Subscribe" found; leaves without following.

**Casey (Mobile)**: Hero social buttons are 36×36px — below 44px recommended touch target. Sidebar tagline ("security researcher & builder") hidden on mobile; mobile header shows only "Dantae".

**Danko: Security Practitioner Reader (project-specific)**: Wants to find more CTF/research posts. Homepage mixes collection types without badges (showBadge=false). No way to filter by collection from homepage. Can't distinguish research vs blog at a glance.

## Minor Observations

- Nav.astro unused — either delete or use it
- --amber/--amber-light/--amber-dim/--amber-glow aliases incomplete migration; clean up
- Grain texture SVG has hardcoded accent stroke colors; won't update if accent changes
- Homepage post cards have showBadge=false; collection type not visible
- text-wrap: balance missing on .hero-name, .post-card-title, .home-section-title

## Questions to Consider

- "What if the homepage's primary purpose was to hand the visitor one specific piece of work rather than a list of recent posts?"
- "The sidebar tagline says 'security researcher & builder' but the hero tagline is four lines long — which one is the actual identity statement?"
- "What would this site look like if it removed the hero entirely and led with the archive?"
