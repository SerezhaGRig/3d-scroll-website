# Lessons Learned — Building Luxury Scroll Animations with Blender & React

Reusable engineering, lighting, geometry, UI, and deployment lessons captured while building the **Atelier Interactive 3D Luxury Catalog** (Watch, Solitaire Ring, Sapphire Pear Pendant, and Perfume Flacon). Follow this guide on future scroll-animation projects to match established aesthetic and technical preferences on the first pass.

---

## 1. Established Aesthetic & UX Preferences

- **Scroll-only animation stage**: No Play/Pause buttons, speed toggles, bottom progress bars, frame counters, or restart buttons on the hero canvas. Keep only minimal chapter jump dots on the right rail and contextual CTAs inside story beats.
- **Pure `#000000` render backdrop**: Render scenes against a pitch-black camera background so the `<canvas>` uses `mix-blend-lighten`, seamlessly revealing subtle mouse-reactive background grids and ambient radial glows.
- **Split image resolution (`1080p` stage / `720p` cards)**:
  - Main full-viewport `<canvas>` loads **`1920×1080`** WebP frames (`stageFramePrefix`).
  - Small cards (3D carousel, Specs Vitrine) keep lighter **`1280×720`** WebP frames (`framePrefix`).
- **Editorial naming & UI cleanliness**:
  - Use **`Catalog`** (never `Archive`) and anchor `#catalog`.
  - Use bespoke **procedural SVG icons** (`src/components/LuxuryIcons.tsx`), avoiding generic icon packs where bespoke silhouettes fit better.
  - Keep **inactive navbar & footer icons** harmonized in warm champagne/rose gold (`#e6c68f`), while switching the **active pill, Atelier crest, CTA buttons, and page theme** to the product's signature accent (e.g., `#5b9bff` sapphire blue on Pendant).
  - Show **one unique card per piece** in the 3D Embla Coverflow carousel (hover cross-fades to the unfolded frame). Keep it auto-spinning smoothly (`~52 px/s`) and stop immediately on drag or click.
  - Present **Materials & Craft** in plain English (**Where It's Used** + **Finish & Purpose**) with clean typography and tiny color indicator dots—avoid cryptic technical jargon (`0.08 Ra`), arbitrary score rings (`Luster / Depth / Finishing`), or boxed color squares.
  - For allocation/inquiry actions, prefer minimalist luxury bag icon (`BoutiqueBagIcon`, never key or sparkle star). *(Consider `Acquire` or `Inquire` depending on whether checkout exists.)*

---

## 2. Blender 5.2.2 LTS & GPU Rendering Pipeline

- **Executable**: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`
- **Backend**: Always use Cycles **`CUDA` + `OPENIMAGEDENOISE`** (`NVIDIA GeForce RTX 4070 Laptop GPU`).
  - **Avoid `OPTIX`**: Hits `OPTIX_ERROR_INTERNAL_COMPILER_ERROR` PTX compiler failure with current driver + Blender 5.2.2.
- **Always preview before full renders**:
  1. Run `build_<product>.py` headlessly to save `<product>.blend`.
  2. Render **4–6 preview PNGs** covering closed hero, opening, peak exploded 3/4, opposite exploded 3/4, reassembling, and finale (`--frames=1,34,54,74,98,120`).
  3. Visually inspect **every preview PNG** for clipping, flat black metal faces, boxy reflections, framing tightness, and gem color before committing to 120 frames.
- **Use `--out=<dir>` on `render_sequence.py`**: Never overwrite `720p` frames when rendering `1080p`.
- **Proven presets & approximate RTX 4070 timings** (120 frames, `AgX - Medium High Contrast`, adaptive threshold `0.025`):

| Target | Resolution | Samples | WebP Quality | Avg Size / Frame | Typical Time (120 frames) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Small cards / fast draft | `1280×720` | `32–34` | `92` | `36–55 KB` (`4.3–6.4 MB`) | `~11–13 min` |
| Main scroll `<canvas>` | `1920×1080` | `48` | `90` | `62–95 KB` (`7.2–11.1 MB`) | `~22 min` *(~51 min for heavy volumes like Perfume)* |

- **Benchmark 1 keyframe (`frame_0054`) first** whenever introducing new shaders, dense booleans, or volumetrics.

---

## 3. Proven Materials & Studio Lighting Recipes

### Noble Gold & Platinum ("Watch-Grade" Lighting)
- **Never** wrap gold in a bright yellow/orange world dome or add `Coat Weight` (clearcoat) to gold—it makes metal look like waxy "liquid candy".
- Use a **dark neutral metal world** (`Color (0.018–0.028)`, `strength 0.62–0.65`) paired with **warm-vs-cool rectangular strip lights** (`spread ~60–68°`).
- Create metallic contrast by pairing **mirror-polished alloys** (`Roughness 0.056–0.078`) with **anisotropically brushed contrast alloys** (`Anisotropic 0.56–0.60`, `ShaderNodeTexWave` driving `Roughness` + subtle `Bump`).
- **Gold tones**:
  - 18k Champagne/Yellow Gold: `(0.89–0.90, 0.71–0.72, 0.41–0.42)`
  - 22k Brushed Gold: `(0.85, 0.61, 0.30)`
- **Platinum 950 tones**:
  - Mirror Platinum: `(0.91, 0.925, 0.96)`, `Roughness 0.056`
  - Satin Brushed Platinum: `(0.81, 0.835, 0.89)`, `Anisotropic 0.56`, `Roughness ~0.165`
- **Flat front-facing metal (`-Y`) fix**: Mirrors facing straight at the camera reflect the dark camera void and render pitch-black. Place **subtle off-axis front gradient reflection cards** (`visible_camera=False, visible_shadow=False, strength 0.42–0.56`) with a dark gap between them so flat bezels show champagne-to-bronze or silver-to-gunmetal gradients.

### Diamonds & Colored Gemstones
- **RGB-dispersive diamond shader**: Sum 3 `Glass BSDF` nodes (`R` IOR `2.398`, `G` `2.418`, `B` `2.452`, `Roughness 0.0`), mix `20–22%` crisp `Glossy BSDF` (`Roughness 0.002`), and route `Is Shadow Ray` → tinted `Transparent BSDF` so light floods cleanly through.
- **World sparkle dome for diamonds** *(critical)*: Route `MAX(Is Transmission Ray, Transmission Depth > 0)` to a high-contrast diagonal wave `ColorRamp` dome (`strength 2.55–2.75`), while routing metallic reflection rays to the dark metal world. This makes internal TIR diamond bounces blaze icy white + prism fire **without** washing out gold/platinum.
- **Colored corundum / emerald shaders**:
  - Use **true IOR** (`1.77` sapphire, `1.58` emerald), `Roughness 0.003–0.004`, **very low emission** (`0.014–0.018` max—higher creates milky haze), and rich **`VolumeAbsorption`** (`Density 3.0–3.45`) with `volume_bounces = 0` and shadow-ray transparency.
  - Keep **flat-faceted shading** (`smooth=False`) with tiny micro-bevel (`0.004–0.008`, 1 seg) for crisp scintillation.
  - **Avoid giant white area lights directly facing the table**: Move front fills off-axis into narrower strips so no rectangular white sticker reflects dead-center on a gemstone table.
  - **Rear gallery behind translucent gems**: Avoid heavy centered rings/circles right behind the table—they read as a bullseye through the stone. Use a tiny recessed culet eyelet or open-air struts.

### Perfume Glass & Volumetric Mist
- **Avoid low-value yellow/amber `VolumeScatter` + `Emission` over black**: Under AgX it renders muddy mustard/"poison". Use **sunlit pearl-ivory** `(0.98, 0.96, 0.94)` for luxury fragrance mist paired with pale champagne liquid (`VolumeAbsorption (0.96, 0.82, 0.56)`, `Density 0.85`).
- **Keep perfume silhouettes clean and architectural**: Avoid cheap floating prism stones or distracting circular halo rings. Keep spray heads compact and flush with the collar (avoid stretching stems/springs upward).

---

## 4. 3D Geometry & Zero-Clipping Choreography

- **Separate strictly along clean axes**: Primary separation along one axis (e.g., `Y`: gem → basket → halo → rear gallery, or watch `Z` stack), secondary hardware along clean perpendicular axes (e.g., `Z` bail/chain, `X` hinge pin or crown).
- **Prevent concentric clipping**: When an inner sleeve slides free of an outer ring/band, lock its vertical/radial axis and keyframe timing (`lead`) strictly to the outer ring and size its outer radius strictly inside the outer ring's inner bore.
- **Real holes in solid machined cases**: Drill with `BOOLEAN` (`DIFFERENCE`, `solver="EXACT"`), apply the modifier, **then** re-add `Bevel` + `EdgeSplit` and insert a hollow sleeve + dark inner gasket ring so openings read vividly in exploded 3/4 views.
- **Jewelry proportions & settings**:
  - **Avoid bulky flat slabs** for halos—slim twin open-wire rails with shared-prong beads look far more haute joaillerie than thick extruded frames.
  - **Arc-length resample** pavé stones around asymmetric curves (like pear drops) and apply a **`half_offset`** so stones flank the top eyelet symmetrically instead of colliding with it.
  - **Continuous curved snake chains** (`create_curved_tube` with subtle wave bump shader) sweep seamlessly through V-bails without serrated steps or center gaps.
- **Camera & framing**:
  - `65–68mm` lens prevents wide-angle distortion.
  - Leave generous headroom and bottom margin on **both** hero (`frame 1`) and peak exploded (`frame 54 / 74`) so the navbar inset and bottom story beats never crowd the object.
- **Keyframes (`1 → 120`, 30 fps)**:
  - `1–15`: Poised hero 3/4 angle
  - `16–52`: Smooth Bezier coaxial explosion (`lead` `-2..+1` for subtle staggered elegance)
  - `54` & `74`: Opposing side-3/4 camera/root rotations showing interior mechanics and rear galleries
  - `88–120`: Precision reassembly into mirrored hero finale

---

## 5. Frontend `<canvas>`, Motion & Layout Gotchas

- **`overflow-x: clip` (never `overflow-x: hidden`)** on `html`/`body`—`hidden` breaks `position: sticky` on the scroll track.
- **Never put `overflow-hidden` on a `preserve-3d` parent** whose children use `translateZ(...)`—it flattens 3D depth. Place clipped backgrounds/glows on a sibling `absolute inset-0 overflow-hidden` layer.
- **Never combine static `style={{ transform: "rotateX(...)" }}` with Motion `animate={{ rotateZ: ... }}`**—Motion overwrites `style.transform`. Wrap static tilts on a parent element.
- **Keep `<canvas>` synced & strictly below the floating navbar** (`ScrollStage.tsx`):
  - Use `h-[100dvh]` and let CSS (`h-full w-full`) size the element without inline `style.width`/`height`.
  - Track container dimensions via `ResizeObserver` + `window.visualViewport` resize + drift check inside the RAF loop so zoom/split-pane resizes never leave an oversized canvas.
  - Compute `navSafeTop = min(98, max(82, round(vh * 0.115)))` and fit the 16:9 image inside `availH = vh - navSafeTop - stagePadBottom`.
  - Paint a `26px` black gradient feather directly below `navSafeTop` (`#000000` is transparent under `mix-blend-lighten`) so pendant chains dissolve smoothly beneath the navbar pill.
- **Story beat collision avoidance**:
  - Wide horizontal explosions (like the Watch) should place exploded-stage copy in a **compact horizontal bottom-left bar** (`VIEW SPECS →` inline) so nothing overlaps bezels, chapter rings, or lugs.
  - Tall vertical pieces (Ring/Pendant) need `right-mid` capped cleanly (`max-w-[320px]`, `lg:right-24`) clear of both halo stones and the right-rail chapter dots.
- **Equal-height Specifications layout**:
  - Lock both desktop columns to the same explicit height (`lg:h-[468px]`), use `flex-1` on the Vitrine image container, and use consistent single-line captions (`leadTime · edition`) so `3D Stack`, `Explode All`, and all products share `0px` vertical drift.
- **Unique SVG `<defs>` IDs**: Always use React `useId()` inside reusable SVG components that render gradients or clip paths more than once simultaneously.
- **Windows PowerShell 5.1**: Always invoke `npm.cmd` (avoids `npm.ps1` execution policy blocks) and chain commands with `;` + `if ($LASTEXITCODE -eq 0)` (no `&&` / `||`).

---

## 6. AWS S3 & CloudFront Deployment Checklist

- **Always create dedicated resources per project** (never modify unrelated buckets or distributions).
- **Private S3 + OAC** (never legacy public S3 website hosting):
  - Block All Public Access (`true` × 4) + `BucketOwnerEnforced`.
  - Least-privilege bucket policy allowing `s3:GetObject` strictly for `cloudfront.amazonaws.com` with `AWS:SourceArn` equal to the distribution ARN.
- **Separate upload passes for exact MIME + `Cache-Control`**:
  - `index.html` → `text/html; charset=utf-8` | `public, max-age=0, must-revalidate`
  - `dist/assets/*.js` → `application/javascript; charset=utf-8` | `public, max-age=31536000, immutable`
  - `dist/assets/*.css` → `text/css; charset=utf-8` | `public, max-age=31536000, immutable`
  - `dist/sequences/**` & `dist/sequences-1080p/**` → `image/webp` | `public, max-age=31536000, immutable`
- **CloudFront settings** (pay-as-you-go):
  - Managed **`CachingOptimized`** (`658327ea-f89d-4fab-a63d-7e88639e58f6`), `Compress: true`, **`SecurityHeadersPolicy`** (`67f7725c-6f97-4210-82d7-5512b31e9d03`), `http2and3`, `redirect-to-https`, `403`/`404` → `/index.html` (`200`).
  - Keep paid extras OFF unless needed (`WebACLId: ""`, `OriginShield: false`, `Logging: false`, no Functions/Lambda@Edge).
- **Verify after every deploy**: Confirm `HEAD` returns `Miss from cloudfront` → **`Hit from cloudfront`** on second request, direct S3 returns `403`, and the live HTTPS site shows `0` console errors and `0` failed requests.

---

## 7. Quick Checklist for Building the Next Piece

1. Confirm silhouette, metal/gemstone palette, and chain/mount style **before** scripting Blender.
2. Author `<name>/blender/build_<name>.py` using Watch-grade lighting, dark metal world, and transmission-depth sparkle dome.
3. Author `<name>/blender/render_sequence.py` with `--mode`, `--samples`, `--res`, `--quality`, and `--out=<dir>` on `CUDA` + `OPENIMAGEDENOISE`.
4. Build `.blend` and inspect 6 preview PNGs (`1, 34, 54, 74, 98, 120`) — fix clipping, flat black metal, milky gems, or tight framing before full render.
5. Render `120` frames at `1280×720` (`samples=32, quality=92`) → `public/sequences/<id>/` (small cards).
6. Benchmark 1 frame at `1920×1080` (`samples=48, quality=90`), then render `120` frames → `public/sequences-1080p/<id>/` (main canvas).
7. Add procedural nav emblem + spec icons (`LuxuryIcons.tsx`), product entry with exact `sizeMB` & plain-English materials (`products.ts`), single unique slide (`CollectionCarousel3D.tsx`), hotkey (`App.tsx`), and copy/grids (`Navbar.tsx`, `InquiryModal.tsx`, `Footer.tsx`).
8. Keep inactive nav/footer icons harmonized in warm gold; let the active page shift accent colors.
9. Run `npm.cmd run build` and verify live: hero, exploded `0.45`, navbar clearance, `#specs` symmetry, `#catalog` carousel, `1080p` vs `720p` network split, `0` console errors, `0` failed requests.
10. Upload `dist/` to S3 with caching headers, invalidate `/` and `/index.html`, and verify `X-Cache: Hit from cloudfront`.
