# Tahsin Abrar — Emerald Graphite Brand Visual System

> Reverse-engineered from the final generated cover: `linkedin-cover-emerald-2800x700.png`.
> Every value below is the exact value used to build that image. Use this file to regenerate the same look for any new graphic.

---

## 1. Purpose

This skill defines the visual identity of the **Emerald Graphite** variant for professional graphics generated for Tahsin Abrar, especially:

- LinkedIn cover images
- LinkedIn posts and announcement graphics
- Portfolio hero banners
- Personal website hero sections
- Technical case-study covers
- Backend / system architecture visuals
- Professional presentation headers

The identity must communicate:

**Backend Engineering + Reliability + Scale + Cost Efficiency + Engineering Precision**

The overall impression:

> Calm, premium, modern, technical, confident, healthy-system, enterprise-ready, minimal, highly professional.

Never make the design playful, gaming-oriented, cyberpunk, neon-heavy, excessively futuristic, or visually noisy.

### Why this palette exists

- Green is the universal engineering signal for **"all systems healthy"** (uptime, passing builds, operational status).
- Green also reads as **savings and efficiency**, which supports the "Cost-Effective" message.
- LinkedIn's interface is blue, and navy + cyan is the most common tech-profile look. Dark graphite-green stands out without being loud.
- It is calmer on the eye than electric cyan.

---

## 2. Relationship to the Navy + Cyan System

This variant keeps everything structural from the original Navy + Cyan guide and changes **only the color family**.

| Item | Navy + Cyan (original) | Emerald Graphite (this file) |
|---|---|---|
| Canvas ratio | 4:1 | 4:1 (unchanged) |
| Safe zone | bottom-left 28% × 42% | unchanged |
| Layout | headline left, glass metrics right | unchanged |
| Typography | Inter / geometric sans | unchanged |
| Foundation | `#00132E` | `#04120E` |
| Deep layer | `#032147` | `#072019` |
| Architecture surface | `#053765` | `#0B3A2D` |
| Mid technical tone | `#0A5284` | `#0F6B4F` |
| Primary accent | `#18B0D4` | `#1FC98D` |
| Highlight | `#64D9F3` | `#6EF0C0` |

Rule: **never mix the two palettes in one graphic.** A graphic is either Navy + Cyan or Emerald Graphite.

---

## 3. Core Brand Personality

The brand represents an engineer who:

- Designs scalable backend systems
- Works on cloud infrastructure
- Builds APIs and database-driven platforms
- Thinks in systems and architecture
- Connects engineering decisions with business outcomes
- Serves global businesses
- Values reliability, scalability, performance, and cost efficiency

### Brand keywords

`Scalable` `Reliable` `Healthy` `Architectural` `Engineering` `Global` `Precise` `Cloud` `Enterprise` `Modern` `Technical` `Premium` `Minimal` `Impact-driven`

---

## 4. Mandatory Canvas Ratio

**Always exactly 4:1.** `width ÷ height = 4`.

Reference build:

- Design canvas: **1400 × 350 CSS px**
- Export: **device scale factor 2 → 2800 × 700 px**

Other acceptable sizes: 3200×800, 2400×600, 2000×500, 1600×400.

Do NOT generate 16:9, 3:1, 21:9, square, portrait, or approximate ratios.

The composition must be designed for the 4:1 panoramic canvas.

---

## 5. LinkedIn Profile-Image Safe Zone

LinkedIn's profile photo overlaps the lower-left of the cover.

### Bottom-left exclusion zone

- **X: 0–28%** of canvas width (0–392 px on the 1400 canvas)
- **Y: 58–100%** of canvas height (203–350 px on the 350 canvas)

Keep this area free of: statistics, logos, technology names, important icons, CTA text, subtitles, business metrics.

Allowed in this area: **background glow and ambient light only.**

In the reference image, the lower-left corner holds the brightest emerald glow, which makes the profile-photo zone visually attractive but informationally empty.

Reference positions (1400 × 350 canvas):

| Element | Position |
|---|---|
| Micro-label chip | left 84, top 28 |
| Headline | left 82, top 62, two lines |
| Supporting line | left 84, top 182 (bottom edge ≈ 200, above the 203 line) |
| Metrics glass panel | left 884, top 96, 448 × 134 |
| Glow center | far lower-left, (−70, 410) |

