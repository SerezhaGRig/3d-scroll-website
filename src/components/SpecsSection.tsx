import { useEffect, useRef, useState, type MouseEvent } from "react";
import {
  AnimatePresence,
  motion,
  useMotionTemplate,
  useMotionValue,
  useReducedMotion,
  useScroll,
  useSpring,
  useTransform,
} from "motion/react";
import type { ProductShowcase } from "../data/products";
import {
  BoutiqueBagIcon,
  ExplodedPlanesIcon,
  LineArrowLeftIcon,
  LineArrowRightIcon,
  LineArrowUpIcon,
  SpecProceduralIcon,
} from "./LuxuryIcons";

interface SpecsSectionProps {
  product: ProductShowcase;
  onReplayTop: () => void;
  onOpenInquiry: () => void;
  onNextProduct: () => void;
}

function pad4(n: number) {
  return String(n).padStart(4, "0");
}

export function SpecsSection({
  product,
  onReplayTop,
  onOpenInquiry,
  onNextProduct,
}: SpecsSectionProps) {
  const sectionRef = useRef<HTMLElement>(null);
  const deckStageRef = useRef<HTMLDivElement>(null);
  const specimenRef = useRef<HTMLDivElement>(null);
  const prefersReduced = useReducedMotion();

  const [activeSpecIdx, setActiveSpecIdx] = useState(0);
  const [fannedOut, setFannedOut] = useState(false);
  const [explodedPreview, setExplodedPreview] = useState(false);
  const [selectedSwatch, setSelectedSwatch] = useState(0);
  const [isNarrow, setIsNarrow] = useState(() =>
    typeof window !== "undefined" ? window.matchMedia("(max-width: 639px)").matches : false,
  );

  useEffect(() => {
    const mq = window.matchMedia("(max-width: 639px)");
    const onChange = (e: MediaQueryListEvent) => setIsNarrow(e.matches);
    setIsNarrow(mq.matches);
    mq.addEventListener("change", onChange);
    return () => mq.removeEventListener("change", onChange);
  }, []);

  const specs = product.specs;
  const activeSpec = specs[activeSpecIdx] ?? specs[0];
  const currentSwatch = product.swatches[selectedSwatch] ?? product.swatches[0];

  // Scroll-scrubbed architectural parallax behind the 3D stage
  const { scrollYProgress } = useScroll({
    target: sectionRef,
    offset: ["start end", "end start"],
  });
  const smoothScroll = useSpring(scrollYProgress, {
    stiffness: 110,
    damping: 26,
    mass: 0.4,
  });
  const bgOrbitRot = useTransform(smoothScroll, [0, 1], [-24, 24]);
  const bgGridY = useTransform(smoothScroll, [0, 1], [44, -44]);
  const seamX = useTransform(smoothScroll, [0, 1], ["-40%", "40%"]);

  // Unified cursor-driven 3D gimbal tilt for the layered spec deck
  const deckMX = useMotionValue(0.5);
  const deckMY = useMotionValue(0.5);
  const deckSX = useSpring(deckMX, { stiffness: 180, damping: 24, mass: 0.6 });
  const deckSY = useSpring(deckMY, { stiffness: 180, damping: 24, mass: 0.6 });
  const deckRotY = useTransform(deckSX, [0, 1], [-10, 10]);
  const deckRotX = useTransform(deckSY, [0, 1], [8, -8]);

  // Separate cursor-driven 3D tilt + spotlight glare for the live 3D Specimen Vitrine
  const specMX = useMotionValue(0.5);
  const specMY = useMotionValue(0.5);
  const specGlareOp = useMotionValue(0);
  const specSX = useSpring(specMX, { stiffness: 220, damping: 24, mass: 0.5 });
  const specSY = useSpring(specMY, { stiffness: 220, damping: 24, mass: 0.5 });
  const specSmoothGlare = useSpring(specGlareOp, { stiffness: 200, damping: 26 });
  const specRotY = useTransform(specSX, [0, 1], [-13, 13]);
  const specRotX = useTransform(specSY, [0, 1], [10, -10]);
  const specGlareX = useTransform(specSX, [0, 1], [0, 100]);
  const specGlareY = useTransform(specSY, [0, 1], [0, 100]);
  const specGlareBg = useMotionTemplate`radial-gradient(360px circle at ${specGlareX}% ${specGlareY}%, ${product.accent}36, transparent 66%)`;

  const onDeckMove = (e: MouseEvent<HTMLDivElement>) => {
    if (prefersReduced || !deckStageRef.current) return;
    const r = deckStageRef.current.getBoundingClientRect();
    if (!r.width || !r.height) return;
    deckMX.set(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)));
    deckMY.set(Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)));
  };

  const onDeckLeave = () => {
    deckMX.set(0.5);
    deckMY.set(0.5);
  };

  const onSpecimenMove = (e: MouseEvent<HTMLDivElement>) => {
    if (prefersReduced || !specimenRef.current) return;
    const r = specimenRef.current.getBoundingClientRect();
    if (!r.width || !r.height) return;
    specMX.set(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)));
    specMY.set(Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)));
    specGlareOp.set(1);
  };

  const onSpecimenLeave = () => {
    specMX.set(0.5);
    specMY.set(0.5);
    specGlareOp.set(0);
  };

  const stepSpec = (delta: number) => {
    setActiveSpecIdx((prev) => (prev + delta + specs.length) % specs.length);
  };

  const heroSrc = `${product.framePrefix}${pad4(product.heroFrame)}.webp`;
  const explodedSrc = `${product.framePrefix}${pad4(product.previewExplodedFrame)}.webp`;

  return (
    <section
      id="specs"
      ref={sectionRef}
      className="relative z-20 overflow-x-clip border-t border-white/10 bg-[#040406]/84 px-5 py-20 backdrop-blur-[2px] sm:px-8 sm:py-24 lg:px-14"
    >
      {/* Scroll-scrubbed top prism seam */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 h-px overflow-hidden"
      >
        <motion.div
          style={{
            x: prefersReduced ? 0 : seamX,
            background: `linear-gradient(90deg, transparent, ${product.accent}, ${product.accentSecondary}, transparent)`,
          }}
          className="mx-auto h-full w-4/5 opacity-90"
        />
      </div>

      {/* Subtle architectural 3D horizon backdrop */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 overflow-hidden"
      >
        <motion.div
          style={{ y: prefersReduced ? 0 : bgGridY }}
          className="absolute inset-x-0 top-1/3 h-[520px] opacity-[0.07]"
        >
          <div
            className="h-full w-full"
            style={{
              backgroundImage: `linear-gradient(to right, ${product.accent} 1px, transparent 1px), linear-gradient(to bottom, ${product.accent} 1px, transparent 1px)`,
              backgroundSize: "72px 72px",
              transform: "perspective(900px) rotateX(68deg) scale(1.35)",
              maskImage: "radial-gradient(ellipse 60% 60% at 50% 50%, black, transparent 78%)",
            }}
          />
        </motion.div>

        <motion.div
          style={{ rotate: prefersReduced ? 0 : bgOrbitRot }}
          className="absolute -right-52 top-6 h-[640px] w-[640px] opacity-[0.12]"
        >
          <svg viewBox="0 0 400 400" className="h-full w-full" fill="none">
            <circle cx="200" cy="200" r="192" stroke={product.accent} strokeWidth="0.6" strokeDasharray="2 8" />
            <circle cx="200" cy="200" r="144" stroke="white" strokeWidth="0.35" strokeOpacity="0.4" />
            <circle cx="200" cy="200" r="96" stroke={product.accentSecondary} strokeWidth="0.5" strokeDasharray="10 12" />
          </svg>
        </motion.div>

        <div
          className="absolute left-1/4 top-16 h-[380px] w-[640px] rounded-full opacity-[0.13] blur-[120px]"
          style={{ backgroundColor: product.accent }}
        />
      </div>

      <div className="relative mx-auto max-w-[1360px]">
        {/* Section Header + Deck Mode Switch */}
        <div className="flex flex-col justify-between gap-6 md:flex-row md:items-end">
          <motion.div
            initial={{ opacity: 0, y: 24 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.3 }}
            transition={{ duration: 0.65, ease: [0.22, 1, 0.36, 1] }}
          >
            <div className="mb-3 inline-flex items-center gap-2.5">
              <motion.span
                aria-hidden="true"
                animate={prefersReduced ? undefined : { scale: [1, 1.4, 1], opacity: [0.6, 1, 0.6] }}
                transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                className="h-1.5 w-1.5 rounded-full"
                style={{ backgroundColor: product.accent, boxShadow: `0 0 12px ${product.accent}` }}
              />
              <p
                className="text-[11px] font-medium tracking-[0.28em] uppercase"
                style={{ color: product.accent }}
              >
                Specifications &middot; {product.edition}
              </p>
            </div>
            <h2 className="font-serif-display text-[clamp(2.4rem,4.9vw,4.1rem)] leading-[0.98] font-normal text-[#f6f2eb]">
              Crafted in layers.
            </h2>
          </motion.div>

          {/* Animated Mode Switch: Stacked 3D Deck <-> Exploded 3D Fan */}
          <motion.div
            initial={{ opacity: 0, y: 18 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.3 }}
            transition={{ duration: 0.55, delay: 0.08 }}
            className="flex flex-wrap items-center gap-3"
          >
            <div
              className="inline-flex items-center gap-1 rounded-full border border-white/12 bg-white/[0.03] p-1 backdrop-blur-xl"
              role="group"
              aria-label="Specification deck layout"
            >
              {[
                { id: false, label: "3D Stack" },
                { id: true, label: "Explode All" },
              ].map((mode) => {
                const active = fannedOut === mode.id;
                return (
                  <button
                    key={mode.label}
                    type="button"
                    onClick={() => setFannedOut(mode.id)}
                    aria-pressed={active}
                    className={`relative cursor-pointer rounded-full px-4 py-1.5 text-[10px] font-semibold tracking-[0.16em] uppercase transition-colors ${
                      active ? "text-black" : "text-white/60 hover:text-white"
                    }`}
                  >
                    {active && (
                      <motion.span
                        layoutId={`specModePill-${product.id}`}
                        transition={{ type: "spring", stiffness: 420, damping: 32 }}
                        className="absolute inset-0 rounded-full"
                        style={{ backgroundColor: product.accent }}
                      />
                    )}
                    <span className="relative z-10">{mode.label}</span>
                  </button>
                );
              })}
            </div>

            <div className="hidden items-center gap-1.5 sm:flex">
              <motion.button
                type="button"
                whileHover={{ scale: 1.07 }}
                whileTap={{ scale: 0.92 }}
                onClick={() => stepSpec(-1)}
                aria-label="Previous specification layer"
                className="flex h-9 w-9 cursor-pointer items-center justify-center rounded-full border border-white/14 bg-white/[0.04] text-white/80 transition-colors hover:border-white/30 hover:bg-white/[0.1] hover:text-white"
              >
                <LineArrowLeftIcon className="h-3.5 w-3.5" />
              </motion.button>
              <motion.button
                type="button"
                whileHover={{ scale: 1.07 }}
                whileTap={{ scale: 0.92 }}
                onClick={() => stepSpec(1)}
                aria-label="Next specification layer"
                className="flex h-9 w-9 cursor-pointer items-center justify-center rounded-full border border-white/14 bg-white/[0.04] text-white/80 transition-colors hover:border-white/30 hover:bg-white/[0.1] hover:text-white"
              >
                <LineArrowRightIcon className="h-3.5 w-3.5" />
              </motion.button>
            </div>
          </motion.div>
        </div>

        {/* Main 3D Split Stage: Equal-height Stacked Sapphire Spec Deck (left) + Live 3D Specimen Vitrine (right) */}
        <div className="mt-9 grid gap-5 lg:grid-cols-12">
          {/* LEFT: Interactive 3D Layered Glass Spec Deck */}
          <div className="flex flex-col gap-3.5 lg:col-span-7 lg:h-[468px]">
            <div
              ref={deckStageRef}
              onMouseMove={onDeckMove}
              onMouseLeave={onDeckLeave}
              style={{ perspective: "1450px" }}
              className="relative min-h-[360px] w-full flex-1"
            >
              <motion.div
                style={{
                  rotateX: prefersReduced ? 0 : deckRotX,
                  rotateY: prefersReduced ? 0 : deckRotY,
                  transformStyle: "preserve-3d",
                }}
                className="relative h-full w-full"
              >
                {fannedOut ? (
                  /* Exploded 3D 2x2 Architectural Grid locked to exact same height as 3D Stack */
                  <div
                    className="grid h-full gap-3.5 sm:grid-cols-2 sm:grid-rows-2"
                    style={{ transformStyle: "preserve-3d" }}
                  >
                    {specs.map((spec, idx) => {
                      const isActive = idx === activeSpecIdx;
                      return (
                        <motion.button
                          key={spec.label}
                          layout
                          type="button"
                          onClick={() => setActiveSpecIdx(idx)}
                          initial={prefersReduced ? { opacity: 0 } : { opacity: 0, z: -80, rotateX: 18, scale: 0.92 }}
                          animate={{
                            opacity: 1,
                            z: isActive ? 42 : 12,
                            rotateX: 0,
                            scale: isActive ? 1.02 : 0.99,
                          }}
                          whileHover={prefersReduced ? undefined : { z: 54, scale: 1.03 }}
                          transition={{ type: "spring", stiffness: 260, damping: 24, delay: idx * 0.04 }}
                          className={`group relative flex cursor-pointer flex-col justify-between rounded-2xl border p-4.5 text-left transition-colors ${
                            isActive
                              ? "border-white/30 bg-[#0d0d13]/95"
                              : "border-white/12 bg-[#08080c]/88 hover:border-white/24"
                          }`}
                          style={{
                            transformStyle: "preserve-3d",
                            boxShadow: isActive
                              ? `0 28px 65px rgba(0,0,0,0.78), 0 0 36px ${product.accent}24`
                              : "0 18px 42px rgba(0,0,0,0.58)",
                          }}
                        >
                          <div
                            aria-hidden="true"
                            className="pointer-events-none absolute inset-0 overflow-hidden rounded-2xl"
                          >
                            <div
                              className="absolute inset-0 opacity-[0.055]"
                              style={{
                                backgroundImage:
                                  "linear-gradient(135deg, rgba(255,255,255,0.5) 1px, transparent 1px)",
                                backgroundSize: "18px 18px",
                              }}
                            />
                            {isActive && (
                              <div
                                className="absolute -right-8 -top-8 h-28 w-28 rounded-full opacity-28 blur-2xl"
                                style={{ backgroundColor: product.accent }}
                              />
                            )}
                          </div>

                          <div className="relative z-10 flex items-center justify-between" style={{ transform: "translateZ(20px)" }}>
                            <span
                              className="tabular-mono text-[10px] font-medium tracking-[0.22em]"
                              style={{ color: product.accent }}
                            >
                              0{idx + 1} / 0{specs.length}
                            </span>
                            <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-white/12 bg-white/[0.04]">
                              <SpecProceduralIcon icon={spec.icon} className="h-4.5 w-4.5" color={product.accent} />
                            </div>
                          </div>

                          <div className="relative z-10 mt-auto pt-3" style={{ transform: "translateZ(28px)" }}>
                            <p className="text-[10px] font-medium tracking-[0.24em] text-white/46 uppercase">
                              {spec.label}
                            </p>
                            <p className="font-serif-display mt-1.5 text-3xl text-white">
                              {spec.value}
                            </p>
                            <p className="mt-1.5 text-xs leading-relaxed text-white/56">
                              {spec.detail}
                            </p>
                          </div>
                        </motion.button>
                      );
                    })}
                  </div>
                ) : (
                  /* Stacked Interactive 3D Sapphire Glass Deck (true real-time Z parallax!) */
                  <div className="relative h-full w-full" style={{ transformStyle: "preserve-3d" }}>
                    {specs.map((spec, idx) => {
                      const offset = (idx - activeSpecIdx + specs.length) % specs.length;
                      const isFront = offset === 0;
                      const zVal = 36 - offset * 44;
                      const yVal = offset * (isNarrow ? 10 : 12);
                      const xVal = offset * (isNarrow ? 8 : 14);
                      const scaleVal = 1 - offset * 0.048;
                      const rotYVal = offset * -4.2;
                      const opacityVal = Math.max(0.32, 1 - offset * 0.21);

                      return (
                        <motion.div
                          key={spec.label}
                          role="button"
                          tabIndex={0}
                          onClick={() => (isFront ? stepSpec(1) : setActiveSpecIdx(idx))}
                          onKeyDown={(e) => {
                            if (e.key === "Enter" || e.key === " ") {
                              e.preventDefault();
                              isFront ? stepSpec(1) : setActiveSpecIdx(idx);
                            }
                          }}
                          initial={false}
                          animate={{
                            x: prefersReduced ? 0 : xVal,
                            y: yVal,
                            z: prefersReduced ? 0 : zVal,
                            scale: scaleVal,
                            rotateY: prefersReduced ? 0 : rotYVal,
                            opacity: opacityVal,
                          }}
                          whileHover={
                            !isFront && !prefersReduced
                              ? { y: yVal - 10, x: xVal + 8, opacity: Math.min(1, opacityVal + 0.16) }
                              : undefined
                          }
                          transition={{ type: "spring", stiffness: 250, damping: 25, mass: 0.7 }}
                          style={{
                            zIndex: specs.length - offset,
                            transformStyle: "preserve-3d",
                            boxShadow: isFront
                              ? `0 34px 85px rgba(0,0,0,0.85), 0 0 48px ${product.accent}24`
                              : "0 20px 50px rgba(0,0,0,0.7)",
                          }}
                          className={`group absolute left-0 right-6 top-0 bottom-7 flex cursor-pointer flex-col justify-between rounded-3xl border p-5 transition-colors sm:right-10 sm:p-7 ${
                            isFront
                              ? "border-white/24 bg-[#0a0a10]"
                              : "border-white/10 bg-[#07070c]"
                          }`}
                        >
                          {/* Clipped subtle glass grid & glowing orb */}
                          <div
                            aria-hidden="true"
                            className="pointer-events-none absolute inset-0 overflow-hidden rounded-3xl"
                          >
                            <div
                              className="absolute inset-0 opacity-[0.06]"
                              style={{
                                backgroundImage:
                                  "linear-gradient(to right, rgba(255,255,255,0.5) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.5) 1px, transparent 1px)",
                                backgroundSize: "34px 34px",
                              }}
                            />
                            <motion.div
                              animate={{
                                opacity: isFront ? 0.3 : 0.08,
                                scale: isFront ? 1.05 : 0.85,
                              }}
                              transition={{ duration: 0.5 }}
                              className="absolute -right-14 -top-14 h-56 w-56 rounded-full blur-3xl"
                              style={{ backgroundColor: product.accent }}
                            />
                          </div>

                          {/* Corner reticle ticks */}
                          <span
                            aria-hidden="true"
                            className="pointer-events-none absolute left-4 top-4 h-3 w-3 border-l border-t border-white/28"
                            style={{ transform: "translateZ(14px)" }}
                          />
                          <span
                            aria-hidden="true"
                            className="pointer-events-none absolute bottom-4 right-4 h-3 w-3 border-b border-r border-white/28"
                            style={{ transform: "translateZ(14px)" }}
                          />

                          {/* Floating Top Layer */}
                          <div
                            className="relative z-10 flex items-center justify-between"
                            style={{ transformStyle: "preserve-3d" }}
                          >
                            <div
                              className="inline-flex min-w-0 items-center gap-2 sm:gap-3"
                              style={{ transform: "translateZ(26px)" }}
                            >
                              <span
                                className="tabular-mono shrink-0 rounded-full border px-2.5 py-1 text-[10px] font-medium tracking-[0.2em] sm:px-3 sm:tracking-[0.22em]"
                                style={{
                                  borderColor: `${product.accent}44`,
                                  color: product.accent,
                                  backgroundColor: `${product.accent}12`,
                                }}
                              >
                                LAYER 0{idx + 1}
                              </span>
                              <span className="truncate text-[10px] tracking-[0.18em] text-white/44 uppercase sm:tracking-[0.22em]">
                                {spec.label}
                              </span>
                            </div>

                            <div className="shrink-0" style={{ transform: "translateZ(46px)", transformStyle: "preserve-3d" }}>
                              <motion.div
                                animate={
                                  isFront && !prefersReduced
                                    ? { rotateY: [-14, 14, -14], rotateX: [7, -7, 7], y: [0, -3, 0] }
                                    : { rotateY: 0, rotateX: 0, y: 0 }
                                }
                                transition={
                                  isFront
                                    ? { duration: 6.5, repeat: Infinity, ease: "easeInOut" }
                                    : { duration: 0.4 }
                                }
                                className="flex h-11 w-11 items-center justify-center rounded-2xl border border-white/16 bg-white/[0.045] shadow-[0_14px_30px_rgba(0,0,0,0.55)] sm:h-13 sm:w-13"
                              >
                                <SpecProceduralIcon
                                  icon={spec.icon}
                                  className="h-5 w-5 sm:h-6 sm:w-6"
                                  color={product.accent}
                                />
                              </motion.div>
                            </div>
                          </div>

                          {/* Floating Hero Metric Value */}
                          <div
                            className={`relative z-10 my-auto py-4 transition-opacity duration-300 ${
                              isFront ? "opacity-100" : "opacity-0"
                            }`}
                            style={{ transformStyle: "preserve-3d" }}
                          >
                            <p
                              className="font-serif-display text-[clamp(2.35rem,9vw,4.35rem)] leading-[0.98] text-white drop-shadow-[0_12px_26px_rgba(0,0,0,0.72)] sm:text-[clamp(2.8rem,5vw,4.35rem)]"
                              style={{ transform: "translateZ(50px)" }}
                            >
                              {spec.value}
                            </p>
                            <p
                              className="mt-3 max-w-md text-sm leading-relaxed font-light text-white/66"
                              style={{ transform: "translateZ(26px)" }}
                            >
                              {spec.detail}
                            </p>
                          </div>

                          {/* Bottom Bar */}
                          <div
                            className="relative z-10 flex items-center justify-between gap-4 border-t border-white/10 pt-4"
                            style={{ transform: "translateZ(22px)" }}
                          >
                            <span className="truncate text-[10px] tracking-[0.18em] text-white/44 uppercase sm:tracking-[0.22em]">
                              {isFront ? "Click card for next layer" : "Click to bring forward"}
                            </span>
                            <div className="flex shrink-0 items-center gap-2">
                              <span className="tabular-mono text-[10px] text-white/55">
                                {Math.round(70 + idx * 9)}%
                              </span>
                              <div className="h-1 w-14 overflow-hidden rounded-full bg-white/10 sm:w-20">
                                <motion.div
                                  initial={{ scaleX: 0 }}
                                  animate={{ scaleX: isFront ? 0.7 + idx * 0.09 : 0.25 }}
                                  transition={{ duration: 0.65, ease: [0.22, 1, 0.36, 1] }}
                                  style={{
                                    transformOrigin: "left",
                                    background: `linear-gradient(90deg, ${product.accent}, ${product.accentSecondary})`,
                                  }}
                                  className="h-full w-full rounded-full"
                                />
                              </div>
                            </div>
                          </div>
                        </motion.div>
                      );
                    })}
                  </div>
                )}
              </motion.div>
            </div>

            {/* Interactive Numbered Index Strip beneath deck */}
            <div className="grid shrink-0 grid-cols-2 gap-2.5 sm:grid-cols-4">
              {specs.map((spec, idx) => {
                const active = idx === activeSpecIdx;
                return (
                  <button
                    key={spec.label}
                    type="button"
                    onClick={() => setActiveSpecIdx(idx)}
                    className={`relative cursor-pointer overflow-hidden rounded-xl border px-3.5 py-2.5 text-left transition-colors ${
                      active
                        ? "border-white/28 bg-white/[0.07] text-white"
                        : "border-white/8 bg-white/[0.02] text-white/52 hover:border-white/18 hover:text-white/85"
                    }`}
                  >
                    {active && (
                      <motion.span
                        layoutId={`activeSpecTabLine-${product.id}`}
                        transition={{ type: "spring", stiffness: 420, damping: 32 }}
                        className="absolute inset-x-0 bottom-0 h-[2px]"
                        style={{ backgroundColor: product.accent }}
                      />
                    )}
                    <span
                      className="tabular-mono block truncate whitespace-nowrap text-[9px] tracking-[0.18em] uppercase"
                      style={{ color: active ? product.accent : undefined }}
                    >
                      0{idx + 1} &middot; {spec.label}
                    </span>
                    <span className="mt-0.5 block truncate text-xs font-medium">
                      {spec.value}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* RIGHT: Interactive Live 3D Specimen Vitrine (Matched exact height to Left deck + tabs!) */}
          <div className="flex flex-col lg:col-span-5 lg:h-[468px]">
            <div
              ref={specimenRef}
              onMouseMove={onSpecimenMove}
              onMouseLeave={onSpecimenLeave}
              style={{ perspective: "1200px" }}
              className="flex h-full flex-col"
            >
              <motion.div
                style={{
                  rotateX: prefersReduced ? 0 : specRotX,
                  rotateY: prefersReduced ? 0 : specRotY,
                  transformStyle: "preserve-3d",
                }}
                className="relative flex h-full flex-col gap-4 rounded-3xl border border-white/14 bg-[#07070b]/92 p-5 shadow-[0_32px_90px_rgba(0,0,0,0.82)] will-change-transform sm:p-6"
              >
                {/* Clipped dynamic radial glare & subtle grid */}
                <div
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-0 overflow-hidden rounded-3xl"
                >
                  <motion.div
                    style={{ opacity: specSmoothGlare, background: specGlareBg }}
                    className="absolute inset-0 mix-blend-screen"
                  />
                  <div
                    className="absolute left-1/2 top-1/2 h-60 w-60 -translate-x-1/2 -translate-y-1/2 rounded-full opacity-20 blur-3xl"
                    style={{ backgroundColor: product.accent }}
                  />
                </div>

                {/* Top Vitrine Header + Assembled/Exploded Toggle */}
                <div
                  className="relative z-10 flex shrink-0 items-center justify-between gap-3"
                  style={{ transform: "translateZ(28px)" }}
                >
                  <div>
                    <p className="text-[10px] tracking-[0.24em] text-white/46 uppercase">
                      Private Client Allocation
                    </p>
                    <p className="font-serif-display mt-0.5 text-3xl text-white">
                      {product.priceLabel}
                    </p>
                  </div>
                  <motion.button
                    type="button"
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.94 }}
                    onClick={() => setExplodedPreview((v) => !v)}
                    aria-pressed={explodedPreview}
                    className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-white/16 bg-black/60 px-3.5 py-1.5 text-[10px] font-medium tracking-[0.16em] text-white/85 uppercase backdrop-blur-md transition-colors hover:border-white/35"
                  >
                    <ExplodedPlanesIcon className="h-3.5 w-3.5" color={product.accent} />
                    <span>{explodedPreview ? "Exploded" : "Assembled"}</span>
                  </motion.button>
                </div>

                {/* Floating 3D Product Specimen Image — stretches cleanly to fill balanced middle height */}
                <div
                  className="relative z-10 flex min-h-[210px] w-full flex-1 items-center justify-center overflow-hidden rounded-2xl border border-white/8 bg-black/80"
                  style={{ transform: "translateZ(36px)", transformStyle: "preserve-3d" }}
                >
                  <img
                    src={heroSrc}
                    alt={`${product.brand} assembled view`}
                    loading="lazy"
                    decoding="async"
                    draggable={false}
                    className={`absolute inset-0 h-full w-full object-cover transition-all duration-700 ${
                      explodedPreview ? "scale-105 opacity-0" : "scale-100 opacity-100"
                    }`}
                  />
                  <img
                    src={explodedSrc}
                    alt={`${product.brand} exploded view`}
                    loading="lazy"
                    decoding="async"
                    draggable={false}
                    className={`absolute inset-0 h-full w-full object-cover transition-all duration-700 ${
                      explodedPreview ? "scale-105 opacity-100" : "scale-95 opacity-0"
                    }`}
                  />

                  {/* Live synced floating callout badge popping out in front of photo */}
                  <div
                    className="pointer-events-none absolute bottom-3 left-3"
                    style={{ transform: "translateZ(28px)", transformStyle: "preserve-3d" }}
                  >
                    <AnimatePresence mode="wait">
                      <motion.div
                        key={activeSpec.label}
                        initial={{ opacity: 0, y: 8, scale: 0.94 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: -8, scale: 0.94 }}
                        transition={{ duration: 0.25 }}
                        className="flex items-center gap-2 rounded-full border border-white/16 bg-black/82 px-3 py-1.5 backdrop-blur-md"
                      >
                        <SpecProceduralIcon icon={activeSpec.icon} className="h-3.5 w-3.5" color={product.accent} />
                        <span className="text-[10px] tracking-[0.14em] text-white/90 uppercase">
                          {activeSpec.label}: <strong className="font-semibold text-white">{activeSpec.value}</strong>
                        </span>
                      </motion.div>
                    </AnimatePresence>
                  </div>
                </div>

                {/* Bottom Action Bar — consistent single-line caption across all 4 products */}
                <div className="relative z-10 flex shrink-0 flex-col gap-3" style={{ transform: "translateZ(30px)" }}>
                  <p className="truncate text-xs leading-relaxed font-light text-white/56">
                    {product.leadTime} &middot; {product.edition}
                  </p>
                  <div className="flex flex-wrap gap-2.5">
                    <motion.button
                      type="button"
                      whileHover={{ y: -2, scale: 1.03 }}
                      whileTap={{ scale: 0.96 }}
                      onClick={onOpenInquiry}
                      className="btn-sheen inline-flex flex-1 cursor-pointer items-center justify-center gap-2 rounded-full px-5 py-2.5 text-[11px] font-semibold tracking-[0.16em] text-black uppercase"
                      style={{
                        backgroundColor: product.accent,
                        boxShadow: `0 0 26px ${product.accentSoft}`,
                      }}
                    >
                      <BoutiqueBagIcon className="h-3.5 w-3.5" color="#050506" />
                      <span>Reserve Piece</span>
                    </motion.button>
                    <motion.button
                      type="button"
                      whileHover={{ y: -2 }}
                      whileTap={{ scale: 0.96 }}
                      onClick={onReplayTop}
                      className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-white/14 bg-white/[0.04] px-4 py-2.5 text-[11px] font-medium tracking-[0.14em] text-white/85 uppercase transition-colors hover:border-white/30 hover:bg-white/[0.09]"
                    >
                      <LineArrowUpIcon className="h-3.5 w-3.5" />
                      <span>Top</span>
                    </motion.button>
                  </div>
                </div>
              </motion.div>
            </div>
          </div>
        </div>

        {/* BOTTOM: Balanced Component-by-Component Materials & Craft Breakdown */}
        <motion.div
          initial={{ opacity: 0, y: 26 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.2 }}
          transition={{ duration: 0.65, ease: [0.22, 1, 0.36, 1] }}
          className="relative mt-5 overflow-hidden rounded-3xl border border-white/12 bg-[#07070b]/90 p-5 sm:p-6"
        >
          <motion.div
            aria-hidden="true"
            animate={{
              background: `radial-gradient(ellipse 46% 90% at 86% 45%, ${currentSwatch.color}1c, transparent 70%)`,
            }}
            transition={{ duration: 0.6 }}
            className="pointer-events-none absolute inset-0"
          />

          <div className="relative z-10 flex flex-col gap-5">
            {/* Section Title */}
            <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-end">
              <div>
                <p
                  className="text-[10px] font-medium tracking-[0.24em] uppercase"
                  style={{ color: product.accent }}
                >
                  Materials &amp; Craft
                </p>
                <h3 className="font-serif-display mt-1.5 text-2xl text-white sm:text-3xl">
                  What every piece is made from.
                </h3>
              </div>
              <p className="text-xs font-light text-white/48">
                Select a material below to see exactly where it is used
              </p>
            </div>

            <div className="grid gap-5 lg:grid-cols-12 lg:items-stretch">
              {/* Left: Readable Material List (Full name + exact part it belongs to) */}
              <div
                className="flex flex-col justify-between gap-2 lg:col-span-6"
                role="radiogroup"
                aria-label="Piece materials and finishes"
              >
                {product.swatches.map((sw, idx) => {
                  const active = idx === selectedSwatch;
                  return (
                    <motion.button
                      key={sw.name}
                      type="button"
                      role="radio"
                      aria-checked={active}
                      whileHover={prefersReduced ? undefined : { x: 4 }}
                      whileTap={{ scale: 0.99 }}
                      onClick={() => setSelectedSwatch(idx)}
                      className={`group relative flex cursor-pointer items-center gap-3.5 overflow-hidden rounded-2xl border px-4 py-2.5 text-left transition-colors ${
                        active
                          ? "border-white/30 bg-white/[0.08]"
                          : "border-white/8 bg-white/[0.025] hover:border-white/20 hover:bg-white/[0.05]"
                      }`}
                    >
                      {active && (
                        <motion.span
                          layoutId={`labSwatchBar-${product.id}`}
                          transition={{ type: "spring", stiffness: 420, damping: 30 }}
                          className="absolute inset-y-2 left-0 w-[3px] rounded-full"
                          style={{ backgroundColor: sw.border ?? sw.color }}
                        />
                      )}

                      {/* Clean subtle material hairline indicator + pure typography (no icon) */}
                      <span
                        aria-hidden="true"
                        className="h-2.5 w-2.5 shrink-0 rounded-full"
                        style={{
                          backgroundColor: sw.color,
                          border: sw.border ? `1px solid ${sw.border}` : "1px solid rgba(255,255,255,0.2)",
                          boxShadow: active ? `0 0 10px ${sw.color}90` : undefined,
                        }}
                      />

                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-medium text-white">
                          {sw.name}
                        </p>
                        <p className="truncate text-xs font-light text-white/52">
                          {sw.finish}
                        </p>
                      </div>

                      <span className="tabular-mono shrink-0 text-[10px] tracking-[0.16em] text-white/35 uppercase">
                        0{idx + 1}
                      </span>
                    </motion.button>
                  );
                })}
              </div>

              {/* Right: Plain-English Material Breakdown Card — vertically balanced with zero dead trough */}
              <div className="flex flex-col justify-between rounded-2xl border border-white/10 bg-black/45 p-5 sm:p-6 lg:col-span-6">
                <AnimatePresence mode="wait">
                  <motion.div
                    key={`${product.id}-${currentSwatch.name}`}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    transition={{ duration: 0.24 }}
                    className="my-auto flex flex-col gap-5"
                  >
                    <div>
                      <p
                        className="text-[10px] font-medium tracking-[0.22em] uppercase"
                        style={{ color: product.accent }}
                      >
                        Selected Material &middot; 0{selectedSwatch + 1} / 0{product.swatches.length}
                      </p>
                      <h4 className="font-serif-display mt-1 text-3xl text-white sm:text-4xl">
                        {currentSwatch.name}
                      </h4>
                      <span
                        aria-hidden="true"
                        className="mt-3 block h-[2px] w-14 rounded-full"
                        style={{
                          backgroundColor: currentSwatch.border ?? currentSwatch.color,
                          boxShadow: `0 0 14px ${currentSwatch.color}66`,
                        }}
                      />
                    </div>

                    <div className="space-y-4 border-t border-white/10 pt-4">
                      <div>
                        <p className="text-[10px] font-medium tracking-[0.22em] text-white/42 uppercase">
                          Where It&rsquo;s Used
                        </p>
                        <p className="mt-1 text-sm leading-relaxed text-white/88">
                          {currentSwatch.usedOn}
                        </p>
                      </div>
                      <div>
                        <p className="text-[10px] font-medium tracking-[0.22em] text-white/42 uppercase">
                          Finish &amp; Purpose
                        </p>
                        <p className="mt-1 text-sm leading-relaxed font-light text-white/62">
                          {currentSwatch.detail}
                        </p>
                      </div>
                    </div>
                  </motion.div>
                </AnimatePresence>

                <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-4 text-xs text-white/50">
                  <span>
                    Individually numbered &middot; Certificate &amp; presentation case included
                  </span>
                  <motion.button
                    type="button"
                    whileHover={{ x: 3 }}
                    whileTap={{ scale: 0.96 }}
                    onClick={onNextProduct}
                    className="inline-flex cursor-pointer items-center gap-1.5 font-medium tracking-[0.14em] uppercase transition-colors hover:text-white"
                    style={{ color: product.accent }}
                  >
                    <span>Next Piece</span>
                    <LineArrowRightIcon className="h-3.5 w-3.5" />
                  </motion.button>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
