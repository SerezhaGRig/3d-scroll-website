# Atelier — Interactive 3D Luxury Catalog

Production-grade interactive scroll-scrubbing luxury showcase built with **Vite 6**, **React 19**, **TypeScript**, **Tailwind CSS v4**, **Motion**, and **Embla Carousel**, featuring four procedural **Blender Cycles (5.2.2 LTS)** image sequences.

## Live Deployment

- **Production URL**: **https://d29eiu4pwcya08.cloudfront.net**
- **AWS Region**: `us-east-1`
- **S3 Bucket**: private
  - Block All Public Access enabled, `BucketOwnerEnforced`, direct S3 access returns `403`
- **CloudFront Origin Access Control (OAC)**: enabled
- **CloudFront Distribution**
  - Standard on-demand **pay-as-you-go** (`PriceClass_200`, HTTP/2 & HTTP/3, TLS 1.2+, `redirect-to-https`, `Compress: true`)
  - Managed **`CachingOptimized`** (`658327ea-f89d-4fab-a63d-7e88639e58f6`) + **`SecurityHeadersPolicy`** (`67f7725c-6f97-4210-82d7-5512b31e9d03`)
  - SPA fallback: `403` / `404` → `/index.html` (`200`)
  - Paid add-ons disabled: no WAF, no Origin Shield, no access/real-time logs, no Functions/Lambda@Edge, no S3 Versioning or Transfer Acceleration

## Showcase Pieces & Asset Split

The main scroll-driven `<canvas>` loads **`1920×1080` (1080p)** WebP frames for crisp full-screen rendering, while the `#specs` Specimen Vitrine and `#catalog` 3D Embla carousel cards load lighter **`1280×720` (720p)** frames for fast card previews.

| Piece | Brand | Canvas (`1080p`, `stageFramePrefix`) | Cards (`720p`, `framePrefix`) | `1080p` Size (120 frames) | `720p` Size (120 frames) |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Watch** | `CALIBER S-01` | `/sequences-1080p/watch/` | `/sequences/watch/` | `11.12 MB` | `6.44 MB` |
| **Ring** | `MAISON LUMIÈRE` | `/sequences-1080p/jewelry/` | `/sequences/jewelry/` | `11.07 MB` | `6.31 MB` |
| **Pendant** | `MAISON CÉLESTE` | `/sequences-1080p/pendant/` | `/sequences/pendant/` | `10.75 MB` | `6.10 MB` |
| **Perfume** | `NOIR D'OR` | `/sequences-1080p/perfume/` | `/sequences/perfume/` | `7.22 MB` | `4.25 MB` |

*(The `hoodie/` Blender experiment remains on disk and is intentionally excluded from the website.)*

## Key Features

- **Scroll-only high-DPI `<canvas>` stage** (`ScrollStage.tsx`) with `ResizeObserver`, `visualViewport` tracking, and a navbar-safe top inset + feather so products never clip beneath the floating header.
- **Equal-height 3D Specifications** (`SpecsSection.tsx`) with interactive `3D Stack` / `Explode All` toggle, live Specimen Vitrine (`Assembled` / `Exploded`), and clean typographic **Materials & Craft** breakdown.
- **Looping 3D Embla Carousel** (`CollectionCarousel3D.tsx`) displaying one card per product (4 unique slides), continuous auto-spin that pauses on drag/click, and hover cross-fade to the unfolded view.
- **Custom procedural SVG icons** (`LuxuryIcons.tsx`), harmonized warm champagne-gold nav/footer emblems, and per-product accent theming (including sapphire blue when viewing **Pendant**).
- **Keyboard shortcuts**: Keys **`1` – `4`** switch directly between `Watch`, `Ring`, `Pendant`, and `Perfume`.

## Project Structure

```text
├── src/
│   ├── App.tsx                       # App shell, hash routing, 1–4 hotkeys, theme vars
│   ├── data/products.ts              # Product metadata, beats, specs, materials, prefixes
│   ├── hooks/useImageSequence.ts     # Frame preloader (prefers stageFramePrefix)
│   └── components/                   # Navbar, ScrollStage, SpecsSection, CollectionCarousel3D,
│                                     # InteractiveBackgroundGrid, InquiryModal, Footer, LuxuryIcons
├── public/
│   ├── sequences/<id>/               # 1280×720 WebP sequences (small cards, 480 frames)
│   └── sequences-1080p/<id>/         # 1920×1080 WebP sequences (canvas stage, 480 frames)
├── blender/                          # Watch scene scripts (build_watch.py → mechanical_watch.blend)
├── jewelry/blender/                  # Ring scene scripts (build_jewelry.py → luxury_jewelry.blend)
├── pendant/blender/                  # Sapphire pear pendant scene scripts
├── perfume/blender/                  # Perfume flacon scene scripts
├── index.html                        # Fonts & page metadata
├── package.json
└── vite.config.ts
```