Also keep important content inside the central ~90% width (x ≈ 60 to 1340), because LinkedIn mobile crops the sides slightly.

---

## 6. Primary Color System

### Graphite Black-Green (Foundation)

`#04120E` — rgb(4, 18, 14)

Primary background. Canvas foundation, dark negative space, premium depth.

### Gradient Mid

`#06190F`

Used only inside the base gradient as a transition stop.

### Deep Infrastructure Green

`#072019` — rgb(7, 32, 25)

Secondary background layer. Used in the base gradient and as the fade-out color of every radial glow.

### Architecture Green

`#0B3A2D`

Architectural surfaces, secondary panels, depth.

### Medium Technical Green

`#0F6B4F` — rgb(15, 107, 79)

Use sparingly for: glow mid-stops, ribbon fills, atmospheric illumination. This is the "saturated" middle of every glow.

### Glass Base

rgb(8, 44, 34)

The tint of the glass panel, applied at roughly 52% opacity.

---

## 7. Accent Color System

### Primary Emerald

`#1FC98D` — rgb(31, 201, 141)

Main brand accent. Use for: gradient headline phrase (middle stop), separator dots, ribbon fills, architecture lines, glow body.

### High-Energy Mint

`#6EF0C0` — rgb(110, 240, 192)

Highlights only. Use for: micro-label text, icon strokes, glass border, edge light, glow center, node dots, start of the headline gradient.

Never use large blocks of this color.

### Headline Gradient End

`#19A874`

The darker end of the highlight gradient. Chosen so the phrase stays readable on near-black.

### Node Core

`#C9FBE6`

Tiny node dots only.

---

## 8. Neutral Colors

| Role | Value |
|---|---|
| Primary text (headline) | `#F5F7FA` |
| Metric numbers | `#FFFFFF` |
| Supporting line | `#DDE7EE` |
| Metric labels | `#CFDCE4` |
| Muted / structural | `#748497`, `#414E64` (only for rare subtle lines) |
| Glass dividers | white at 28% center, fading to transparent |

Text is always neutral near-white. **Never tint body text green.**

---

## 9. Color Distribution Rule

Approximately:

- **70–75%** graphite black-green and deep greens
- **15–20%** mid-green glow, glass, and architecture
- **5–8%** white / light typography
- **2–5%** emerald and mint accents

Emerald must feel valuable because it is used selectively. It must never dominate the entire visual.

---

## 10. Background System (Layer Stack)

The background is **never a flat rectangle.** Build it in this exact order, bottom to top:

| # | Layer | Specification |
|---|---|---|
| 1 | Base gradient | `linear-gradient(62deg, #04120E 0%, #06190F 38%, #072019 62%, #04120E 100%)` |
| 2 | Primary radial glow | Lower-left, see section 11 |
| 3 | Secondary radial glow | Right side, behind architecture and panel, see section 11 |
| 4 | Dot matrix | Right half only, see section 14 |
| 5 | Architecture SVG | Arcs, ribbons, nodes, right side only, see section 13 |
| 6 | Readability shield | Dark radial behind headline, see section 12 |
| 7 | Content | Chip, headline, supporting line, glass panel |
| 8 | Film grain | Very subtle, over everything, see section 14 |

---

## 11. Radial Ambient Glow — Signature Effect

The radial ambient glow is the signature of this identity. It must be **clearly visible** and feel like atmospheric light, not a Photoshop spotlight.

### Primary glow (lower-left)

```css
radial-gradient(ellipse 820px 600px at -70px 410px,
  rgba(110,240,192,.95) 0%,
  rgba(31,201,141,.78) 14%,
  rgba(15,107,79,.78) 36%,
  rgba(7,32,25,.46) 60%,
  rgba(4,18,14,0) 82%);
```

- Center sits **outside** the canvas (left of and below the edge), so only the glow's upper-right falloff is visible.
- Transition: **mint → emerald → saturated mid-green → deep green → transparent graphite.**
- Roughly 30–40% of the canvas width in visible radius.
- No visible circular edge. No banding (see grain, section 14).

### Secondary glow (right side)

```css
radial-gradient(ellipse 520px 380px at 1210px 60px,
  rgba(31,201,141,.52) 0%,
  rgba(15,107,79,.46) 42%,
  rgba(7,32,25,0) 80%),
radial-gradient(ellipse 300px 220px at 1120px 330px,
  rgba(31,201,141,.16) 0%,
  rgba(7,32,25,0) 80%);
```

