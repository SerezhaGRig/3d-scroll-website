# Lessons Learned — Smooth Scroll-Driven Image Sequence Architecture (Desktop & Mobile)

Companion guide to [BLENDER_SCROLL_LESSONS.md](./BLENDER_SCROLL_LESSONS.md) and [WEBSITE_BUILDING_LESSONS.md](./WEBSITE_BUILDING_LESSONS.md). Captures every real-world performance, smoothness, quality, and mobile-touch finding verified on **desktop Chrome + iPhone 14 Pro Chrome** so future scroll-sequence websites start with the winning architecture on day one.

---

## 1. The Winning Final Architecture

| Area | Desktop (`pointer: fine`) | Mobile / Touch (`hover: none && pointer: coarse`) |
| :--- | :--- | :--- |
| **Scroll engine** | **`GSAP` + `ScrollTrigger` + `@gsap/react`** (`scrub: 0.12`, `fastScrollEnd: true`, `ignoreMobileResize: true`) | **Custom touch `1:1` drag** (`touchstart` / `touchmove` `{ passive: false }` / `touchend`) + **`gsap.to` short momentum coast** (`power2.out`) |
| **Scroll pacing** | **`12px / frame`** (`calc(100dvh + (N - 1) * 12px)`, `1428px` for `120` frames) | **`8px / frame`** (`952px` total drag arc across all `120` frames) |
| **Release momentum** | Browser wheel + `scrub: 0.5` | `vel * 0.34` px (`clamp(vel, -2800, 2800)`, trigger `|vel| >= 130`), duration **`0.75–1.05s`** (`power2.out`) — **~`2×` shorter than native iOS inertia** |
| **Stage height** | `100dvh` sticky container | **`100svh`** locked container (ignores height-only shifts from collapsing mobile toolbars) |
| **Canvas mode** | **Opaque `<canvas>` (`alpha: false`, NO `mix-blend-lighten`)** over pure `#000000` | Same opaque `<canvas>` (`alpha: false`) |
| **Frame count** | `120` frames | **All `120` frames** (keeps full motion density) |
| **Asset tier** | Full **`1080p` WebP `q=90`** (`7.22–11.12 MB`) | Full **`720p` WebP `q=90`** (`4.25–6.44 MB`; optional `q=72` drops to `1.97–3.14 MB`) |
| **Decoding & cache** | **`fetch()` → `blob()` → `createImageBitmap()`** (fallback to `HTMLImageElement`), LRU max **`1` active product**, explicit `.close()` + `AbortController` | **`HTMLImageElement` + `img.decode()`** (safer against iOS VRAM limits), LRU max **`1` active product** |
| **Loading UX** | **Instant `frame_0001` reveal** — NO blocking `LoadingOverlay` | Same instant `frame_0001` reveal |
| **Background preloading** | Active piece only (lazy thumbnails for cards/vitrine) | Active piece only (lazy thumbnails for cards/vitrine) |
| **Chapter indicators** | Labeled right-edge rail (`lg:flex`) | Hidden (clean minimalist frame) |

---

## 2. What Did NOT Work (Avoid These Dead Ends)

1. **Sub-frame alpha cross-fading (`frameA` + `frameB` with `globalAlpha`)**
   - Caused **~`20–40×` more GPU canvas draw work**, double-edges/ghosting on metallic watch gears and sapphire facets while moving, and a visible snap when settling back to one sharp frame.
   - **Rule**: Always draw **1 single opaque frame** (`globalAlpha = 1`), strictly when the integer frame index changes (`best !== lastDrawnIdxRef.current`).

2. **`Lenis` wheel smoothing on long tracks (`540vh`, `lerp: 0.085`)**
   - One `100px` mouse-wheel click over `440vh` (`3520px`) only crossed `~3.4` frames. Stretching that click over `~0.6–0.7s` played those `3.4` frames at **`~5–6 FPS` slow-motion stepping**, making the animation look *worse*.
   - **Rule**: Use `GSAP ScrollTrigger` (`scrub: 0.5`) with tight **`15px/frame`** density instead of stacking `Lenis` on top of a canvas lerp (never double-smooth).

