# Lessons Learned — Luxury Website Stack, Styling & Animation System

Companion guide to [BLENDER_SCROLL_LESSONS.md](./BLENDER_SCROLL_LESSONS.md) and [SCROLL_SEQUENCE_LESSONS.md](./SCROLL_SEQUENCE_LESSONS.md) documenting the exact **technologies, design system, visual preferences, animation physics, component architecture, and hard-won frontend gotchas** used in the **Atelier Interactive 3D Luxury Catalog**.

---

## 1. Core Technology Stack

| Layer | Technology | Why We Use It |
| :--- | :--- | :--- |
| Build tool | **Vite 6** (`vite.config.ts`, `assetsInlineLimit: 0`) | Instant dev HMR, content-hashed production bundles, keeps assets external for CDN caching |
| UI framework | **React 19** + **TypeScript 5.8** | Strict data-driven showcase configs (`ProductShowcase`) with zero type drift |
| Styling | **Tailwind CSS v4** (`@tailwindcss/vite`) | Clean utility tokens, CSS custom properties for per-product theme switching |
| Motion & physics | **Motion** (`motion/react` v12) | Spring-damped mouse parallax, `layoutId` shared-element pills, `useScroll`/`useTransform`, `AnimatePresence` |
| Scroll engine | **GSAP + ScrollTrigger (`@gsap/react`)** | Industry-standard `scrub: 0.12` desktop scroll stage + custom touch `1:1` drag with `0.75–1.05s` `power2.out` glide on mobile |
| 3D Carousel | **Embla Carousel** (`embla-carousel-react` v8) | Lightweight headless loop engine driving a custom RAF continuous Coverflow spin + drag physics |
| Graphics / icons | **Procedural SVG** (`LuxuryIcons.tsx`) | Bespoke polar-math horology/jewelry emblems matching product silhouettes *(avoid generic icon sets where luxury silhouettes matter)* |
| Hosting | **AWS S3 (private) + CloudFront OAC** | Pay-as-you-go HTTPS, HTTP/2 & HTTP/3, Brotli/Gzip, `CachingOptimized`, 1-year immutable asset caching |

> **Windows PowerShell 5.1 note**: Run **`npm.cmd`** (avoids `npm.ps1` execution policy blocks) and chain commands with `;` + `$LASTEXITCODE` checks instead of `&&` / `||`.

---

## 2. Visual Design System & Styling Preferences

### Color & Dynamic Theme Tokens
- **Canvas & surface base**: True pitch black (`#000000`) for the stage backdrop so `mix-blend-lighten` `<canvas>` blends invisibly; layered obsidian cards (`#040406`, `#07070b`, `#0a0a10`) with ultra-fine translucent borders (`border-white/10` → `border-white/24`).
- **Dynamic per-product CSS custom properties** synced on `document.documentElement` inside `App.tsx`:
  - `--accent`, `--accent-soft`, `--accent-glow`, `--accent-secondary`
  - Examples: Watch `#e2a47e` (rose gold), Ring `#eac16b` (yellow gold), Pendant `#5b9bff` (sapphire blue), Perfume `#e6c68f` (champagne).