Purpose: gives the glass panel something luminous to blur and refract, and lights the architecture from behind.

### Placement rules

- Never place the strongest glow directly beneath the headline.
- The brightest point is the lower-left corner.
- The secondary glow is softer and sits behind the architecture.

---

## 12. Readability Shield

Background drama must never reduce text readability.

A dark radial sits between the glow and the headline:

```css
radial-gradient(ellipse 560px 190px at 360px 118px,
  rgba(4,18,14,.60) 0%,
  rgba(4,18,14,.34) 55%,
  rgba(4,18,14,0) 100%);
```

If glow ever intersects typography: reduce the glow locally, strengthen the shield, or move the glow center. **Never add text shadows to compensate.**

Target contrast: headline ≥ 12:1 against its local background; supporting line ≥ 9:1.

---

## 13. Architectural / Structural Visual Language

The right ~45% of the canvas carries a quiet infrastructure motif. It communicates **systems, layers, scale, structure** without literal server racks.

All of it sits inside an SVG masked so it fades to nothing toward the left: transparent until 50% of width, fully visible by 72%.

### 13.1 Concentric arcs

Center: **(1175, 170)** on the 1400 × 350 canvas.

| Radius | Style |
|---|---|
| 120, 175, 235, 300, 372 | 1 px, `rgba(110,240,192,.20)` |
| 235 | 1.6 px highlight, gradient mint, bright toward upper-right, transparent at both ends |
| 175 | 1.2 px highlight, emerald, bright mid, transparent at both ends |
| 300 | 1.2 px highlight, mint, 60% opacity |

Highlight gradient stops: transparent → mint at ~78% (up to .85 alpha) → transparent.

### 13.2 Layered ribbons (data-flow bands)

- 4 smooth S-curve bands, each ~26 px thick, starting around x = 720 and sweeping up to the top-right.
- Each band is offset ~30 px vertically from the previous one.
- Fill: gradient from transparent (lower-left) → `rgba(15,107,79,.55)` → `rgba(31,201,141,.38)` (upper-right).
- Band opacity decreases per layer: .90, .78, .66, .54.
- Upper edge: 1 px line, mint, peaking around .75 alpha, fading at both ends.

### 13.3 Nodes

- 5 nodes sit on the outer arcs (radius 300, 235, 300, 235, 175 at angles −38°, −62°, −112°, −148°, −24°).
- Node core: 2.2 px, `#C9FBE6`.
- Node halo: 9 px radius radial mint, 55% opacity.
- A thin 1 px polyline (`rgba(110,240,192,.30)`) joins four of them.

### Style rules

Clean, curved, engineered, premium, dimensional. Never: spaceships, robots, code rain, circuit boards, hacker terminals, floating cubes, futuristic cities.

---

## 14. Texture System

### Dot matrix

```css
background-image: radial-gradient(rgba(170,245,215,.55) 1px, transparent 1.2px);
background-size: 16px 16px;
opacity: .16;
mask-image: linear-gradient(90deg, transparent 48%, #000 82%);
```

Right half only. Texture, not content.

### Film grain (anti-banding)

SVG `feTurbulence`, `type="fractalNoise"`, `baseFrequency=".9"`, `numOctaves="2"`, desaturated, overlaid at **opacity .06** with `mix-blend-mode: overlay`.

This prevents gradient banding and gives the image a natural, photographic quality so it does not look AI-generated.

### Texture prominence

All textures stay between 5% and 20% visual prominence.

---

## 15. Glassmorphism System

Glassmorphism is **strong enough to be clearly visible but restrained: one primary glass panel only.**

The glass appears in two places only:

1. The metrics panel (primary)
2. The small micro-label chip (secondary, same recipe, smaller)

### Primary glass panel (exact recipe)

```css
position: absolute; left: 884px; top: 96px; width: 448px; height: 134px;
border-radius: 20px;
background:
  linear-gradient(145deg, rgba(110,240,192,.20) 0%, rgba(31,201,141,.07) 26%, rgba(8,44,34,0) 55%),
  rgba(8,44,34,.52);
backdrop-filter: blur(15px) saturate(150%);      /* ≈ 30 px at 2× export */
border: 1.2px solid rgba(110,240,192,.58);
box-shadow:
  0 24px 60px rgba(0,10,6,.55),                  /* large soft shadow */
  0 0 38px rgba(31,201,141,.14),                 /* faint emerald halo */
  inset 0 1px 0 rgba(255,255,255,.38),           /* top-edge highlight */
  inset 0 0 44px rgba(31,201,141,.07);           /* inner glow */
```