3. **Full-screen `mix-blend-lighten` `<canvas>` over animated masked backgrounds**
   - Blending a `1920×1080` DPR canvas every frame over 5 spring-driven cursor-masked `InteractiveBackgroundGrid` layers under a `backdrop-blur-2xl` navbar hurts GPU compositing.
   - **Rule**: Keep the hero `<canvas>` **opaque (`alpha: false`, `bg-black`)**; reserve interactive grids/masks for translucent sections below the stage (`#specs`, `#catalog`, `<footer>`).

4. **Calling `getBoundingClientRect()` or `createLinearGradient()` inside a 60fps loop**
   - Forced 60 synchronous layout reflows/sec and per-frame gradient allocations.
   - **Rule**: Cache `CanvasGradient` by `(navSafeTop, fadeH)` and only recreate on resize.

5. **Firing all `120` image downloads at once + calling `setState()` per frame**
   - Flooded bandwidth, delayed `frame_0001`, and triggered `120` full React re-renders during load.
   - **Rule**: Priority queue (**`0` → stride `10` → stride `5` → evens → odds**), bounded concurrency (**`6` mobile / `8` desktop**), throttled `emit()` (`100ms`, immediate on frame `0`), and `computeBeatSig()` so React does **0 re-renders** across steady story beats.

6. **Mutated array refs in React `useEffect` dependencies (silent blank hero bug)**
   - Without `LoadingOverlay`, passing mutated `images`/`loaded` arrays into `useEffect(..., [images, loaded])` never triggered repaint when `frame_0001` finished loading — leaving the canvas black until the first scroll event.
   - **Rule**: Pass a primitive **`loadedVersion={sequence.progress}`** prop so `frame_0001` paints immediately on decode.

7. **Mobile `100dvh` toolbar zoom jump & iOS `2s` momentum coast tail**
   - When iPhone Chrome's top/bottom toolbar collapses mid-swipe, `100dvh` grows `~60–110px`, firing `ResizeObserver` and recomputing `drawW`/`drawH` bigger — literally zooming the piece in/out after lifting your finger.
   - Even with `scrub: true`, iOS native inertia decelerates slowly for `~1.5–2s` (`200 → 40 → 8 → 2 px`), causing `2–5 FPS` stepping that looks like freezing.
   - **Rule**: Lock mobile sticky height to **`100svh`**, ignore height-only `resize()` changes on touch devices (only resize on width/orientation change), intercept vertical mid-stage touch drags (`{ passive: false }`) for `1:1` control + short **`0.75–1.05s` `power2.out`** coast, and preserve escape hatches (native pull-to-refresh at `frame <= 0`, native scroll into `#specs` at `frame >= max`).

8. **Swipe-to-Beat chapter snapping on mobile**
   - Looked silky at `60fps`, **but** users missed the tactile feeling of free scrolling (`0.48–0.86s` felt too fast; `1.1–1.85s` felt scripted rather than direct control).
   - **Rule**: Prefer **free `1:1` drag + tuned short momentum (`0.75–1.05s`, `power2.out`, `vel * 0.34`)** over locked chapter snapping.

9. **Running offscreen loops & cursor layers on touch phones**
   - **Rule**: Gate `CollectionCarousel3D` auto-spin with `IntersectionObserver` (`rootMargin: "120px"`), skip card `blur()` on touch-only devices, and render a static architectural grid in `InteractiveBackgroundGrid` on touch-only / reduced-motion devices.

10. **Abrupt `0.22–0.34s` `power3.out` brake on mobile**
    - Felt heavy/sticky when lifting the thumb. Loosening to **`0.75–1.05s` `power2.out` (`vel * 0.34`)** kept drag crisp without iOS's `2s` slow crawl.

---

## 3. Image Quality, Resolution & Format Findings

### Why Keep `720p` on Mobile (Don't Drop to `480p`)
Even though the product fills the upper half of portrait mobile (`393×720`, `2×` DPR canvas = `786px` wide), zoomed `16:9` frames actually draw **larger than `480p` (`854×480`)**:

