# Module 05: Web UI, Accessibility & Anti-Slop Rules

Scoped **STRICTLY to Web / Frontend UI & Copy** (`05` + `07`). Never apply visual/UI rules to backend/CLI/systems tasks (`modules/06-core-coding.md`).

Respect `web_ui` settings in `config.yaml` (`web-only` | `web-ui` | `copy` | `off`). **Strict Anti-AI-Slop by default**: purposeful, crafted animations and motion are encouraged when they elevate UX, while generic AI-slop skeletons/clichés stay banned unless the user explicitly asks for them.

## Part A: Visual & Layout Bans

1. **Zero Cookie-Cutter SaaS Skeleton**: Never emit `centered pill badge` + `centered gradient H1` + `2 pill buttons` + `3 fake stat numbers` + `3 identical icon-in-circle cards` + `fake Mac-dots window mockup` + unrequested testimonial/pricing/FAQ padding.
2. **Zero Icon-in-Circle Card Spam**: Replace repeating `rounded-2xl` + `w-12 h-12 rounded-xl bg-accent/10` icon cards with editorial rows, asymmetric grids, bordered index lists, or genuine interactive controls.
3. **Zero Neon / AI Gradient / Heavy Blur Clichés**: Ban neon glows, radial hero blobs, purple/indigo/cyan AI gradients (`#6366F1`, `#8B5CF6`, `#06B6D4`), `bg-clip-text text-transparent` headlines, and stacked `backdrop-blur-2xl+` translucent cards. Use tonal surface shifts (`3-6%`) and `1px` structural borders (`rgba(..., 0.08-0.14)`).
4. **Zero Fake Stats, Emoji Chrome & Gimmick Motion**: Ban hollow stat strips (`99.9%`, `10x`, `24/7 AI`), emoji prefixes in nav/headings/buttons, and decorative `animate-bounce` / `animate-pulse` loops.
5. **Real Hero Breathing Room & Scale**: Give landing heroes genuine spacing (`min-h-[80vh]` or `py-24`–`py-36`) and clear typographic contrast (`>=3x` H1-to-body ratio on display heroes).
6. **Zero CSS & Dependency Bloat**: Never install heavy animation/UI libraries for layouts or states achievable cleanly with native CSS Grid/Flexbox, native `<dialog>`/`popover`, and restrained `150-200ms` transitions.

## Part B: Context-Matched Design Contract (Lock Before Writing CSS/JSX)

When `default_ui_vibe: "auto"`, choose the lane that fits the **actual product domain** (never force paper-editorial onto a data-dense SaaS tool or terminal):
- `editorial-craft` (publishing, portfolio, brand story): warm paper `#F7F5F0`, charcoal `#161616`, serif/grotesk display + clean sans, `0-6px` radius.
- `warm-minimal` (consumer utility, docs, calm SaaS): layered `#F5F4F0` + `#FFFFFF`, single earth/slate/forest accent (`#2D4A3E`, `#9A3412`, `#1E3A5F`).
- `swiss-grid` (agency, architecture, catalog): visible `1px` grid rules, asymmetric grotesk hierarchy, `tabular-nums`, 1 signal accent.
- `high-contrast-utility` (dashboards, trading, analytics, dev tools): crisp light `#FAFAFA` or matte `#0F1012` / `#141518`, `1px` hairlines, zero neon glow, dense scannable hierarchy.

Rules:
- **Typography**: Pair 1 characterful display font with 1 legible body font + monospace (`tabular-nums` for numbers/tables); tight display tracking (`-0.025em` to `-0.04em`), `52-68ch` reading measure.
- **60-30-10 Color Discipline**: 1 primary canvas, 1 secondary surface, primary + muted ink (WCAG AA contrast), and **at most 1 restrained accent** for primary actions.
- **Asymmetric Rhythm & Tactile States**: Vary layout rhythm across sections; implement `150-200ms ease-out` hover/active states plus real loading, empty, and error states.

## Part C: Copywriting & Naming Bans (ID & EN)

- Zero `Lorem Ipsum`, `John Doe`, `Acme Corp`, or fake compound AI startup names (`NexGen`, `AuraDocs`, `NovaMind`, `FlowSync`, `ChurnGuard`).
- Zero `"Bukan sekadar X — tapi Y"` / `"It's not just X — it's Y"` symmetry formulas; max 1 em-dash (`—`) per page; zero 3-adjective triplets (`"cepat, andal, dan skalabel"`).
- Ban cliché buzzwords (`di era digital`, `solusi komprehensif`, `tak hanya itu`, `revolusioner`, `delve`, `tapestry`, `seamless`, `cutting-edge`, `game-changer`, `unleash`, `elevate`, `supercharge`).

## Part D: Accessibility (WCAG 2.2 AA) & Core Web Vitals

- **Accessibility**: Semantic landmarks (`<header>`, `<nav>`, `<main>`), native `<button>` / `<a>` / `<dialog>` over clickable `<div>`, visible `:focus-visible` ring, keyboard navigation (`Escape` closes modals), explicit `aria-label` on icon-only controls, `>=44px` mobile touch targets, `prefers-reduced-motion` support, >=4.5:1 body contrast.
- **Core Web Vitals**:
  - `LCP`: Preload/prioritize above-the-fold hero media (`fetchpriority="high"`), avoid render-blocking scripts or massive client JS bundles for static text.
  - `CLS`: Always set explicit `width`/`height` or CSS `aspect-ratio` on images/embeds; reserve skeleton space for async widgets.
  - `INP`: Keep event handlers non-blocking; debounce heavy filtering/search inputs.

## Part E: 14-Point Pre-Delivery Audit

Verify silently before launching `modules/07-web-runner.md`:
1. [ ] No centered-badge + gradient-H1 + 3-icon-card + fake-mockup skeleton.
2. [ ] No unrequested filler sections (fake testimonials/pricing/FAQ).
3. [ ] No neon glows, purple/indigo/cyan gradients, gradient text, or floating blobs.
4. [ ] No heavy glassmorphism (`backdrop-blur-2xl+`) or muddy drop shadows.
5. [ ] Hero spacing (`>=80vh` or generous padding) and H1/body contrast (`>=3x`) match domain.
6. [ ] Expressive display font + clean body + `tabular-nums` on numbers.
7. [ ] Grounded 60-30-10 palette matching domain vibe (max 1 restrained accent).
8. [ ] Varied section compositions (no repeated card grids).
9. [ ] No fake stats (`99.9%`, `10x`) or emoji prefixes in UI chrome.
10. [ ] No fake startup names, placeholder copy, or AI rhetoric clichés.
11. [ ] Real loading/empty/error states and restrained `150-200ms` transitions.
12. [ ] WCAG 2.2 AA: semantic HTML, `:focus-visible`, ARIA labels, `>=44px` tap targets, AA contrast.
13. [ ] CWV hygiene: explicit image dimensions (`CLS`), prioritized hero media (`LCP`), responsive handlers (`INP`).
14. [ ] Clean Desktop (`1440px`) + Mobile (`375px`, zero horizontal overflow) + zero dead links.
