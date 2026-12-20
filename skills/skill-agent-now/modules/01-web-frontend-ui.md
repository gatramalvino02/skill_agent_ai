# Module 01 — Web, Frontend & Anti-Slop UI Engineering

## Architecture & State
- Match existing repo conventions (Next.js App/Pages Router, React, Vue, SvelteKit, Astro, or Vanilla Web) before adding abstractions.
- Keep server vs client boundaries clean: minimize client JS bundles, co-locate data fetching, and handle `loading`, `empty`, `error`, and `success` states explicitly on every async view.

## Anti-Slop UI & Design Precision
- Avoid generic AI-slop templates (random neon purple gradients, broken spacing, unaligned cards, fake placeholder buttons).
- Enforce consistent design tokens (spacing scale, typography hierarchy, surface contrast, semantic status colors, dark/light harmony).
- Every interactive control must have visible hover, focus-visible, active, disabled, and loading states.

## Accessibility (a11y) & Core Web Vitals (CWV)
- Use native semantic HTML (`<button>`, `<nav>`, `<main>`, `<dialog>`, `<label for>`) before ARIA overrides.
- Ensure keyboard navigation (`Tab`, `Enter`, `Escape`), contrast >= `4.5:1`, explicit `width`/`height` on media (zero CLS), and prioritized hero assets (`fetchpriority="high"`, lazy-load below fold).
- Sanitize any untrusted HTML/Markdown before rendering (prevent XSS).