### Top-edge light line

A 1 px line along the top edge, inset 22 px from each side:

`linear-gradient(90deg, transparent, rgba(190,255,230,.95) 50%, transparent)`

### Dividers

Vertical, 1 px, inset 24 px from top and bottom:

`linear-gradient(180deg, transparent, rgba(255,255,255,.28), transparent)`

### Micro-label chip (same language, smaller)

```css
height: 24px; padding: 0 12px 0 10px; border-radius: 8px;
background: linear-gradient(135deg, rgba(110,240,192,.20), rgba(8,44,34,.55));
border: 1px solid rgba(110,240,192,.45);
backdrop-filter: blur(12px);
box-shadow: inset 0 1px 0 rgba(255,255,255,.22);
```

Contains a 6 px mint dot with an 8 px mint glow, then the label text.

### Why the glass looks real

The panel sits over luminous content (secondary glow, arcs, ribbons). Blur and saturation of that content is what sells the effect. **Glass over a flat background looks fake. Always place structure or glow behind it.**

### Restrictions

Avoid: multiple floating cards, huge blur everywhere, thick neon borders, rainbow refraction, Vision Pro imitation, gaming-HUD look.

---

## 16. Typography

**Family: Inter Display** (fallback: Inter, then system sans-serif).

Acceptable alternates if Inter is unavailable: Manrope, Geist, Plus Jakarta Sans, IBM Plex Sans.

Avoid: script, handwriting, techno sci-fi, condensed gaming fonts, serif headlines, excessive italics.

### Type scale (1400 × 350 canvas → ×2 for export)

| Role | Size / line height | Weight | Tracking | Color |
|---|---|---|---|---|
| Headline | 51 px / 54 px | 750 (use 700–800) | −0.022em | `#F5F7FA` |
| Headline highlight phrase | same | same | same | gradient (below) |
| Supporting line | 15.5 px | 500 | +0.005em | `#DDE7EE` |
| Micro-label | 10.5 px | 600 | +0.14em, uppercase | `#6EF0C0` |
| Metric number | 30 px / 32 px | 750 | −0.02em | `#FFFFFF` |
| Metric label | 11.5 px | 500 | +0.01em | `#CFDCE4` |

At export (2800 × 700) the headline is ≈ 102 px with 108 px line height.

### Headline highlight gradient

Applied to **one meaningful phrase only**:

```css
background: linear-gradient(95deg, #6EF0C0 0%, #1FC98D 55%, #19A874 100%);
-webkit-background-clip: text; color: transparent;
```

Keep it subtle. No rainbow text. No glowing text. No text shadows.

### Font texture

- Tight negative tracking on large sizes for a confident, engineered feel.
- Crisp anti-aliased edges (`-webkit-font-smoothing: antialiased`).
- Clean flat fills. No outlines, no glow, no bevel.
- Wide tracking only on the tiny uppercase micro-label.

---

## 17. Copy System

### Reference copy (as used in the image)

- Micro-label: **BOOK 1:1 CALL**
- Headline: **Building Scalable Backends / That Power Global Brands** (highlight: *Global Brands*)
- Supporting line: **Robust • Secure • Cost-Effective** (words separated by 4 px emerald dots)
- Metrics:
  - **100K+** — Users Served
  - **10+** — Global Clients
  - **20–30%** — Cost Optimization

### Text density rule

Do not turn the banner into a résumé. Ideal maximum:

- 1 micro-label
- 1 headline (2 lines)
- 1 short supporting line
- 3–4 metrics
- optional credibility row

### Do not repeat the name

LinkedIn already shows the name. Do not print "Tahsin Abrar" on LinkedIn covers unless explicitly requested. Lead with the value proposition.

---

## 18. Metric Panel Rules

One horizontal glass panel, divided into 3 (or 4) equal cells.

Each cell, centered, stacked top to bottom:

1. **Icon** — 23 px, outline, single weight
2. **Number** — bold, most prominent
3. **Label** — small, secondary

