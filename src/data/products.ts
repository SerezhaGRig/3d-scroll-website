import type { MaterialIconId, SpecIconId } from "../components/LuxuryIcons";

export type ProductId = "watch" | "jewelry" | "pendant" | "perfume";

export interface StoryBeat {
  id: string;
  label: string;
  eyebrow: string;
  title: string;
  body: string;
  start: number;
  end: number;
  fade: number;
  jumpProgress: number;
  align: "bottom-left" | "top-left" | "top-center" | "right-mid" | "bottom-right";
  ctaLabel?: string;
  ctaAction?: "exploded" | "specs" | "inquire" | "next" | "collection";
}

export interface MaterialSwatch {
  icon: MaterialIconId;
  name: string;
  finish: string;
  usedOn: string;
  detail: string;
  color: string;
  border?: string;
}

export interface SpecMetric {
  icon: SpecIconId;
  label: string;
  value: string;
  detail: string;
}

export interface ProductShowcase {
  id: ProductId;
  shortLabel: string;
  brand: string;
  edition: string;
  category: string;
  tagline: string;
  summary: string;
  priceLabel: string;
  leadTime: string;
  totalFrames: number;
  framePrefix: string;
  mobileFramePrefix?: string;
  stageFramePrefix?: string;
  heroFrame: number;
  previewExplodedFrame: number;
  explodedProgress: number;
  accent: string;
  accentSoft: string;
  accentGlow: string;
  accentSecondary: string;
  sizeMB: string;
  blendPath: string;
  scriptPath: string;
  beats: StoryBeat[];
  specs: SpecMetric[];
  swatches: MaterialSwatch[];
}

