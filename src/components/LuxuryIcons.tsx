import { useId, useMemo } from "react";
import { motion } from "motion/react";
import type { ProductId } from "../data/products";

export interface IconProps {
  className?: string;
  size?: number;
  color?: string;
  strokeWidth?: number;
}

// ---------------------------------------------------------------------------
// Procedural SVG Geometry Generators (computed via exact polar math)
// ---------------------------------------------------------------------------
function buildGearPath(
  cx: number,
  cy: number,
  teeth: number,
  rInner: number,
  rOuter: number
): string {
  const pts: string[] = [];
  const step = (Math.PI * 2) / teeth;
  for (let i = 0; i < teeth; i++) {
    const a0 = i * step;
    const a1 = a0 + step * 0.22;
    const a2 = a0 + step * 0.5;
    const a3 = a0 + step * 0.72;
    const coords: [number, number][] = [
      [cx + rInner * Math.cos(a0), cy + rInner * Math.sin(a0)],
      [cx + rOuter * Math.cos(a1), cy + rOuter * Math.sin(a1)],
      [cx + rOuter * Math.cos(a2), cy + rOuter * Math.sin(a2)],
      [cx + rInner * Math.cos(a3), cy + rInner * Math.sin(a3)],
    ];
    coords.forEach(([x, y], j) => {
      pts.push(`${i === 0 && j === 0 ? "M" : "L"}${x.toFixed(2)} ${y.toFixed(2)}`);
    });
  }
  return `${pts.join(" ")} Z`;
}

function buildPolygonPath(
  cx: number,
  cy: number,
  sides: number,
  r: number,
  rotOffset = -Math.PI / 2
): string {
  const pts: string[] = [];
  for (let i = 0; i < sides; i++) {
    const a = rotOffset + (i * Math.PI * 2) / sides;
    const x = cx + r * Math.cos(a);
    const y = cy + r * Math.sin(a);
    pts.push(`${i === 0 ? "M" : "L"}${x.toFixed(2)} ${y.toFixed(2)}`);
  }
  return `${pts.join(" ")} Z`;
}

function buildRadialTicks(
  cx: number,
  cy: number,
  count: number,
  r1: number,
  r2: number
): Array<{ x1: number; y1: number; x2: number; y2: number }> {
  return Array.from({ length: count }, (_, i) => {
    const a = -Math.PI / 2 + (i * Math.PI * 2) / count;
    const ca = Math.cos(a);
    const sa = Math.sin(a);
    return {
      x1: Number((cx + r1 * ca).toFixed(2)),
      y1: Number((cy + r1 * sa).toFixed(2)),
      x2: Number((cx + r2 * ca).toFixed(2)),
      y2: Number((cy + r2 * sa).toFixed(2)),
    };
  });
}

// ---------------------------------------------------------------------------
// Brand & Navigation Emblems
// ---------------------------------------------------------------------------
export function AtelierCrestIcon({
  className = "h-5 w-5",
  color = "currentColor",
  strokeWidth = 1.2,
}: IconProps) {
  const outerOct = useMemo(() => buildPolygonPath(12, 12, 8, 9.6, Math.PI / 8), []);
  const innerDia = useMemo(() => buildPolygonPath(12, 12, 4, 4.4, 0), []);
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d={outerOct} stroke={color} strokeWidth={strokeWidth} opacity="0.88" />
      <motion.g
        style={{ transformOrigin: "12px 12px" }}
        animate={{ rotate: 360 }}
        transition={{ duration: 28, repeat: Infinity, ease: "linear" }}
      >
        <path d={innerDia} stroke={color} strokeWidth={strokeWidth} />
      </motion.g>
      <circle cx="12" cy="12" r="1.35" fill={color} />
    </svg>
  );
}

/** Minimal architectural luxury boutique shopping bag for Reserve actions */
export function BoutiqueBagIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.75,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M5.4 8.8H18.6L19.6 19.2A1.8 1.8 0 0 1 17.8 21H6.2A1.8 1.8 0 0 1 4.4 19.2L5.4 8.8Z"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
      <path
        d="M8.6 8.8V6.5A3.4 3.4 0 0 1 15.4 6.5V8.8"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
      <path
        d="M9.4 12.4H14.6"
        stroke={color}
        strokeWidth={strokeWidth * 0.85}
        strokeLinecap="round"
        opacity="0.72"
      />
    </svg>
  );
}

/** Minimal architectural private-allocation key */
export function ReservationKeyIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.85,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <circle cx="8.2" cy="15.8" r="4.2" stroke={color} strokeWidth={strokeWidth} />
      <path
        d="M11.2 12.8L19.6 4.4M16.2 7.8L18.9 10.5M18.6 5.4L20.8 7.6"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="8.2" cy="15.8" r="1.05" fill={color} />
    </svg>
  );
}

/** Razor-sharp 4-point couture astroid star */
export function CoutureStarIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 1.8C12.6 9.1 14.9 11.4 22.2 12C14.9 12.6 12.6 14.9 12 22.2C11.4 14.9 9.1 12.6 1.8 12C9.1 11.4 11.4 9.1 12 1.8Z"
        fill={color}
      />
      <circle cx="18.6" cy="5.4" r="1.15" fill={color} opacity="0.7" />
    </svg>
  );
}