Cell gap: 5 px. Icon bottom margin: 3 px.

### Icon style

- Outline only, stroke 1.6, round caps and joins, no fill
- Stroke color `#6EF0C0`
- Soft glow: `drop-shadow(0 0 5px rgba(31,201,141,.55))`
- Lucide-style set: users (Users Served), globe (Global Clients), trending-up (Cost Optimization)
- Other suitable icons: shield (Security), database, cloud, server

Never mix icon styles.

---

## 19. Layout Blueprint (1400 × 350)

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│  [BOOK 1:1 CALL]                              · dotted texture + arcs         │
│                                                                              │
│  Building Scalable Backends               ┌─────────────────────────────┐    │
│  That Power Global Brands                 │  ◎ users   ◎ globe   ◎ trend │    │
│  Robust • Secure • Cost-Effective         │  100K+     10+       20–30%  │    │
│                                           └─────────────────────────────┘    │
│                                                      ribbons + arcs           │
│  ░░ PROFILE ZONE ░░                                                          │
│  ░░ glow only    ░░                                                          │
│  ▓▓▓▓ brightest emerald glow (corner) ▓▓                                     │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Composition balance

- ~45% headline and value proposition
- ~30% architecture and atmosphere
- ~15% metrics panel
- ~10% breathing space and credibility

Negative space is mandatory. Preserve space around the headline, around the panel, and the empty lower-left region.

---

## 20. Depth Stack

```text
Foreground:  Typography, metrics, icons
↓
Midground:   Glass panel, architecture arcs and ribbons, nodes
↓
Background:  Graphite gradient, radial glows, dot matrix, grain
```

Never reverse this hierarchy.

---

## 21. Edge Lighting

Thin luminous mint lines appear on: the glass panel's top edge, the highlighted arcs, the ribbon upper edges, and node halos.

Characteristics: thin (1–1.6 px), low-frequency, controlled, elegant. Think premium architectural lighting, **not** neon gaming lighting.

---

## 22. Hierarchy of Attention

The viewer should notice, in order:

1. The headline
2. The metrics panel
3. The supporting line
4. The ambient glow and architecture (atmosphere)

Never give all text equal weight.

---

## 23. Logos and Technology Marks

- Never fabricate client logos. If authentic high-resolution assets are unavailable, omit them (as in the reference image).
- If supplied as clean PNG/SVG: convert to monochrome white at 60–75% opacity, equal visual height, generous spacing, placed **lower-right** (outside the safe zone).
- Technology marks: small, evenly spaced, monochrome, 6–9 maximum.

---

## 24. Rounded Corner Language

| Element | Radius |
|---|---|
| Glass panel | 20 px |
| Chip | 8 px |

Elegant, not bubbly. Avoid pill-shaped everything.

---

## 25. Forbidden Styles

Never introduce unless explicitly requested:

- purple, pink, or rainbow gradients
- neon green "hacker" or matrix looks
- code-rain backgrounds
- bright lime or acid-green accents
- glowing typography
- multiple glass cards
- 3D mascots, cartoons, anime
- giant laptop mockups, stock-office photography
- random floating cubes
- heavy shadows or excessive gradients
- Fiverr / YouTube-thumbnail / crypto / esports / generic Canva aesthetics

**Emerald here is deep and controlled. If it starts to look neon or "Matrix," reduce saturation and glow.**

---

## 26. Professionalism Filter

Before producing any image, check:

1. Does it look like a senior engineer's brand? If no, simplify.
2. Does it look like an enterprise technology visual? If no, remove decoration.
3. Does it look like a gaming banner or Matrix homage? If yes, remove neon.
4. Does it look like a résumé compressed into an image? If yes, remove information.
5. Is the glow hurting readability? If yes, strengthen the shield.
6. Is the glass excessive? If yes, reduce panels.
7. Is the lower-left zone empty of information? If no, move content.

---

## 27. Final Brand Principles

- More decoration vs more clarity → **CLARITY**
- More futuristic vs more professional → **PROFESSIONAL**
- More information vs stronger positioning → **POSITIONING**
- Stronger glow vs readability → **READABILITY**

> **Signature: graphite black-green foundation, a strong lower-left emerald radial glow, one frosted-glass metrics panel with mint edge light, confident Inter Display typography, quiet architectural arcs and ribbons, and engineering precision.**