export const PRODUCTS: ProductShowcase[] = [
  {
    id: "watch",
    shortLabel: "Watch",
    brand: "CALIBER S-01",
    edition: "Openworked Automatic",
    category: "Haute Horlogerie",
    tagline: "Time, unfolded.",
    summary:
      "Thirteen precision-machined assemblies separated along a single axis—domed sapphire, 18k rose gold bezel, meshed brass train, blued spiral hairspring, and Côtes de Genève bridges.",
    priceLabel: "$48,500",
    leadTime: "Made to order · 14 weeks",
    totalFrames: 120,
    framePrefix: "/sequences/watch/frame_",
    stageFramePrefix: "/sequences-1080p/watch/frame_",
    heroFrame: 1,
    previewExplodedFrame: 54,
    explodedProgress: 0.45,
    accent: "#e2a47e",
    accentSoft: "rgba(226, 164, 126, 0.16)",
    accentGlow: "rgba(226, 164, 126, 0.15)",
    accentSecondary: "#5a84f0",
    sizeMB: "6.44 MB",
    blendPath: "blender/mechanical_watch.blend",
    scriptPath: "blender/build_watch.py",
    beats: [
      {
        id: "hero",
        label: "Overview",
        eyebrow: "HAUTE HORLOGERIE · CALIBER S-01",
        title: "Time, unfolded.",
        body: "Scroll gently to separate thirteen precision assemblies in real time, revealing the openworked caliber within.",
        start: 0.0,
        end: 0.15,
        fade: 0.04,
        jumpProgress: 0.0,
        align: "bottom-left",
        ctaLabel: "Jump to Exploded",
        ctaAction: "exploded",
      },
      {
        id: "arch",
        label: "Case",
        eyebrow: "01 · ARCHITECTURE",
        title: "Sapphire to steel.",
        body: "Domed anti-reflective sapphire, stepped 18k rose-gold bezel, faceted Dauphine hands, and a deep obsidian chapter ring lift clear.",
        start: 0.19,
        end: 0.39,
        fade: 0.05,
        jumpProgress: 0.28,
        align: "top-left",
      },
      {
        id: "train",
        label: "Caliber",
        eyebrow: "02 · GEAR TRAIN & ESCAPEMENT",
        title: "Meshed with intent.",
        body: "Interlocking brass wheels, a club-tooth escape wheel, glowing ruby chatons, and a heat-blued spiral hairspring rotating in exact ratios.",
        start: 0.4,
        end: 0.62,
        fade: 0.04,
        jumpProgress: 0.45,
        align: "bottom-left",
        ctaLabel: "View Specs",
        ctaAction: "specs",
      },
      {
        id: "back",
        label: "Bridges",
        eyebrow: "03 · EXHIBITION CASEBACK",
        title: "Finished on every side.",
        body: "Rhodium bridges dressed in Côtes de Genève stripes, blued slotted screws, and a skeletonized rose-gold oscillating rotor.",
        start: 0.65,
        end: 0.82,
        fade: 0.05,
        jumpProgress: 0.72,
        align: "bottom-left",
      },
      {
        id: "finale",
        label: "Finale",
        eyebrow: "04 · REASSEMBLY",
        title: "Precision, restored.",
        body: "All thirteen layers lock back into alignment. Reserve a private client viewing or continue to the golden solitaire ring.",
        start: 0.87,
        end: 1.0,
        fade: 0.045,
        jumpProgress: 1.0,
        align: "bottom-right",
        ctaLabel: "Next Piece",
        ctaAction: "next",
      },
    ],
    specs: [
      { icon: "gear", label: "Assemblies", value: "13 Layers", detail: "Openworked hand-finished architecture" },
      { icon: "caliper", label: "Case Diameter", value: "40.0 mm", detail: "Sculpted lugs & twin crown guards" },
      { icon: "sapphire", label: "Crystal", value: "Domed Sapphire", detail: "Dual-side anti-reflective treatment" },
      { icon: "rotor", label: "Power Reserve", value: "72 Hours", detail: "Automatic skeleton rose-gold rotor" },
    ],
    swatches: [
      {
        icon: "rose-gold",
        name: "18k Rose Gold",
        finish: "Bezel, rotor & crown",
        usedOn: "Stepped bezel, fluted winding crown & skeleton oscillating rotor",
        detail: "Warm copper-toned gold with mirror-beveled edges contrasting softly against the cool steel case.",
        color: "#d8986e",
      },
      {
        icon: "titanium",
        name: "Satin Titanium",
        finish: "Case & sculpted lugs",
        usedOn: "Drilled middle case, lugs, twin crown guards & exhibition ring",
        detail: "Lightweight brushed metal finished in fine linear grain so highlights sweep smoothly around the wrist.",
        color: "#9ba2ab",
      },
      {
        icon: "rhodium",
        name: "Dark Rhodium",
        finish: "Dial & mainplate",
        usedOn: "Chapter ring, skeleton mainplate & recessed sub-dial bridges",
        detail: "Deep anthracite plating that frames the warm brass gear train and keeps the dial crisp and readable.",
        color: "#2d323b",
        border: "#4d5563",
      },
      {
        icon: "blued-steel",
        name: "Heat-Blued Steel",
        finish: "Screws & hairspring",
        usedOn: "Movement screws, chapter ticks & spiral balance hairspring",
        detail: "Cobalt-blue steel tempered for corrosion resistance and unmistakable traditional watchmaking contrast.",
        color: "#2054db",
      },
      {
        icon: "ruby",
        name: "Synthetic Ruby",
        finish: "Pivot bearings",
        usedOn: "Center gear train, escapement & bridge jewel settings",
        detail: "Low-friction translucent corundum bearings protecting moving steel pivots inside the caliber.",
        color: "#c91542",
      },
    ],
  },
  {
    id: "jewelry",
    shortLabel: "Ring",
    brand: "MAISON LUMIÈRE",
    edition: "18k & 22k Gold Solitaire Halo",
    category: "Haute Joaillerie",
    tagline: "Light, suspended.",
    summary:
      "A mathematically exact 58-facet Tolkowsky round brilliant floating free of its six-claw 18k gold tulip crown, sixteen blooming pavé halo diamonds, and burnished 22k filigree gallery.",
    priceLabel: "$32,800",
    leadTime: "Atelier crafted · 8 weeks",
    totalFrames: 120,
    framePrefix: "/sequences/jewelry/frame_",
    stageFramePrefix: "/sequences-1080p/jewelry/frame_",
    heroFrame: 1,
    previewExplodedFrame: 54,
    explodedProgress: 0.45,
    accent: "#eac16b",
    accentSoft: "rgba(234, 193, 107, 0.16)",
    accentGlow: "rgba(234, 193, 107, 0.14)",
    accentSecondary: "#f8e5b8",
    sizeMB: "6.31 MB",
    blendPath: "jewelry/blender/luxury_jewelry.blend",
    scriptPath: "jewelry/blender/build_jewelry.py",
    beats: [
      {
        id: "hero",
        label: "Overview",
        eyebrow: "HAUTE JOAILLERIE · 18K & 22K GOLD",
        title: "Light, suspended.",
        body: "Scroll to lift the centerpiece solitaire, blossom sixteen halo stones outward, and reveal the two-tone 18k & 22k gold gallery.",
        start: 0.0,
        end: 0.15,
        fade: 0.04,
        jumpProgress: 0.0,
        align: "bottom-left",
        ctaLabel: "Bloom the Halo",
        ctaAction: "exploded",
      },
      {
        id: "setting",
        label: "Crown",
        eyebrow: "01 · THE SETTING",
        title: "Six sculpted claws.",
        body: "A 58-facet Tolkowsky round brilliant lifts clear of its 18k yellow-gold tulip crown as the halo expands into warm studio light.",
        start: 0.19,
        end: 0.39,
        fade: 0.05,
        jumpProgress: 0.28,
        align: "top-left",
      },
      {
        id: "gold",
        label: "Gallery",
        eyebrow: "02 · LAYERED GOLDWORK",
        title: "18k & 22k yellow gold.",
        body: "Tapered cathedral shoulders, twelve graduated shoulder pavé stones, and a concealed burnished gold filigree gallery with twin secret rubies.",
        start: 0.4,
        end: 0.62,
        fade: 0.04,
        jumpProgress: 0.45,
        align: "right-mid",
        ctaLabel: "View Specs",
        ctaAction: "specs",
      },
      {
        id: "fire",
        label: "Fire",
        eyebrow: "03 · DISPERSION",
        title: "Fire inside geometry.",
        body: "RGB-dispersive refraction splits warm studio reflections across every pavilion facet, anchored by the sliding 22k comfort sleeve.",
        start: 0.65,
        end: 0.82,
        fade: 0.05,
        jumpProgress: 0.62,
        align: "bottom-left",
      },
      {
        id: "finale",
        label: "Finale",
        eyebrow: "04 · FINALE",
        title: "One silent embrace.",
        body: "Every diamond and gold curve locks back together. Inquire for bespoke sizing or continue to the Royal Ceylon sapphire pendant.",
        start: 0.87,
        end: 1.0,
        fade: 0.045,
        jumpProgress: 1.0,
        align: "bottom-right",
        ctaLabel: "Next Piece",
        ctaAction: "next",
      },
    ],
    specs: [
      { icon: "facets", label: "Center Stone", value: "58 Facets", detail: "Exact Tolkowsky brilliant cut" },
      { icon: "halo", label: "Accent Stones", value: "30 Gems", detail: "16 halo · 12 pavé · 2 secret rubies" },
      { icon: "alloys", label: "Alloys", value: "18k & 22k", detail: "Mirror yellow gold + burnished core" },
      { icon: "prongs", label: "Setting", value: "6-Prong Tulip", detail: "Hand-sculpted cathedral gallery" },
    ],
    swatches: [
      {
        icon: "yellow-gold",
        name: "18k Yellow Gold",
        finish: "Band & six claws",
        usedOn: "Outer cathedral band, shoulders & six-prong tulip crown",
        detail: "Mirror-polished warm yellow gold sculpted to lift the centerpiece solitaire cleanly into the light.",
        color: "#f0c259",
      },
      {
        icon: "brushed-gold",
        name: "22k Burnished Gold",
        finish: "Inner comfort sleeve",
        usedOn: "Coaxial inner ring sleeve & concealed filigree under-gallery",
        detail: "Richer high-karat gold with fine brushed grain that slides free smoothly inside the outer shank.",
        color: "#d69236",
      },
      {
        icon: "diamond",
        name: "Colorless Diamond",
        finish: "Center & 28 accents",
        usedOn: "58-facet Tolkowsky solitaire, 16 halo stones & 12 shoulder pavé",
        detail: "Faceted to reflect icy white flashes alongside subtle prism fire across every viewing angle.",
        color: "#f4f1ea",
      },
      {
        icon: "ruby",
        name: "Hidden Ruby",
        finish: "Secret gallery stones",
        usedOn: "Twin flush-set accents tucked beneath the bridge gallery",
        detail: "A private signature detail reserved for the wearer, visible only from the profile and interior.",
        color: "#d4113b",
      },
    ],
  },
  {
    id: "pendant",
    shortLabel: "Pendant",
    brand: "MAISON CÉLESTE",
    edition: "Royal Ceylon Sapphire Pear-Drop",
    category: "Haute Joaillerie",
    tagline: "Sapphire, suspended.",
    summary:
      "A faceted Royal Ceylon pear-cut sapphire suspended inside an open-wire Platinum 950 halo with twenty-six graduated icy pavé diamonds, a V-tip five-claw basket, sculptural V-bail, and liquid-platinum snake chain.",
    priceLabel: "$54,000",
    leadTime: "Atelier crafted · 10 weeks",
    totalFrames: 120,
    framePrefix: "/sequences/pendant/frame_",
    stageFramePrefix: "/sequences-1080p/pendant/frame_",
    heroFrame: 1,
    previewExplodedFrame: 54,
    explodedProgress: 0.45,
    accent: "#5b9bff",
    accentSoft: "rgba(91, 155, 255, 0.16)",
    accentGlow: "rgba(91, 155, 255, 0.15)",
    accentSecondary: "#dfe6f2",
    sizeMB: "6.10 MB",
    blendPath: "pendant/blender/luxury_pendant.blend",
    scriptPath: "pendant/blender/build_pendant.py",
    beats: [
      {
        id: "hero",
        label: "Overview",
        eyebrow: "HAUTE JOAILLERIE · PLATINUM 950",
        title: "Sapphire, suspended.",
        body: "Scroll gently to free the pear-cut Ceylon sapphire, bloom twenty-six graduated diamonds outward, and reveal the open-wire platinum gallery.",
        start: 0.0,
        end: 0.15,
        fade: 0.04,
        jumpProgress: 0.0,
        align: "bottom-left",
        ctaLabel: "Unfold the Pendant",
        ctaAction: "exploded",
      },
      {
        id: "setting",
        label: "Sapphire",
        eyebrow: "01 · THE PEAR CUT",
        title: "Ceylon blue, unveiled.",
        body: "A high-IOR corundum teardrop glides free of its pointed V-tip chevron and four needle-fine Platinum 950 claws.",
        start: 0.19,
        end: 0.39,
        fade: 0.05,
        jumpProgress: 0.28,
        align: "top-left",
      },
      {
        id: "halo",
        label: "Pavé",
        eyebrow: "02 · OPEN-WIRE HALO",
        title: "Twenty-six graduated stones.",
        body: "Icy white pavé diamonds taper upward along twin mirror-platinum rails while the brushed rear collar separates cleanly behind.",
        start: 0.4,
        end: 0.62,
        fade: 0.04,
        jumpProgress: 0.45,
        align: "right-mid",
        ctaLabel: "View Specs",
        ctaAction: "specs",
      },
      {
        id: "bail",
        label: "V-Bail",
        eyebrow: "03 · V-BAIL & SNAKE CHAIN",
        title: "Platinum in fluid motion.",
        body: "A domed-cap micro hinge pin slides clear of the three-stone articulated V-bail beneath an unbroken liquid-platinum snake chain.",
        start: 0.65,
        end: 0.82,
        fade: 0.05,
        jumpProgress: 0.62,
        align: "bottom-left",
      },
      {
        id: "finale",
        label: "Finale",
        eyebrow: "04 · FINALE",
        title: "Suspended in light.",
        body: "Every pear facet, wire rail, and graduated diamond locks back into equilibrium. Reserve a viewing or continue to the chiaroscuro flacon.",
        start: 0.87,
        end: 1.0,
        fade: 0.045,
        jumpProgress: 1.0,
        align: "bottom-right",
        ctaLabel: "Next Piece",
        ctaAction: "next",
      },
    ],
    specs: [
      { icon: "pear", label: "Center Stone", value: "Ceylon Pear", detail: "Faceted 1.52:1 corundum drop" },
      { icon: "halo", label: "Pavé Halo", value: "29 Diamonds", detail: "26 graduated halo · 3 V-bail" },
      { icon: "alloys", label: "Metalwork", value: "Platinum 950", detail: "Mirror wires + brushed gallery" },
      { icon: "chain", label: "Articulation", value: "Snake Chain", detail: "Seamless liquid-platinum drape" },
    ],
    swatches: [
      {
        icon: "sapphire",
        name: "Ceylon Sapphire",
        finish: "Center pear stone",
        usedOn: "Faceted 1.52:1 teardrop centerpiece held in the V-tip basket",
        detail: "High-index royal blue corundum cut to glow deep midnight in shadow and vivid royal blue through thin edges.",
        color: "#1d5fe6",
      },
      {
        icon: "platinum",
        name: "Platinum 950",
        finish: "Halo, claws & chain",
        usedOn: "Twin open-wire halo rails, V-bail, 5 claws & seamless snake chain",
        detail: "Mirror-finished cool white platinum chosen for crisp strength so every setting remains ultra-slim.",
        color: "#dfe5ef",
      },
      {
        icon: "satin-platinum",
        name: "Satin Platinum",
        finish: "Rear gallery & pin",
        usedOn: "Openwork rear pear collar, culet eyelet & micro bail hinge pin",
        detail: "Softly brushed finish creating subtle metallic depth behind the mirror front wires when unfolded.",
        color: "#b6c0cf",
      },
      {
        icon: "diamond",
        name: "Colorless Diamond",
        finish: "26 halo & 3 bail",
        usedOn: "Graduated open-wire pear halo & three-stone articulated V-bail",
        detail: "Tapering from largest at the lower curve to delicate accent cuts flanking the top V-bail eyelet.",
        color: "#f4f6fa",
      },
    ],
  },
  {
    id: "perfume",
    shortLabel: "Perfume",
    brand: "NOIR D'OR",
    edition: "N° 04 · Eau de Parfum",
    category: "Haute Parfumerie",
    tagline: "Shadow & champagne.",
    summary:
      "Forty sculpted vertical leaded-crystal flutes illuminated by twin sweeping champagne strip lights as the piano-obsidian cap twists upward, revealing the flush 18k gold atomizer and a billowing veil of pure pearl-ivory fragrance mist.",
    priceLabel: "$420",
    leadTime: "In stock · 100 ml flacon",
    totalFrames: 120,
    framePrefix: "/sequences/perfume/frame_",
    stageFramePrefix: "/sequences-1080p/perfume/frame_",
    heroFrame: 1,
    previewExplodedFrame: 56,
    explodedProgress: 0.46,
    accent: "#e6c68f",
    accentSoft: "rgba(230, 198, 143, 0.16)",
    accentGlow: "rgba(230, 198, 143, 0.14)",
    accentSecondary: "#f6ecdc",
    sizeMB: "4.25 MB",
    blendPath: "perfume/blender/luxury_perfume.blend",
    scriptPath: "perfume/blender/build_perfume.py",
    beats: [
      {
        id: "hero",
        label: "Overview",
        eyebrow: "HAUTE PARFUMERIE · N° 04",
        title: "Shadow & champagne.",
        body: "Scroll slowly to turn the leaded-crystal flacon as twin luminous strip lights glide across forty architectural ribs.",
        start: 0.0,
        end: 0.15,
        fade: 0.04,
        jumpProgress: 0.0,
        align: "bottom-left",
        ctaLabel: "Lift the Cap",
        ctaAction: "exploded",
      },
      {
        id: "unveil",
        label: "Cap Lift",
        eyebrow: "01 · UNVEILING",
        title: "Piano obsidian.",
        body: "The fluted lacquered cap twists upward clear of the satin-gold collar, unveiling the flush mirror-gold atomizer and hot-foil NOIR D'OR plaque.",
        start: 0.19,
        end: 0.39,
        fade: 0.05,
        jumpProgress: 0.30,
        align: "top-left",
      },
      {
        id: "orbit",
        label: "Silk Mist",
        eyebrow: "02 · PEARL-IVORY VAPOR",
        title: "Scent in suspension.",
        body: "A sunlit veil of pure pearl-ivory fragrance mist and ninety-six ultra-fine dew droplets billows gracefully behind the floating obsidian cap.",
        start: 0.4,
        end: 0.62,
        fade: 0.04,
        jumpProgress: 0.46,
        align: "right-mid",
        ctaLabel: "View Specs",
        ctaAction: "specs",
      },
      {
        id: "refract",
        label: "Glass",
        eyebrow: "03 · REFRACTION",
        title: "Carved for light.",
        body: "Twin traveling strip lights ignite flute after flute across the thick leaded-crystal punt and pale volumetric champagne Eau de Parfum within.",
        start: 0.65,
        end: 0.82,
        fade: 0.05,
        jumpProgress: 0.68,
        align: "bottom-left",
      },
      {
        id: "finale",
        label: "Finale",
        eyebrow: "04 · FINALE",
        title: "Sealed in silence.",
        body: "The pearl-ivory vapor dissolves cleanly as the fluted cap locks back into alignment. Reserve your bottle or explore the full luxury catalog below.",
        start: 0.87,
        end: 1.0,
        fade: 0.045,
        jumpProgress: 1.0,
        align: "bottom-right",
        ctaLabel: "Browse Catalog",
        ctaAction: "collection",
      },
    ],
    specs: [
      { icon: "flutes", label: "Flacon", value: "40 Flutes", detail: "Leaded crystal punt & velvet plaque" },
      { icon: "droplet", label: "Mist Cloud", value: "96 Dew", detail: "Sunlit pearl-ivory volumetric vapor" },
      { icon: "seal", label: "Cap & Plaque", value: "Obsidian", detail: "Piano-lacquered cap & hot-foil gold" },
      { icon: "orbit", label: "Volume", value: "100 ml", detail: "Pale champagne Eau de Parfum" },
    ],
    swatches: [
      {
        icon: "champagne-liquid",
        name: "Pale Champagne",
        finish: "Eau de Parfum",
        usedOn: "Interior fragrance liquid seen through 40 vertical crystal ribs",
        detail: "Delicate golden-honey tint calibrated to catch warm internal refraction instead of dark amber heaviness.",
        color: "#ead2a6",
      },
      {
        icon: "champagne-gold",
        name: "18k Champagne Gold",
        finish: "Atomizer & plaque trim",
        usedOn: "Flush spray actuator, brushed bottle collar & hot-foil frame",
        detail: "Matched warm champagne metalwork tying together the bottle neck, atomizer, and front label.",
        color: "#ecc980",
      },
      {
        icon: "obsidian",
        name: "Piano Obsidian",
        finish: "Fluted cap & plaque",
        usedOn: "Weighted ribbed magnetic cap, spray nozzle & matte center label",
        detail: "Deep lacquered black providing dramatic high-contrast elegance over the sunlit ribbed glass.",
        color: "#121216",
        border: "#42424a",
      },
      {
        icon: "pearl-mist",
        name: "Pearl-Ivory Mist",
        finish: "Suspended vapor",
        usedOn: "Fine silk mist veil & 96 dew droplets behind the floating cap",
        detail: "Soft neutral pearl-ivory cloud representing the fragrance release without heavy artificial tint.",
        color: "#f4f1ec",
      },
    ],
  },
];

export const PRODUCT_MAP: Record<ProductId, ProductShowcase> = PRODUCTS.reduce(
  (acc, item) => {
    acc[item.id] = item;
    return acc;
  },
  {} as Record<ProductId, ProductShowcase>
);