/** Procedural 12-index mechanical watch dial & crown icon */
export function WatchEmblemIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  const ticks = useMemo(() => buildRadialTicks(11.5, 12, 12, 6.2, 7.6), []);
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <circle cx="11.5" cy="12" r="8.4" stroke={color} strokeWidth={strokeWidth} />
      {/* Top & bottom lug hints */}
      <path
        d="M8.4 3.9V2.2M14.6 3.9V2.2M8.4 20.1V21.8M14.6 20.1V21.8"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
      {/* Fluted winding crown at 3 o'clock */}
      <rect
        x="20.1"
        y="10.2"
        width="2.1"
        height="3.6"
        rx="0.6"
        stroke={color}
        strokeWidth={strokeWidth * 0.9}
      />
      {/* 12 procedural hour ticks */}
      {ticks.map((t, i) => (
        <line
          key={i}
          x1={t.x1}
          y1={t.y1}
          x2={t.x2}
          y2={t.y2}
          stroke={color}
          strokeWidth={i % 3 === 0 ? strokeWidth : strokeWidth * 0.65}
          opacity={i % 3 === 0 ? 1 : 0.6}
          strokeLinecap="round"
        />
      ))}
      {/* Classic 10:10 Dauphine hands */}
      <path
        d="M8.5 9.8L11.5 12L15.1 9.1"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="11.5" cy="12" r="0.9" fill={color} />
    </svg>
  );
}

/** Procedural Tolkowsky faceted brilliant-cut solitaire icon */
export function JewelryEmblemIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      {/* Diamond crown & pavilion silhouette */}
      <path
        d="M6.2 4.5H17.8L21.5 9.6L12 20.4L2.5 9.6L6.2 4.5Z"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
      {/* Girdle & internal Tolkowsky star/pavilion facets */}
      <path
        d="M2.5 9.6H21.5M6.2 4.5L8.6 9.6L12 20.4M17.8 4.5L15.4 9.6L12 20.4M8.6 9.6L12 4.5L15.4 9.6"
        stroke={color}
        strokeWidth={strokeWidth * 0.82}
        strokeLinejoin="round"
        opacity="0.82"
      />
    </svg>
  );
}

/** Procedural fluted architectural perfume flacon icon */
export function PerfumeEmblemIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      {/* Weighted fluted cap */}
      <rect
        x="8.7"
        y="2.4"
        width="6.6"
        height="4.6"
        rx="1.1"
        stroke={color}
        strokeWidth={strokeWidth}
      />
      {/* Collar neck */}
      <path d="M9.8 7V9.2H14.2V7" stroke={color} strokeWidth={strokeWidth} />
      {/* Monolithic rounded-square body */}
      <rect
        x="5.2"
        y="9.2"
        width="13.6"
        height="12.2"
        rx="2.8"
        stroke={color}
        strokeWidth={strokeWidth}
      />
      {/* Vertical crystal ribs & center plaque */}
      <path
        d="M8.4 9.6V21M15.6 9.6V21"
        stroke={color}
        strokeWidth={strokeWidth * 0.72}
        opacity="0.55"
      />
      <rect
        x="9.8"
        y="12.6"
        width="4.4"
        height="5.2"
        rx="0.5"
        stroke={color}
        strokeWidth={strokeWidth * 0.85}
      />
    </svg>
  );
}

/** Procedural teardrop / pear-cut sapphire pendant with V-bail & snake chain arc */
export function PendantEmblemIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      {/* Fluid curved snake chain */}
      <path
        d="M3.2 2.4Q8.2 6.8 11.2 7.2M20.8 2.4Q15.8 6.8 12.8 7.2"
        stroke={color}
        strokeWidth={strokeWidth * 0.85}
        strokeLinecap="round"
        opacity="0.72"
      />
      {/* Articulated V-bail */}
      <path
        d="M10.5 6.8L12 10.2L13.5 6.8"
        stroke={color}
        strokeWidth={strokeWidth * 0.92}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {/* Outer pear open-wire halo */}
      <path
        d="M12 9.2C14.8 12.6 17.6 14.9 17.6 17.6A5.6 5.6 0 0 1 6.4 17.6C6.4 14.9 9.2 12.6 12 9.2Z"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
      {/* Inner faceted pear sapphire */}
      <path
        d="M12 12.2C13.6 14.3 14.9 15.8 14.9 17.4A2.9 2.9 0 0 1 9.1 17.4C9.1 15.8 10.4 14.3 12 12.2Z"
        stroke={color}
        strokeWidth={strokeWidth * 0.82}
        strokeLinejoin="round"
        opacity="0.88"
      />
    </svg>
  );
}