- **Harmonized navigation colors**: Keep **inactive** product icons in both the navbar pill switcher and footer `Experiences` list unified in warm champagne/rose gold (`#e6c68f`) so no single blue icon sticks out; reserve the dramatic color shift (`#5b9bff`) for the **active** pill, crest, buttons, eyebrows, and page atmosphere when visiting that product.
- **Avoid visual clutter**:
  - Use **`Catalog`** (not `Archive`) everywhere in labels and anchors (`#catalog`).
  - Keep **Materials & Craft** purely typographic (small `10px` color dot + `2px` accent rule + plain-English *Where It's Used* / *Finish & Purpose*). Avoid mystery numbers (`0.08 Ra`), arbitrary score rings, or boxy color squares.
  - Match button icons to intent: use minimalist shopping bag (`BoutiqueBagIcon`, never hotel-like key or sparkle star). *(Consider `Acquire` with a bag icon or `Inquire` for inquiry-only forms.)*

### Typography
Loaded from Google Fonts in `index.html` and mapped in `src/index.css`:
- **Display headings**: `Cormorant Garamond` (`.font-serif-display`, light/normal weight, tight tracking `-0.015em` to `-0.02em`, crisp line-height `0.98–1.02`).
- **Body & UI labels**: `Inter` (light `300` for relaxed editorial body copy, uppercase micro-eyebrows at `10–11px` with wide tracking `0.18em–0.28em`).
- **Numbers, indices & shortcuts**: `JetBrains Mono` (`.tabular-mono`, `font-variant-numeric: tabular-nums`) so counters and indices never jitter horizontally.

### Surface Polish & Micro-Details
- **Button shimmer sweep (`.btn-sheen`)**: Skewed translucent linear-gradient highlight translating `-140% → 260%` on hover (`0.85s`).
- **Frosted floating navbar**: Full-pill fixed header (`top-0`, `rounded-full`, `backdrop-blur-xl` → `backdrop-blur-2xl` after `48px` scroll).
- **Minimal custom scrollbar**: Thin `6px` dark track with translucent thumb lighting up to `--accent` on hover.

---

## 3. Animation Architecture & Physics Recipes

We layer **five coordinated animation systems** — each chosen for a specific job so motion feels fluid and intentional instead of chaotic:

### A. Scroll-Scrubbed Canvas Stage (`ScrollStage.tsx`)
See [SCROLL_SEQUENCE_LESSONS.md](./SCROLL_SEQUENCE_LESSONS.md) for the full desktop/mobile tuning guide, benchmarks, and dead ends avoided:
- **Desktop**: `GSAP ScrollTrigger` (`scrub: 0.12`, `fastScrollEnd: true`, `ignoreMobileResize: true`), exact **`12px/frame`** (`calc(100dvh + (N - 1) * 12px)`), full **`1080p q=90`** decoded via `createImageBitmap()` (LRU max `1` active piece, `.close()` on switch), labeled right-edge chapter rail.
- **Mobile (touch)**: Locked **`100svh`** (ignores toolbar collapse height shifts), free **`1:1` thumb drag (`8px/frame`, `952px` arc)** + **`0.75–1.05s` `power2.out`** release glide (`vel * 0.34`), mobile chapter dots hidden, **`120` full `720p q=90`** frames (`4.25–6.44 MB`).
- **Opaque `<canvas>` (`alpha: false`, no `mix-blend-lighten`)**, single sharp frame draws (`globalAlpha = 1`), instant **`frame_0001`** reveal (no blocking loader, repainted via `loadedVersion={sequence.progress}`), priority keyframe queue (`6` mobile / `8` desktop workers), and `computeBeatSig()` (zero React re-renders across steady beats).

### B. Mouse-Reactive Interactive Background (`InteractiveBackgroundGrid.tsx`)
- Fixed full-viewport `pointer-events-none` background behind everything (`z-0`, `perspective: 1200px`).
- **Dual spring speeds**:
  - Tight spring (`stiffness: 260, damping: 28, mass: 0.45`) for crisp cursor spotlight masks & scanning hairlines.
  - Slow dreamy spring (`stiffness: 95, damping: 24, mass: 0.9`) for the ambient radial aura & subtle opposite-direction 3D grid parallax (`rotateX`/`rotateY ±2.2°`, `x ±18px`, `y ±14px`).
- **5 stacked layers**: base subtle grid (`56px`), masked accent grid (`56px` + `168px` major rules), glowing intersection micro-dots, scanning X/Y hairlines, and radial edge vignette keeping borders pure black.

### C. Interactive 3D Card Tilt (`TiltCard3D.tsx`)
- Normalizes cursor position `(0..1)` into spring-damped `rotateX`/`rotateY` (`stiffness: 260, damping: 24, mass: 0.55`, `maxTilt 6–11°`).
- Pairs **two radial cursor-tracking overlays**: specular `borderBg` highlight (`-inset-[1px]`) and `mix-blend-screen` glass glare sheen (`opacity` fades cleanly on mouse leave).

### D. Spinning 3D Embla Coverflow Carousel (`CollectionCarousel3D.tsx`)
- **Exactly 1 unique slide per product** (4 slides, 4 indicator dots); hovering each card cross-fades to its unfolded/exploded frame (`ASSEMBLED` → `UNFOLDED`).
- **Coverflow perspective transform** synced directly to Embla's `scrollProgress`:
  - Shortest-arc loop wrap around `0..1`
  - `dist = clamp(diffToTarget * 2.6, -1.65, 1.65)`
  - `rotateY = clamp(dist * -28, -38, 38)` · `scale = clamp(1 - absDist * 0.145, 0.76, 1)` · `translateZ = -absDist * 135` · `opacity = clamp(1 - absDist * 0.36, 0.32, 1)` · soft blur beyond `absDist > 0.65`.
- **Smooth auto-spin (`52 px/s`)**: Advances `engine.location` directly in a RAF loop (yielding cleanly during drags/programmed glides) and **stops immediately on pointerDown or click**.
  - First click while spinning stops & centers the card; second click opens that study.
- **Wide card basis** (`lg:basis-[44%] xl:basis-[40%]`) ensures seamless Embla looping even on wide desktop monitors with only 4 slides.

### E. Shared-Element UI Transitions & 3D Specs (`Navbar.tsx`, `SpecsSection.tsx`)
- **`layoutId` spring pills** (`stiffness: 420, damping: 32`) slide smoothly across navbar tabs, `3D Stack` / `Explode All` switches, `01–04` active tab underlines, and active material bars.
- **`AnimatePresence mode="wait"`** cleanly fades product switches, Vitrine callout badges, and **Materials & Craft** detail updates without abrupt snaps.
- **Scroll-scrubbed backdrop** (`useScroll` + `useSpring`) gently rotates wireframe rings, shifts a perspective horizon grid, and sweeps a top prism seam across `#specs`.
- **Balanced 3D Stack**: Front card opaque (`bg-[#0a0a10]`) with back-card body text hidden so zero ghost text bleeds through; gentle floating icon bob (`rotateY: [-14, 14, -14]`) keeps icons readable rather than flipping edge-on.

---

## 4. Layout, Symmetry & Alignment Rules

- **Pixel-locked equal-height split sections**: On desktop, lock paired columns to the exact same height (`lg:h-[468px]` on Specifications) and let the inner media box use `flex-1` so left + right align to **`0px` drift** across every mode (`3D Stack` ↔ `Explode All`) and every product.
- **Consistent single-line card captions**: Never slice variable-length prose (`summary.split("—")[0]`); bind structured short fields (`${product.leadTime} · ${product.edition}`) with `truncate` so card heights never jump between products.
- **Data-driven responsive grids**: Update grid column counts when product count changes (`grid-cols-2` on mobile drawer, `grid-cols-2 sm:grid-cols-4` on inquiry modal selector for 4 pieces).
- **Text clearance around animated media**:
  - Wide horizontal subjects (watch explosion) → compact horizontal **bottom-left bar** keeping the whole animation clear.
  - Tall vertical subjects (ring/pendant) → tighter **`right-mid`** (`max-w-[min(320px,84vw)]`, `lg:right-24`) clear of both the centerpiece and right-rail chapter dots.

---

## 5. Critical CSS, Motion & Accessibility Gotchas

- **`overflow-x: clip`, NEVER `overflow-x: hidden`** on `html`/`body` — `hidden` breaks `position: sticky` on the scroll stage.
- **Never apply `overflow-hidden` directly on a `preserve-3d` parent** whose children use `translateZ(...)` — move clipped grids/orbs into a sibling `absolute inset-0 overflow-hidden` layer.
- **Never mix static `style={{ transform: "rotateX(...)" }}` with Motion `animate={{ rotate... }}`** — Motion overwrites `style.transform`. Separate static tilts onto a wrapper element.
- **Always use React `useId()`** inside reusable SVG components with `<linearGradient>` / `<radialGradient>` / `<clipPath>` IDs so duplicate instances never collide.
- **Honor `prefers-reduced-motion`**: Gate auto-spin initialization, cursor parallax, floating icon bob, scroll-scrubbed decorative motion, and lerp damping (`lerp = 1`) behind `useReducedMotion()` / `matchMedia`.
- **Keyboard & ARIA support**: `1–4` switch products, `Escape` closes drawers/modals, `role="tablist"` / `role="radiogroup"` / `aria-pressed` / `aria-checked` on interactive controls.

---

## 6. Verification Checklist Before Shipping

1. `npx.cmd tsc --noEmit` and `npm.cmd run build` exit `0`.
2. Preview the built `dist/` locally (and verify live CloudFront URL after deploy).
3. Test **every product** hero + exploded (`0.45`) + shorter viewport resize (e.g., `1280×620`) confirming navbar clearance and zero beat overlap.
4. Measure exact `top`/`bottom`/`height` alignment on paired columns (`Specs` both modes + `Materials & Craft`).
5. Confirm carousel card count (zero duplicates), active looping spin, stop-on-drag/click, and hover cross-fade.
6. Confirm network split (`1080p` on `<canvas>`, `720p` on small cards), **`0` console errors**, and **`0` failed network requests**.
7. Verify `HEAD` cache headers (`index.html` → `max-age=0, must-revalidate`; JS/CSS/WebP → `max-age=31536000, immutable`; `Miss` → `Hit from cloudfront`).