| Piece | Canvas draw size (`2×` DPR) | vs `480p` (`854×480`) | vs `720p` (`1280×720`) |
| :--- | :---: | :---: | :---: |
| **Watch (`1.12×`)** | `880 × 496 px` | Upscaled `1.03×` | Crisp (`1.45×` headroom) |
| **Perfume (`1.36×`)** | `1069 × 601 px` | **Upscaled `1.25×`** | Crisp (`1.20×` headroom) |
| **Ring (`1.38×`)** | `1085 × 610 px` | **Upscaled `1.27×`** | Crisp (`1.18×` headroom) |
| **Pendant (`1.44×`)** | `1132 × 636 px` | **Upscaled `1.33×`** | Crisp (`1.13×` headroom) |

### Actual Mobile `720p` Savings (`q=90` → `q=72` moving, `frame_0001` kept at `q=86`)

| Piece (`120` frames) | Original `720p` (`q=90`) | Mobile `sequences-fast/` (`q=72`, hero `q=86`) | Avg / frame | Reduction |
| :--- | :---: | :---: | :---: | :---: |
| **Watch** | `6.44 MB` | **`3.14 MB`** | `26.8 KB` | `-51.3%` |
| **Ring** | `6.31 MB` | **`3.14 MB`** | `26.8 KB` | `-50.2%` |
| **Pendant** | `6.10 MB` | **`3.08 MB`** | `26.3 KB` | `-49.4%` |
| **Perfume** | `4.25 MB` | **`1.97 MB`** | `16.8 KB` | `-53.6%` |

*(If paused mid-scroll frames ever look slightly soft on Retina screens, bump moving frames from `q=72` → `q=80`.)*

### Desktop `1080p` Format Benchmark (Watch `5`-frame sample, `q=90` WebP kept in prod)
- **`WebP q=90`**: `101.1 KB` avg (`~11.85 MB`/120f), Pillow decode `54.7 ms` — kept on desktop because PC preloads into `ImageBitmap` on start and zero quality drop matters most.
- **`AVIF q=70`**: `60.3 KB` avg (`~7.06 MB`, **`-40%`**), decode `46.9 ms`, `PSNR 44.29 dB` — indistinguishable even in zoomed brass-gear crops, clean black corners on Perfume (`(0,0,0)`). Viable future download optimization for PC if needed (remember `--content-type "image/avif"` on S3!).
- **Reminder**: Neither WebP nor AVIF saves decoded RAM — VRAM is always `width × height × 4` (`~995 MB` for `120 × 1080p`, `~442 MB` for `120 × 720p`).

---

## 4. Reusable Implementation Numbers (`ScrollStage.tsx` + `useImageSequence.ts`)

```ts
// Desktop (mouse / trackpad)
pxPerFrame = 12;                     // calc(100dvh + (totalFrames - 1) * 12px)
scrub = 0.12;                        // GSAP ScrollTrigger tight stop (no trailing creep), fastScrollEnd: true
concurrency = 8;                     // fetch -> blob -> createImageBitmap, LRU max = 1 (.close())

// Mobile (hover: none && pointer: coarse)
stageHeight = "100svh";              // locked height, ignore height-only resize events
totalDragPx = (totalFrames - 1) * 8; // 8px/frame free 1:1 thumb drag (952px for 120f)
throwPx = clamp(vel, -2800, 2800) * 0.34;
throwDuration = clamp(0.65 + Math.abs(throwPx) / 2400, 0.75, 1.05);
throwEase = "power2.out";
concurrency = 6;                     // HTMLImageElement + img.decode(), LRU max = 1
```

- **Priority load order**: `[0]` → stride `10` (`10, 20, ..., 110, 119`) → stride `5` → evens → odds.
- **Mobile escape hatches**:
  - `frame <= 0.05 && stepDy < 0` → return without `preventDefault()` (native pull-to-refresh).
  - `frame >= maxFrame - 0.05 && stepDy > 0` → return without `preventDefault()` (native scroll into `#specs`).
  - `startScrollY > 4` → return without `preventDefault()` (normal scrolling below `#stage`).