export function ProductCategoryIcon({
  id,
  className = "h-3.5 w-3.5",
  color = "currentColor",
}: { id: ProductId } & IconProps) {
  if (id === "watch") return <WatchEmblemIcon className={className} color={color} />;
  if (id === "jewelry") return <JewelryEmblemIcon className={className} color={color} />;
  if (id === "pendant") return <PendantEmblemIcon className={className} color={color} />;
  return <PerfumeEmblemIcon className={className} color={color} />;
}

// ---------------------------------------------------------------------------
// Precision Architectural UI Arrows & Navigation Icons
// ---------------------------------------------------------------------------
export function LineArrowRightIcon({
  className = "h-4 w-4",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M3.5 12H19.5M14.2 6.8L19.6 12L14.2 17.2"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function LineArrowLeftIcon({
  className = "h-4 w-4",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M20.5 12H4.5M9.8 6.8L4.4 12L9.8 17.2"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function LineArrowUpIcon({
  className = "h-4 w-4",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 20V4.6M6.8 9.8L12 4.4L17.2 9.8"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function DiagonalArrowIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.35,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M6.5 17.5L17.5 6.5M9.2 6.5H17.5V14.8"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function ScrollThreadIcon({
  className = "h-4 w-4",
  color = "currentColor",
  strokeWidth = 1.3,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 3.5V18.8M7.8 14.8L12 19.2L16.2 14.8"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function ExplodedPlanesIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.3,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 3.2L20.2 7.5L12 11.8L3.8 7.5L12 3.2Z"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
      <path
        d="M4.6 12.2L12 16.1L19.4 12.2"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity="0.82"
      />
      <path
        d="M4.6 16.6L12 20.5L19.4 16.6"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity="0.56"
      />
    </svg>
  );
}

export function OrbitDragIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.3,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M6.8 8.4L3.2 12L6.8 15.6M17.2 8.4L20.8 12L17.2 15.6"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M12 8.8L15.2 12L12 15.2L8.8 12L12 8.8Z"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function MaterialLoupeIcon({
  className = "h-4 w-4",
  color = "currentColor",
  strokeWidth = 1.3,
}: IconProps) {
  const hex = useMemo(() => buildPolygonPath(12, 12, 6, 8.8, 0), []);
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d={hex} stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
      <path
        d="M12 3.2V12L19.6 16.4M12 12L4.4 16.4"
        stroke={color}
        strokeWidth={strokeWidth * 0.85}
        opacity="0.65"
      />
      <circle cx="12" cy="12" r="2.2" stroke={color} strokeWidth={strokeWidth} />
    </svg>
  );
}

export function MenuLinesIcon({
  className = "h-4 w-4",
  color = "currentColor",
  strokeWidth = 1.4,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M4.5 8.5H19.5M8.5 15.5H19.5"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
    </svg>
  );
}

export function CloseCrossIcon({
  className = "h-4 w-4",
  color = "currentColor",
  strokeWidth = 1.4,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M6.2 6.2L17.8 17.8M17.8 6.2L6.2 17.8"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
    </svg>
  );
}

export function HairlinePlusIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.4,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 5.5V18.5M5.5 12H18.5"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
    </svg>
  );
}

export function HairlineMinusIcon({
  className = "h-3.5 w-3.5",
  color = "currentColor",
  strokeWidth = 1.4,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M5.5 12H18.5"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
    </svg>
  );
}

export function CoutureCheckIcon({
  className = "h-6 w-6",
  color = "currentColor",
  strokeWidth = 2.0,
}: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <motion.path
        d="M5.2 12.6L9.8 17.2L19 7.4"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
      />
    </svg>
  );
}

// ---------------------------------------------------------------------------
// Procedural Architectural Spec Micro-Icons (unique per spec card!)
// ---------------------------------------------------------------------------
export type MaterialIconId =
  | "rose-gold"
  | "titanium"
  | "rhodium"
  | "blued-steel"
  | "ruby"
  | "yellow-gold"
  | "brushed-gold"
  | "diamond"
  | "sapphire"
  | "platinum"
  | "satin-platinum"
  | "champagne-liquid"
  | "champagne-gold"
  | "obsidian"
  | "pearl-mist";

function buildSpiralPath(cx: number, cy: number, turns: number, rStart: number, rEnd: number, steps = 56): string {
  const pts: string[] = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const ang = t * turns * Math.PI * 2 - Math.PI / 2;
    const r = rStart + (rEnd - rStart) * t;
    const x = cx + r * Math.cos(ang);
    const y = cy + r * Math.sin(ang);
    pts.push(`${i === 0 ? "M" : "L"}${x.toFixed(2)} ${y.toFixed(2)}`);
  }
  return pts.join(" ");
}

function buildPearlMistDots(): Array<{ cx: number; cy: number; r: number; op: number }> {
  const dots: Array<{ cx: number; cy: number; r: number; op: number }> = [];
  const golden = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < 14; i++) {
    const t = (i + 0.5) / 14;
    const rad = 3.2 + Math.sqrt(t) * 14.5;
    const a = i * golden - Math.PI / 2;
    dots.push({
      cx: Number((24 + rad * Math.cos(a) * 0.92).toFixed(2)),
      cy: Number((24 + rad * Math.sin(a) * 0.85 - (1 - t) * 1.5).toFixed(2)),
      r: Number((1.1 + (1 - t) * 1.3).toFixed(2)),
      op: Number((0.36 + (1 - t) * 0.6).toFixed(2)),
    });
  }
  return dots;
}