---

## 28. Master Image Generation Instruction

Use the following as the governing creative direction:

> Design a sophisticated professional technology visual for a backend engineer and system architect. Maintain an exact 4:1 aspect ratio (2800 × 700). Use a graphite black-green foundation (#04120E) with deep green layers (#072019, #0B3A2D, #0F6B4F), selective emerald (#1FC98D), and mint highlights (#6EF0C0). Create a large, clearly visible radial emerald glow from the far lower-left corner, fading from mint through emerald and saturated green to transparent graphite, with a softer secondary glow behind the right-side architecture. Add quiet architectural forms on the right: concentric thin arcs, four layered curved ribbons, a few small connected nodes, and a faint dot matrix, all fading out toward the left. Use one strong frosted-glass panel for three business metrics: translucent dark-green tint at about 52% opacity, ~30 px equivalent backdrop blur with saturation boost, a 1.2 px mint border, a top-edge light line, a large soft shadow and a faint inner glow. Typography is Inter Display: a bold near-white two-line headline with tight tracking and one phrase in a mint-to-emerald gradient, a medium-weight supporting line, and a small uppercase mint micro-label. Add a darker radial readability shield behind the headline and a very subtle film grain over everything to avoid banding. Keep the lower-left profile-photo zone empty of information. Generous negative space. Never neon, gaming, hacker, crypto, or generic template aesthetics.

---

## 29. Quality Standard

The final output must suit a Senior Backend Engineer, Technical Lead, Software Architect, CTO, or enterprise technology consultant.

The viewer should intuitively perceive:

> “This person builds serious, reliable systems.”

---

## 30. Appendix — Full Reference Build (HTML/CSS)

Render at viewport 1400 × 350 with device scale factor 2 (Playwright / Chromium) to produce the 2800 × 700 PNG. Fonts: Inter Display installed locally.

```html
<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
:root{--midnight:#04120E;--infra:#072019;--arch:#0B3A2D;--tech:#0F6B4F;
      --accent:#1FC98D;--hi:#6EF0C0;--text:#F5F7FA}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1400px;height:350px;background:var(--midnight);overflow:hidden}
body{font-family:'Inter Display','Inter',sans-serif;position:relative;color:var(--text);-webkit-font-smoothing:antialiased}
.layer{position:absolute;inset:0}
.base{background:linear-gradient(62deg,#04120E 0%,#06190F 38%,#072019 62%,#04120E 100%)}
.glow1{background:radial-gradient(ellipse 820px 600px at -70px 410px,rgba(110,240,192,.95) 0%,rgba(31,201,141,.78) 14%,rgba(15,107,79,.78) 36%,rgba(7,32,25,.46) 60%,rgba(4,18,14,0) 82%)}
.glow2{background:radial-gradient(ellipse 520px 380px at 1210px 60px,rgba(31,201,141,.52) 0%,rgba(15,107,79,.46) 42%,rgba(7,32,25,0) 80%),radial-gradient(ellipse 300px 220px at 1120px 330px,rgba(31,201,141,.16) 0%,rgba(7,32,25,0) 80%)}
.shield{background:radial-gradient(ellipse 560px 190px at 360px 118px,rgba(4,18,14,.60) 0%,rgba(4,18,14,.34) 55%,rgba(4,18,14,0) 100%)}
.dots{background-image:radial-gradient(rgba(170,245,215,.55) 1px,transparent 1.2px);background-size:16px 16px;opacity:.16;
      -webkit-mask-image:linear-gradient(90deg,transparent 48%,#000 82%);mask-image:linear-gradient(90deg,transparent 48%,#000 82%)}
svg.arch{position:absolute;inset:0;width:1400px;height:350px}
.chip{position:absolute;left:84px;top:28px;height:24px;padding:0 12px 0 10px;display:flex;align-items:center;gap:8px;border-radius:8px;
  font-size:10.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--hi);
  background:linear-gradient(135deg,rgba(110,240,192,.20),rgba(8,44,34,.55));border:1px solid rgba(110,240,192,.45);
  backdrop-filter:blur(12px);box-shadow:inset 0 1px 0 rgba(255,255,255,.22)}
.chip i{width:6px;height:6px;border-radius:50%;background:var(--hi);box-shadow:0 0 8px 1px rgba(110,240,192,.8)}
h1{position:absolute;left:82px;top:62px;font-size:51px;line-height:54px;font-weight:750;letter-spacing:-.022em;white-space:nowrap}
h1 .hl{background:linear-gradient(95deg,#6EF0C0 0%,#1FC98D 55%,#19A874 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{position:absolute;left:84px;top:182px;display:flex;align-items:center;gap:12px;font-size:15.5px;font-weight:500;color:#DDE7EE}
.sub i{width:4px;height:4px;border-radius:50%;background:var(--accent)}
.panel{position:absolute;left:884px;top:96px;width:448px;height:134px;border-radius:20px;display:flex;
  background:linear-gradient(145deg,rgba(110,240,192,.20) 0%,rgba(31,201,141,.07) 26%,rgba(8,44,34,0) 55%),rgba(8,44,34,.52);
  backdrop-filter:blur(15px) saturate(150%);border:1.2px solid rgba(110,240,192,.58);
  box-shadow:0 24px 60px rgba(0,10,6,.55),0 0 38px rgba(31,201,141,.14),inset 0 1px 0 rgba(255,255,255,.38),inset 0 0 44px rgba(31,201,141,.07)}
.panel::before{content:"";position:absolute;left:22px;right:22px;top:-1px;height:1px;background:linear-gradient(90deg,transparent,rgba(190,255,230,.95) 50%,transparent)}
.cell{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;position:relative}
.cell+.cell::before{content:"";position:absolute;left:0;top:24px;bottom:24px;width:1px;background:linear-gradient(180deg,transparent,rgba(255,255,255,.28),transparent)}
.cell svg{width:23px;height:23px;stroke:var(--hi);fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;margin-bottom:3px;filter:drop-shadow(0 0 5px rgba(31,201,141,.55))}
.num{font-size:30px;line-height:32px;font-weight:750;letter-spacing:-.02em;color:#fff}
.lab{font-size:11.5px;font-weight:500;color:#CFDCE4;letter-spacing:.01em}
.grain{opacity:.06;mix-blend-mode:overlay}
</style></head><body>
<div class="layer base"></div><div class="layer glow1"></div><div class="layer glow2"></div><div class="layer dots"></div>

<!-- Architecture: arcs, ribbons, nodes (masked to fade out toward the left) -->
<svg class="arch" viewBox="0 0 1400 350" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="arcHi" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#6EF0C0" stop-opacity="0"/><stop offset=".45" stop-color="#6EF0C0" stop-opacity="0"/><stop offset=".78" stop-color="#6EF0C0" stop-opacity=".85"/><stop offset="1" stop-color="#6EF0C0" stop-opacity="0"/></linearGradient>
    <linearGradient id="arcHi2" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#1FC98D" stop-opacity="0"/><stop offset=".5" stop-color="#1FC98D" stop-opacity=".55"/><stop offset="1" stop-color="#1FC98D" stop-opacity="0"/></linearGradient>
    <linearGradient id="band" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#0B3A2D" stop-opacity="0"/><stop offset=".4" stop-color="#0F6B4F" stop-opacity=".55"/><stop offset="1" stop-color="#1FC98D" stop-opacity=".38"/></linearGradient>
    <linearGradient id="bandEdge" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#6EF0C0" stop-opacity="0"/><stop offset=".55" stop-color="#6EF0C0" stop-opacity=".75"/><stop offset="1" stop-color="#6EF0C0" stop-opacity=".10"/></linearGradient>
    <radialGradient id="node"><stop offset="0" stop-color="#6EF0C0" stop-opacity=".95"/><stop offset="1" stop-color="#1FC98D" stop-opacity="0"/></radialGradient>
    <mask id="fadeL"><linearGradient id="fl" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".5" stop-color="#000"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#fff"/></linearGradient><rect width="1400" height="350" fill="url(#fl)"/></mask>
  </defs>
  <g mask="url(#fadeL)">
    <g id="bands"></g>
    <g fill="none">
      <g stroke="rgba(110,240,192,.20)" stroke-width="1">
        <circle cx="1175" cy="170" r="120"/><circle cx="1175" cy="170" r="175"/><circle cx="1175" cy="170" r="235"/><circle cx="1175" cy="170" r="300"/><circle cx="1175" cy="170" r="372"/>
      </g>
      <circle cx="1175" cy="170" r="235" stroke="url(#arcHi)" stroke-width="1.6"/>
      <circle cx="1175" cy="170" r="175" stroke="url(#arcHi2)" stroke-width="1.2"/>
      <circle cx="1175" cy="170" r="300" stroke="url(#arcHi)" stroke-width="1.2" opacity=".6"/>
    </g>
    <g id="nodes"></g>
  </g>
</svg>

<div class="layer shield"></div>

<div class="chip"><i></i>Book 1:1 Call</div>
<h1>Building Scalable Backends<br>That Power <span class="hl">Global Brands</span></h1>
<div class="sub"><b>Robust</b><i></i><b>Secure</b><i></i><b>Cost-Effective</b></div>

<div class="panel">
  <div class="cell"><svg viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg><div class="num">100K+</div><div class="lab">Users Served</div></div>
  <div class="cell"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg><div class="num">10+</div><div class="lab">Global Clients</div></div>
  <div class="cell"><svg viewBox="0 0 24 24"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg><div class="num">20–30%</div><div class="lab">Cost Optimization</div></div>
</div>

<svg class="layer grain" width="1400" height="350"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>

<script>
// 4 layered ribbons
const NS='http://www.w3.org/2000/svg', bands=document.getElementById('bands');
[330,300,268,236].forEach((y,i)=>{
  const h=26;
  const top=`M 720 ${y} C 860 ${y-34}, 980 ${y+36}, 1120 ${y-26} S 1320 ${y-120-i*14}, 1430 ${y-150-i*18}`;
  const bot=`L 1430 ${y-150-i*18+h} C 1320 ${y-120-i*14+h}, 1240 ${y-30+h}, 1120 ${y-26+h} S 860 ${y-34+h}, 720 ${y+h} Z`;
  const p=document.createElementNS(NS,'path'); p.setAttribute('d',top+' '+bot); p.setAttribute('fill','url(#band)'); p.setAttribute('opacity',(.9-i*.12).toFixed(2)); bands.appendChild(p);
  const e=document.createElementNS(NS,'path'); e.setAttribute('d',top); e.setAttribute('fill','none'); e.setAttribute('stroke','url(#bandEdge)'); e.setAttribute('stroke-width','1'); bands.appendChild(e);
});
// 5 nodes on arcs + thin link line
const cx=1175, cy=170, nodes=document.getElementById('nodes');
const pts=[[300,-38],[235,-62],[300,-112],[235,-148],[175,-24]].map(([r,a])=>[cx+r*Math.cos(a*Math.PI/180), cy+r*Math.sin(a*Math.PI/180)]);
const line=document.createElementNS(NS,'polyline'); line.setAttribute('points',pts.slice(0,4).map(p=>p.join(',')).join(' '));
line.setAttribute('fill','none'); line.setAttribute('stroke','rgba(110,240,192,.30)'); line.setAttribute('stroke-width','1'); nodes.appendChild(line);
pts.forEach(([x,y])=>{
  const g=document.createElementNS(NS,'circle'); g.setAttribute('cx',x); g.setAttribute('cy',y); g.setAttribute('r',9); g.setAttribute('fill','url(#node)'); g.setAttribute('opacity','.55'); nodes.appendChild(g);
  const c=document.createElementNS(NS,'circle'); c.setAttribute('cx',x); c.setAttribute('cy',y); c.setAttribute('r',2.2); c.setAttribute('fill','#C9FBE6'); nodes.appendChild(c);
});
</script>
</body></html>
```

### Render command (Python + Playwright)

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width':1400,'height':350}, device_scale_factor=2)
    pg.goto('file:///path/to/cover.html'); pg.wait_for_timeout(600)
    pg.screenshot(path='cover.png', clip={'x':0,'y':0,'width':1400,'height':350})
    b.close()
```

Output: exactly **2800 × 700 px**.

---

## 31. Content Adaptation

### Constant (never change)

- graphite black-green foundation
- emerald and mint accents
- lower-left radial ambient glow
- one frosted-glass panel with mint edge light
- Inter Display typography and the same type scale logic
- architecture on the right, fading out toward the left
- grain and dot texture
- empty profile-photo zone
- minimalism and high readability

### Variable (change per graphic)

- headline and highlight phrase
- supporting line
- metrics and icons
- micro-label
- optional logos or technology marks
- architecture details (arc count, ribbon count)