## Local Development

```powershell
npm.cmd install
npm.cmd run dev
```

Build and preview production output locally:

```powershell
npm.cmd run build
npm.cmd run preview -- --port 4173 --strictPort
```

*(On Windows PowerShell 5.1, use `npm.cmd` if script execution policy blocks `npm.ps1`.)*

## How to Redeploy to S3 & CloudFront

### Prerequisites

- AWS CLI v2 installed and authenticated (`aws sts get-caller-identity`)
- Access to your S3 bucket and CloudFront distribution
- Real values kept in `DEPLOY.local.md` (ignored by git), not in this README

### 1. Build Production Bundle

```powershell
npm.cmd run build
```

### 2. Upload `dist/` with Explicit `Content-Type` and `Cache-Control`

Uploading in separate passes ensures browsers revalidate `index.html` immediately on deploys while hashed assets and WebP image sequences cache immutably for one year at CloudFront edge locations:

```powershell
$bucket = "<your-s3-bucket>"

# HTML — always revalidate so users pick up new hashed bundles immediately
aws s3 cp "dist\index.html" "s3://$bucket/index.html" `
  --content-type "text/html; charset=utf-8" `
  --cache-control "public, max-age=0, must-revalidate"

# Hashed JS & CSS — immutable 1-year cache
aws s3 sync "dist\assets" "s3://$bucket/assets" `
  --exclude "*" --include "*.js" `
  --content-type "application/javascript; charset=utf-8" `
  --cache-control "public, max-age=31536000, immutable"

aws s3 sync "dist\assets" "s3://$bucket/assets" `
  --exclude "*" --include "*.css" `
  --content-type "text/css; charset=utf-8" `
  --cache-control "public, max-age=31536000, immutable"

# 720p & 1080p WebP sequences — immutable 1-year cache
aws s3 sync "dist\sequences" "s3://$bucket/sequences" `
  --content-type "image/webp" `
  --cache-control "public, max-age=31536000, immutable"

aws s3 sync "dist\sequences-1080p" "s3://$bucket/sequences-1080p" `
  --content-type "image/webp" `
  --cache-control "public, max-age=31536000, immutable"
```

*(If you only changed React/CSS code and did not modify any WebP frames, `aws s3 sync` skips unchanged image files automatically.)*

### 3. Invalidate CloudFront Cache

Invalidate `/index.html` (and `/` for the default root object) after code deploys:

```powershell
$distributionId = "<your-distribution-id>"

aws cloudfront create-invalidation `
  --distribution-id $distributionId `
  --paths "/" "/index.html"
```

*(If you replace existing WebP frames using the same filenames, also invalidate the affected folder, e.g. `"/sequences-1080p/watch/*"`.)*

### 4. Verify Live Caching Headers

Run two `HEAD` requests per asset and confirm `X-Cache` transitions from `Miss from cloudfront` to `Hit from cloudfront`:

```powershell
foreach ($path in @("/", "/assets/index-DhAOZe1F.js", "/sequences/watch/frame_0001.webp", "/sequences-1080p/watch/frame_0001.webp")) {
  for ($i = 1; $i -le 2; $i++) {
    $r = Invoke-WebRequest -Uri "https://d29eiu4pwcya08.cloudfront.net$path" -Method Head -UseBasicParsing
    Write-Output "$path [#$i] $($r.StatusCode) | $($r.Headers['Cache-Control']) | $($r.Headers['X-Cache'])"
  }
}
```

## Re-rendering Blender Sequences (Optional)

`.blend` files are not in the repository. Generate one first by running its build script, e.g. `blender.exe --background --python "blender\build_watch.py"`.

All four `render_sequence.py` scripts support `--mode=preview` / `--mode=sequence`, `--samples`, `--res`, `--quality`, and `--out=<dir>` using Blender Cycles `CUDA` + `OPENIMAGEDENOISE`:

```powershell
# Example: re-render Watch 1080p frames directly into public/sequences-1080p/watch/
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background `
  --python "blender\render_sequence.py" -- `
  --mode=sequence --samples=48 --res=1920x1080 --quality=90 --start=1 --end=120 `
  --out="public\sequences-1080p\watch"
```