/**
 * Code-generated procedural vector emblems for Materials & Craft (48x48 viewBox).
 * Replaces plain rounded color squares with true material-accurate metallic/gem geometry.
 */
export function MaterialCraftIcon({
  icon,
  color,
  className = "h-10 w-10",
  strokeWidth = 1.45,
}: {
  icon: MaterialIconId;
  color: string;
  className?: string;
  strokeWidth?: number;
}) {
  const rawId = useId();
  const gid = `mc-${icon}-${rawId.replace(/:/g, "")}`;
  const bezelTicks = useMemo(() => buildRadialTicks(24, 24, 24, 15.2, 18.6), []);
  const spiralPath = useMemo(() => buildSpiralPath(24, 24, 3.1, 2.5, 14.5, 64), []);
  const mistDots = useMemo(() => buildPearlMistDots(), []);
  const rubyOct = useMemo(() => buildPolygonPath(24, 24, 8, 12.6, Math.PI / 8), []);
  const diaOuter = useMemo(() => buildPolygonPath(24, 24, 8, 16.5, Math.PI / 8), []);
  const diaTable = useMemo(() => buildPolygonPath(24, 24, 8, 8.8, Math.PI / 8), []);
  const diaVerts = useMemo(() => {
    const out: Array<{ ox: number; oy: number; ix: number; iy: number }> = [];
    for (let i = 0; i < 8; i++) {
      const a = Math.PI / 8 + (i * Math.PI * 2) / 8;
      out.push({
        ox: Number((24 + 16.5 * Math.cos(a)).toFixed(2)),
        oy: Number((24 + 16.5 * Math.sin(a)).toFixed(2)),
        ix: Number((24 + 8.8 * Math.cos(a)).toFixed(2)),
        iy: Number((24 + 8.8 * Math.sin(a)).toFixed(2)),
      });
    }
    return out;
  }, []);
  const brushedLines = useMemo(() => [11, 15, 19, 23, 27, 31, 35], []);
  const stripeLines = useMemo(() => [12, 16, 20, 24, 28, 32, 36], []);
  const flutedRibs = useMemo(() => [16, 20, 24, 28, 32], []);

  const sharedDefs = (
    <defs>
      <linearGradient id={`${gid}-lin`} x1="12%" y1="8%" x2="88%" y2="92%">
        <stop offset="0%" stopColor="#ffffff" stopOpacity="0.92" />
        <stop offset="34%" stopColor={color} stopOpacity="0.95" />
        <stop offset="76%" stopColor={color} stopOpacity="0.62" />
        <stop offset="100%" stopColor={color} stopOpacity="0.28" />
      </linearGradient>
      <radialGradient id={`${gid}-rad`} cx="36%" cy="30%" r="72%">
        <stop offset="0%" stopColor="#ffffff" stopOpacity="0.88" />
        <stop offset="42%" stopColor={color} stopOpacity="0.92" />
        <stop offset="100%" stopColor={color} stopOpacity="0.22" />
      </radialGradient>
    </defs>
  );

  switch (icon) {
    case "rose-gold":
      // Fluted stepped watch bezel & crown collar
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <circle cx="24" cy="24" r="18.6" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth * 1.15} />
          <circle cx="24" cy="24" r="14.8" stroke={color} strokeWidth={strokeWidth * 0.9} fill={`url(#${gid}-rad)`} fillOpacity="0.16" />
          {bezelTicks.map((t, i) => (
            <line
              key={i}
              x1={t.x1}
              y1={t.y1}
              x2={t.x2}
              y2={t.y2}
              stroke={color}
              strokeWidth={i % 6 === 0 ? 1.4 : 0.75}
              opacity={i % 6 === 0 ? 0.95 : 0.5}
              strokeLinecap="round"
            />
          ))}
          <circle cx="24" cy="24" r="9.8" stroke="#ffffff" strokeOpacity="0.45" strokeWidth="0.8" />
          <circle cx="24" cy="24" r="2.2" fill={color} />
        </svg>
      );

    case "titanium":
      // Brushed linear-grain watch case & sculpted lugs silhouette
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <path
            d="M16 11V6.5H19.5V10.5M32 11V6.5H28.5V10.5M16 37V41.5H19.5V37.5M32 37V41.5H28.5V37.5"
            stroke={`url(#${gid}-lin)`}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <circle cx="24" cy="24" r="13.5" fill={`url(#${gid}-rad)`} fillOpacity="0.18" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth * 1.2} />
          <clipPath id={`${gid}-clip`}>
            <circle cx="24" cy="24" r="12.2" />
          </clipPath>
          <g clipPath={`url(#${gid}-clip)`} opacity="0.48">
            {brushedLines.map((y) => (
              <line key={y} x1="9" y1={y - 2} x2="39" y2={y + 2} stroke={color} strokeWidth="0.8" />
            ))}
          </g>
          <rect x="37.6" y="21" width="3.2" height="6" rx="1" stroke={color} strokeWidth={strokeWidth * 0.85} />
        </svg>
      );

    case "rhodium":
      // Skeleton mainplate bridge with vertical Côtes de Genève stripes
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <circle cx="24" cy="24" r="17.5" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth} fill={`url(#${gid}-rad)`} fillOpacity="0.22" />
          <clipPath id={`${gid}-clip`}>
            <circle cx="24" cy="24" r="16.2" />
          </clipPath>
          <g clipPath={`url(#${gid}-clip)`} opacity="0.45">
            {stripeLines.map((x) => (
              <line key={x} x1={x} y1="6" x2={x} y2="42" stroke="#ffffff" strokeWidth="1.2" strokeOpacity="0.42" />
            ))}
          </g>
          <circle cx="24" cy="24" r="7.2" fill="#060609" stroke={color} strokeWidth={strokeWidth} />
          <circle cx="24" cy="14" r="3" fill="#060609" stroke="#ffffff" strokeOpacity="0.55" strokeWidth="0.9" />
          <circle cx="24" cy="34" r="3" fill="#060609" stroke="#ffffff" strokeOpacity="0.55" strokeWidth="0.9" />
        </svg>
      );

    case "blued-steel":
      // Archimedean spiral balance hairspring + heat-blued collet core
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <circle cx="24" cy="24" r="18.2" stroke={color} strokeOpacity="0.28" strokeWidth="0.9" strokeDasharray="3 3" />
          <path d={spiralPath} stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth * 1.1} strokeLinecap="round" />
          <circle cx="24" cy="24" r="3.4" fill={color} fillOpacity="0.9" stroke="#ffffff" strokeOpacity="0.65" strokeWidth="0.8" />
          <circle cx="24" cy="24" r="1.2" fill="#060609" />
        </svg>
      );

    case "ruby":
      // Faceted corundum ruby bearing inside beveled gold chaton
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <circle cx="24" cy="24" r="17.2" stroke="#e4c283" strokeWidth={strokeWidth} strokeOpacity="0.72" />
          <path d={rubyOct} fill={`url(#${gid}-rad)`} fillOpacity="0.78" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth} strokeLinejoin="round" />
          <circle cx="24" cy="24" r="5.2" fill="#080406" fillOpacity="0.5" stroke="#ffffff" strokeOpacity="0.45" strokeWidth="0.8" />
          <path d="M18.2 15.8L20.4 18.8M17 18.6L21.4 17" stroke="#ffffff" strokeWidth="1.25" strokeLinecap="round" opacity="0.9" />
        </svg>
      );

    case "yellow-gold":
      // Sculpted six-prong tulip crown & mirror ring shank
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <ellipse cx="24" cy="30" rx="14.2" ry="9.5" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth * 1.25} fill={`url(#${gid}-rad)`} fillOpacity="0.14" />
          <path
            d="M17.5 21.5C18.5 14 20.5 10.5 24 8.2C27.5 10.5 29.5 14 30.5 21.5M20.5 20.5C21.6 15.5 22.8 12.6 24 8.2C25.2 12.6 26.4 15.5 27.5 20.5"
            stroke={`url(#${gid}-lin)`}
            strokeWidth={strokeWidth * 1.05}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <circle cx="24" cy="8.2" r="2.1" fill="#ffffff" fillOpacity="0.9" />
          <ellipse cx="24" cy="21" rx="7.2" ry="2.2" stroke={color} strokeWidth="0.9" opacity="0.8" />
        </svg>
      );

    case "brushed-gold":
      // Concentric brushed 22k inner comfort sleeve
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <circle cx="24" cy="24" r="17.5" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth * 1.25} fill={`url(#${gid}-rad)`} fillOpacity="0.14" />
          <circle cx="24" cy="24" r="13.8" stroke={color} strokeWidth="0.9" strokeDasharray="5 2.5" opacity="0.82" />
          <circle cx="24" cy="24" r="10.2" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth} opacity="0.9" />
          <path d="M12.5 16.5L15 18M35.5 16.5L33 18M12.5 31.5L15 30M35.5 31.5L33 30" stroke="#ffffff" strokeWidth="1" strokeLinecap="round" opacity="0.5" />
        </svg>
      );

    case "diamond":
      // Mathematically exact 8-main Tolkowsky round brilliant facet map
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <path d={diaOuter} fill={`url(#${gid}-rad)`} fillOpacity="0.22" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth} strokeLinejoin="round" />
          <path d={diaTable} fill="#ffffff" fillOpacity="0.14" stroke="#ffffff" strokeOpacity="0.82" strokeWidth="1.05" strokeLinejoin="round" />
          {diaVerts.map((v, i) => (
            <line key={i} x1={v.ix} y1={v.iy} x2={v.ox} y2={v.oy} stroke={color} strokeWidth="0.85" strokeOpacity="0.72" />
          ))}
          <circle cx="24" cy="24" r="1.4" fill="#ffffff" opacity="0.9" />
        </svg>
      );

    case "sapphire":
      // 1.52:1 Royal Ceylon pear-cut sapphire with radiating culet facets
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <path
            d="M24 5.5C31.5 16.2 37.6 22.8 37.6 30.2A13.6 13.6 0 0 1 10.4 30.2C10.4 22.8 16.5 16.2 24 5.5Z"
            fill={`url(#${gid}-rad)`}
            fillOpacity="0.56"
            stroke={`url(#${gid}-lin)`}
            strokeWidth={strokeWidth * 1.1}
            strokeLinejoin="round"
          />
          <path
            d="M24 14.5C28.4 20.6 31.8 24.4 31.8 29.5A7.8 7.8 0 0 1 16.2 29.5C16.2 24.4 19.6 20.6 24 14.5Z"
            stroke="#ffffff"
            strokeOpacity="0.68"
            strokeWidth="0.95"
            strokeLinejoin="round"
          />
          <path
            d="M24 5.5V14.5M16.2 29.5L10.4 30.2M31.8 29.5L37.6 30.2M24 37.3V43.6M18.6 23L14.2 19.8M29.4 23L33.8 19.8"
            stroke="#ffffff"
            strokeOpacity="0.45"
            strokeWidth="0.8"
          />
        </svg>
      );

    case "platinum":
      // Twin mirror open-wire pear halo + delicate V-bail
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <path d="M19.8 5.2L24 12.2L28.2 5.2" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth * 1.05} strokeLinecap="round" strokeLinejoin="round" />
          <path
            d="M24 11.4C30.8 20.4 36.4 26 36.4 32A12.4 12.4 0 0 1 11.6 32C11.6 26 17.2 20.4 24 11.4Z"
            stroke={`url(#${gid}-lin)`}
            strokeWidth={strokeWidth * 1.15}
            strokeLinejoin="round"
          />
          <path
            d="M24 15.8C28.8 22.4 32.8 26.8 32.8 31.4A8.8 8.8 0 0 1 15.2 31.4C15.2 26.8 19.2 22.4 24 15.8Z"
            stroke="#ffffff"
            strokeOpacity="0.52"
            strokeWidth="0.9"
            strokeLinejoin="round"
          />
        </svg>
      );

    case "satin-platinum":
      // Openwork 3-spoke rear gallery collar & micro culet oculus
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <path
            d="M24 7.8C31 17.2 36.6 23.2 36.6 29.8A12.6 12.6 0 0 1 11.4 29.8C11.4 23.2 17 17.2 24 7.8Z"
            fill={`url(#${gid}-rad)`}
            fillOpacity="0.14"
            stroke={`url(#${gid}-lin)`}
            strokeWidth={strokeWidth * 1.1}
            strokeLinejoin="round"
          />
          <circle cx="24" cy="28.6" r="4.8" stroke="#ffffff" strokeOpacity="0.78" strokeWidth={strokeWidth * 0.9} />
          <path
            d="M24 7.8V23.8M19.8 31.2L13.1 35.6M28.2 31.2L34.9 35.6"
            stroke={color}
            strokeWidth={strokeWidth * 0.95}
            strokeLinecap="round"
          />
        </svg>
      );

    case "champagne-liquid":
      // Ribbed crystal bottle liquid meniscus & sunlit golden sheen
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <rect x="12" y="9" width="24" height="31" rx="6" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth} />
          <path
            d="M12.6 22C16.5 19.6 20.2 24.4 24 22C27.8 19.6 31.5 24.4 35.4 22V34A5.4 5.4 0 0 1 30 39.4H18A5.4 5.4 0 0 1 12.6 34V22Z"
            fill={`url(#${gid}-rad)`}
            fillOpacity="0.56"
            stroke={color}
            strokeWidth="0.9"
          />
          {flutedRibs.map((x) => (
            <line key={x} x1={x} y1="11.5" x2={x} y2="37.5" stroke="#ffffff" strokeWidth="0.65" strokeOpacity="0.28" />
          ))}
        </svg>
      );

    case "champagne-gold":
      // Flush atomizer actuator, brushed collar & hot-foil frame
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <rect x="18" y="10" width="12" height="9" rx="2" fill={`url(#${gid}-rad)`} fillOpacity="0.34" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth} />
          <circle cx="24" cy="14.5" r="1.8" fill="#060609" stroke={color} strokeWidth="0.9" />
          <rect x="13" y="21.5" width="22" height="6.5" rx="1.6" stroke={`url(#${gid}-lin)`} strokeWidth={strokeWidth} fill={`url(#${gid}-rad)`} fillOpacity="0.2" />
          <rect x="15.5" y="31" width="17" height="9" rx="1.4" stroke={color} strokeWidth={strokeWidth * 0.9} strokeOpacity="0.82" />
          <path d="M19 35.5H29" stroke="#ffffff" strokeOpacity="0.55" strokeWidth="1" strokeLinecap="round" />
        </svg>
      );

    case "obsidian":
      // Piano-lacquered magnetic fluted cap with crisp gloss streaks
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <rect x="13" y="8" width="22" height="32" rx="4.2" fill="#0c0c10" stroke="#7d818e" strokeWidth={strokeWidth * 1.05} />
          {flutedRibs.map((x, i) => (
            <line
              key={x}
              x1={x}
              y1="10.5"
              x2={x}
              y2="37.5"
              stroke={i === 1 ? "#ffffff" : "#8b909d"}
              strokeWidth={i === 1 ? "1.35" : "0.75"}
              strokeOpacity={i === 1 ? 0.58 : 0.34}
              strokeLinecap="round"
            />
          ))}
          <path d="M14 14H34" stroke="#ffffff" strokeOpacity="0.2" strokeWidth="0.8" />
        </svg>
      );

    case "pearl-mist":
      // Golden-angle orbital dew droplets & pearl-ivory vapor cloud
      return (
        <svg viewBox="0 0 48 48" fill="none" className={className} aria-hidden="true">
          {sharedDefs}
          <circle cx="24" cy="24" r="14" fill={`url(#${gid}-rad)`} fillOpacity="0.16" />
          {mistDots.map((d, i) => (
            <circle key={i} cx={d.cx} cy={d.cy} r={d.r} fill={color} fillOpacity={d.op} />
          ))}
          <circle cx="24" cy="24" r="5" fill="#ffffff" fillOpacity="0.65" />
        </svg>
      );
  }
}

