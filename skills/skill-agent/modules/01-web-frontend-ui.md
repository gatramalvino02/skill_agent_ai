# Module 01 — Web, Anti-Slop UI, WCAG 2.2 AA, CWV & Browser Verification

Scoped **strictly to Web / Frontend UI & Copy**. Never apply visual rules to backend/CLI/systems tasks (`modules/02-backend-api-data.md`).

## 1. Visual & Layout Anti-Slop Bans
- Zero cookie-cutter SaaS skeleton (`centered pill badge` + `gradient H1` + `2 pill buttons` + `3 fake stats` + `3 identical icon-in-circle cards` + `fake Mac-dots window` + unrequested testimonial/pricing/FAQ padding).
- Zero neon glows, purple/indigo/cyan AI gradients (`#6366F1`, `#8B5CF6`, `#06B6D4`), `bg-clip-text text-transparent` headlines, floating blobs, stacked `backdrop-blur-2xl+`, fake metrics (`99.9%`, `10x`), emoji UI chrome, or gimmick `animate-bounce`/`animate-pulse`.
- Zero CSS/UI dependency bloat: prefer native CSS Grid/Flexbox, `<dialog>`/`popover`, and purposeful `150–200ms ease-out` transitions.

## 2. Context-Matched Design Contract (Lock Before Writing CSS/JSX)
Choose the lane fitting the actual domain:
- **`editorial-craft`** (portfolio, publishing, brand): warm paper `#F7F5F0`, charcoal `#161616`, serif/grotesk display + clean sans, `0–6px` radius.
- **`warm-minimal`** (utility, docs, calm SaaS): layered `#F5F4F0` + `#FFFFFF`, single earth/slate/forest accent (`#2D4A3E`, `#9A3412`, `#1E3A5F`).
- **`swiss-grid`** (agency, catalog, architecture): crisp `1px` grid rules, asymmetric hierarchy, `tabular-nums`, 1 signal accent.
- **`high-contrast-utility`** (dashboards, trading, dev tools): matte `#FAFAFA` or `#0F1012`/`#141518`, `1px` hairlines, zero neon glow, dense scan hierarchy.
- **60-30-10 & Typography**: 1 expressive display font + legible body + monospace (`tabular-nums`), `52–68ch` measure, real `loading`/`empty`/`error` states, max 1 restrained accent.

## 3. Copywriting Bans (ID & EN)
- Ban `Lorem Ipsum`, `John Doe`, `Acme Corp`, fake startup names (`NexGen`, `AuraDocs`, `NovaMind`, `FlowSync`).
- Ban `"Bukan sekadar X — tapi Y"` / `"It's not just X — it's Y"`, cliché buzzwords (`di era digital`, `solusi komprehensif`, `revolusioner`, `seamless`, `cutting-edge`, `game-changer`, `elevate`, `unleash`).

## 4. Accessibility (WCAG 2.2 AA), CWV & Local Server Verification
- Semantic HTML (`<header>`, `<nav>`, `<main>`, native `<button>`/`<a>`/`<dialog>`), `:focus-visible`, `aria-label` on icon buttons, `>=44px` touch targets, `prefers-reduced-motion`, `>=4.5:1` contrast, explicit image dimensions (zero `CLS`), `fetchpriority="high"` hero (`LCP`), non-blocking handlers (`INP`), sanitize untrusted HTML (prevent XSS).
- **Live Browser Gate** (when web app runs locally): build check first -> launch isolated server with `CI=true` -> check **Desktop (`1440x900`)** & **Mobile (`375x812`, `scrollWidth <= innerWidth` zero horizontal overflow)**, zero console/hydration errors, zero 404s, interactive controls working -> **terminate temporary background server cleanly** (process-tree kill) when done.

## 5. Pre-Delivery Quick Audit
Verify silently: no AI-slop skeleton/neon/fake stats | domain-matched 60-30-10 palette | clean typography & `tabular-nums` | real loading/empty/error states | WCAG 2.2 AA + CWV | clean `1440px` & `375px` mobile (no overflow) | zero dead links or leaked secrets.