export type SpecIconId =
  | "gear"
  | "caliper"
  | "sapphire"
  | "rotor"
  | "facets"
  | "halo"
  | "alloys"
  | "prongs"
  | "emerald"
  | "pear"
  | "chain"
  | "flutes"
  | "orbit"
  | "seal"
  | "droplet";

export function SpecProceduralIcon({
  icon,
  className = "h-5 w-5",
  color = "currentColor",
  strokeWidth = 1.2,
}: { icon: SpecIconId } & IconProps) {
  const gearPath = useMemo(() => buildGearPath(12, 12, 10, 6.8, 9.2), []);
  const octPath = useMemo(() => buildPolygonPath(12, 12, 8, 8.6, Math.PI / 8), []);
  const haloDots = useMemo(() => buildRadialTicks(12, 12, 8, 8.4, 8.4), []);
  const fluteLines = useMemo(() => [-4.2, -1.4, 1.4, 4.2], []);

  switch (icon) {
    case "gear":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <path d={gearPath} stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
          <circle cx="12" cy="12" r="3.4" stroke={color} strokeWidth={strokeWidth} />
          <circle cx="12" cy="12" r="1.1" fill={color} />
        </svg>
      );
    case "caliper":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <circle cx="12" cy="12" r="7.5" stroke={color} strokeWidth={strokeWidth} />
          <path
            d="M2.5 12H6.5M17.5 12H21.5M12 2.5V6.5M12 17.5V21.5"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            opacity="0.72"
          />
          <circle cx="12" cy="12" r="2.2" stroke={color} strokeWidth={strokeWidth} />
        </svg>
      );
    case "sapphire":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <path
            d="M3 15.5C5.2 9.2 18.8 9.2 21 15.5"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
          />
          <ellipse cx="12" cy="15.5" rx="9" ry="3.2" stroke={color} strokeWidth={strokeWidth} />
          <path
            d="M8.5 11.4C10.5 10.2 13.5 10.2 15.5 11.4"
            stroke={color}
            strokeWidth={strokeWidth * 0.85}
            strokeLinecap="round"
            opacity="0.6"
          />
        </svg>
      );
    case "rotor":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <circle cx="12" cy="12" r="9" stroke={color} strokeWidth={strokeWidth} opacity="0.35" />
          <path
            d="M3.4 14.2A9 9 0 0 0 20.6 14.2L12 12Z"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinejoin="round"
          />
          <circle cx="12" cy="12" r="2.1" stroke={color} strokeWidth={strokeWidth} />
        </svg>
      );
    case "facets":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <path d={octPath} stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
          <path
            d="M8.2 8.2H15.8V15.8H8.2Z"
            stroke={color}
            strokeWidth={strokeWidth * 0.85}
            opacity="0.7"
          />
          <path
            d="M12 3.4L15.8 8.2L20.6 12L15.8 15.8L12 20.6L8.2 15.8L3.4 12L8.2 8.2Z"
            stroke={color}
            strokeWidth={strokeWidth * 0.75}
            opacity="0.55"
          />
        </svg>
      );
    case "halo":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <circle cx="12" cy="12" r="4.2" stroke={color} strokeWidth={strokeWidth} />
          {haloDots.map((d, i) => (
            <circle key={i} cx={d.x1} cy={d.y1} r="1.2" fill={color} opacity="0.88" />
          ))}
        </svg>
      );
    case "alloys":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <circle cx="9.6" cy="12" r="6.2" stroke={color} strokeWidth={strokeWidth} />
          <circle
            cx="14.4"
            cy="12"
            r="6.2"
            stroke={color}
            strokeWidth={strokeWidth}
            opacity="0.65"
          />
        </svg>
      );
    case "prongs":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <path
            d="M5.5 7.5C6.5 14 8.5 18.2 12 19.5C15.5 18.2 17.5 14 18.5 7.5"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
          />
          <path
            d="M9 6.2C9.6 12.2 10.6 16.5 12 19.5C13.4 16.5 14.4 12.2 15 6.2"
            stroke={color}
            strokeWidth={strokeWidth * 0.85}
            strokeLinecap="round"
            opacity="0.7"
          />
          <ellipse cx="12" cy="7.2" rx="6.6" ry="2.4" stroke={color} strokeWidth={strokeWidth} />
        </svg>
      );
    case "emerald":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <path
            d="M8 3.2H16L19.4 6.6V17.4L16 20.8H8L4.6 17.4V6.6L8 3.2Z"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinejoin="round"
          />
          <path
            d="M9.6 6.8H14.4L16 8.4V15.6L14.4 17.2H9.6L8 15.6V8.4L9.6 6.8Z"
            stroke={color}
            strokeWidth={strokeWidth * 0.82}
            strokeLinejoin="round"
            opacity="0.82"
          />
          <path
            d="M8 3.2L9.6 6.8M16 3.2L14.4 6.8M19.4 6.6L16 8.4M19.4 17.4L16 15.6M16 20.8L14.4 17.2M8 20.8L9.6 17.2M4.6 17.4L8 15.6M4.6 6.6L8 8.4"
            stroke={color}
            strokeWidth={strokeWidth * 0.65}
            opacity="0.58"
          />
        </svg>
      );
    case "pear":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <path
            d="M12 2.6C15.5 7.4 18.6 10.6 18.6 14.4A6.6 6.6 0 0 1 5.4 14.4C5.4 10.6 8.5 7.4 12 2.6Z"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinejoin="round"
          />
          <path
            d="M12 7.2C14.1 10.1 15.8 12 15.8 14.3A3.8 3.8 0 0 1 8.2 14.3C8.2 12 9.9 10.1 12 7.2Z"
            stroke={color}
            strokeWidth={strokeWidth * 0.8}
            strokeLinejoin="round"
            opacity="0.78"
          />
          <path
            d="M12 2.6V7.2M8.2 14.3L5.4 14.4M15.8 14.3L18.6 14.4M12 18.1V21"
            stroke={color}
            strokeWidth={strokeWidth * 0.65}
            opacity="0.55"
          />
        </svg>
      );
    case "chain":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <rect
            x="3.2"
            y="10.2"
            width="8.8"
            height="5.2"
            rx="2.6"
            transform="rotate(-35 7.6 12.8)"
            stroke={color}
            strokeWidth={strokeWidth}
          />
          <rect
            x="12"
            y="8.6"
            width="8.8"
            height="5.2"
            rx="2.6"
            transform="rotate(-35 16.4 11.2)"
            stroke={color}
            strokeWidth={strokeWidth}
          />
          <path
            d="M9.6 13.8L14.4 10.2"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
          />
        </svg>
      );
    case "flutes":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <rect
            x="4.5"
            y="4"
            width="15"
            height="16"
            rx="3"
            stroke={color}
            strokeWidth={strokeWidth}
          />
          {fluteLines.map((dx, i) => (
            <line
              key={i}
              x1={12 + dx}
              y1="4.4"
              x2={12 + dx}
              y2="19.6"
              stroke={color}
              strokeWidth={strokeWidth * 0.8}
              opacity="0.72"
            />
          ))}
        </svg>
      );
    case "orbit":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <ellipse
            cx="12"
            cy="12"
            rx="9.2"
            ry="4.2"
            transform="rotate(-24 12 12)"
            stroke={color}
            strokeWidth={strokeWidth}
          />
          <ellipse
            cx="12"
            cy="12"
            rx="9.2"
            ry="4.2"
            transform="rotate(36 12 12)"
            stroke={color}
            strokeWidth={strokeWidth}
            opacity="0.58"
          />
          <circle cx="12" cy="12" r="2.1" fill={color} />
          <circle cx="19.2" cy="8.4" r="1.15" fill={color} />
        </svg>
      );
    case "seal":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <rect
            x="4.5"
            y="4.5"
            width="15"
            height="15"
            rx="1.6"
            stroke={color}
            strokeWidth={strokeWidth}
          />
          <rect
            x="7.5"
            y="7.5"
            width="9"
            height="9"
            rx="0.6"
            stroke={color}
            strokeWidth={strokeWidth * 0.85}
            opacity="0.68"
          />
          <path d="M9.6 12H14.4" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
        </svg>
      );
    case "droplet":
      return (
        <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
          <path
            d="M12 3.4C12 3.4 6.2 10.6 6.2 14.8A5.8 5.8 0 0 0 17.8 14.8C17.8 10.6 12 3.4 12 3.4Z"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinejoin="round"
          />
          <path
            d="M9.4 15.2A2.6 2.6 0 0 0 12 17.6"
            stroke={color}
            strokeWidth={strokeWidth * 0.85}
            strokeLinecap="round"
            opacity="0.7"
          />
        </svg>
      );
  }
}
