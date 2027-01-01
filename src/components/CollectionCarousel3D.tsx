import { useCallback, useEffect, useRef, useState } from "react";
import useEmblaCarousel from "embla-carousel-react";
import type { EmblaCarouselType, EmblaEventType } from "embla-carousel";
import { AnimatePresence, motion } from "motion/react";
import { PRODUCT_MAP, type ProductId } from "../data/products";
import { TiltCard3D } from "./TiltCard3D";
import {
  DiagonalArrowIcon,
  ExplodedPlanesIcon,
  LineArrowLeftIcon,
  LineArrowRightIcon,
  OrbitDragIcon,
  ProductCategoryIcon,
} from "./LuxuryIcons";

interface CarouselSlide {
  key: string;
  productId: ProductId;
  badge: string;
  modeLabel: string;
  title: string;
  subtitle: string;
  primaryFrame: number;
  hoverFrame: number;
  targetProgress: number;
  accent: string;
  accentGlow: string;
  priceLabel: string;
}

const SLIDES: CarouselSlide[] = [
  {
    key: "watch",
    productId: "watch",
    badge: "Watch",
    modeLabel: "Haute Horlogerie",
    title: "CALIBER S-01",
    subtitle: "Openworked automatic in brushed titanium & 18k rose gold",
    primaryFrame: 1,
    hoverFrame: 54,
    targetProgress: 0,
    accent: PRODUCT_MAP.watch.accent,
    accentGlow: PRODUCT_MAP.watch.accentGlow,
    priceLabel: PRODUCT_MAP.watch.priceLabel,
  },
  {
    key: "jewelry",
    productId: "jewelry",
    badge: "Ring",
    modeLabel: "Haute Joaillerie",
    title: "MAISON LUMIÈRE",
    subtitle: "18k & 22k yellow gold cathedral solitaire halo ring",
    primaryFrame: 1,
    hoverFrame: 54,
    targetProgress: 0,
    accent: PRODUCT_MAP.jewelry.accent,
    accentGlow: PRODUCT_MAP.jewelry.accentGlow,
    priceLabel: PRODUCT_MAP.jewelry.priceLabel,
  },
  {
    key: "pendant",
    productId: "pendant",
    badge: "Pendant",
    modeLabel: "Haute Joaillerie",
    title: "MAISON CÉLESTE",
    subtitle: "Royal Ceylon pear sapphire suspended in open-wire Platinum 950",
    primaryFrame: 1,
    hoverFrame: 54,
    targetProgress: 0,
    accent: PRODUCT_MAP.pendant.accent,
    accentGlow: PRODUCT_MAP.pendant.accentGlow,
    priceLabel: PRODUCT_MAP.pendant.priceLabel,
  },
  {
    key: "perfume",
    productId: "perfume",
    badge: "Perfume",
    modeLabel: "Haute Parfumerie",
    title: "NOIR D'OR",
    subtitle: "N° 04 Eau de Parfum in 40-flute leaded crystal & piano obsidian",
    primaryFrame: 1,
    hoverFrame: 56,
    targetProgress: 0,
    accent: PRODUCT_MAP.perfume.accent,
    accentGlow: PRODUCT_MAP.perfume.accentGlow,
    priceLabel: PRODUCT_MAP.perfume.priceLabel,
  },
];

interface CollectionCarousel3DProps {
  activeId: ProductId;
  onSelect: (id: ProductId, targetProgress?: number) => void;
}

const AUTO_SPIN_PX_PER_SEC = 52;

function pad4(n: number) {
  return String(n).padStart(4, "0");
}

function clamp(v: number, lo: number, hi: number) {
  return Math.max(lo, Math.min(hi, v));
}

function getClosestSnapIndex(api: EmblaCarouselType): number {
  const progress = api.scrollProgress();
  const snaps = api.scrollSnapList();
  let bestIdx = 0;
  let bestDist = Infinity;
  for (let i = 0; i < snaps.length; i++) {
    let d = Math.abs(snaps[i] - progress);
    if (d > 0.5) d = 1 - d;
    if (d < bestDist) {
      bestDist = d;
      bestIdx = i;
    }
  }
  return bestIdx;
}

export function CollectionCarousel3D({ activeId, onSelect }: CollectionCarousel3DProps) {
  const [emblaRef, emblaApi] = useEmblaCarousel({
    loop: true,
    align: "center",
    skipSnaps: false,
    dragFree: false,
  });

  const sectionRef = useRef<HTMLElement>(null);
  const slideNodesRef = useRef<(HTMLDivElement | null)[]>([]);
  const lastSnapRef = useRef(0);
  const wasSpinningOnDownRef = useRef(false);
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [hoveredKey, setHoveredKey] = useState<string | null>(null);
  const [isInView, setIsInView] = useState(false);
  const [isTouchOnly, setIsTouchOnly] = useState(() =>
    typeof window !== "undefined"
      ? window.matchMedia("(hover: none) and (pointer: coarse)").matches
      : false,
  );
  const [isSpinning, setIsSpinning] = useState(() => {
    if (typeof window === "undefined") return true;
    return !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  });
  const spinningRef = useRef(isSpinning);

  useEffect(() => {
    const mq = window.matchMedia("(hover: none) and (pointer: coarse)");
    const sync = () => setIsTouchOnly(mq.matches);
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);

  // Pause carousel RAF auto-spin completely while scrolled offscreen (frees CPU/GPU for hero canvas)
  useEffect(() => {
    const el = sectionRef.current;
    if (!el || typeof IntersectionObserver === "undefined") {
      setIsInView(true);
      return;
    }
    const io = new IntersectionObserver(
      ([entry]) => setIsInView(entry.isIntersecting),
      { rootMargin: "120px 0px" },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  const stopSpin = useCallback(() => {
    if (!spinningRef.current) return;
    spinningRef.current = false;
    setIsSpinning(false);
  }, []);

  const startSpin = useCallback(() => {
    if (spinningRef.current) return;
    spinningRef.current = true;
    setIsSpinning(true);
  }, []);

  const activeSlide = SLIDES[selectedIndex] ?? SLIDES[0];

  // Continuous 3D Coverflow perspective tween synced directly to Embla's scroll engine
  const tween3D = useCallback((api: EmblaCarouselType, eventName?: EmblaEventType) => {
    const engine = api.internalEngine();
    const scrollProgress = api.scrollProgress();
    const slidesInView = api.slidesInView();
    const isScrollEvent = eventName === "scroll";

    api.scrollSnapList().forEach((scrollSnap, snapIndex) => {
      let diffToTarget = scrollSnap - scrollProgress;
      const slidesInSnap = engine.slideRegistry[snapIndex];

      slidesInSnap.forEach((slideIndex) => {
        if (isScrollEvent && !slidesInView.includes(slideIndex)) return;

        if (engine.options.loop) {
          engine.slideLooper.loopPoints.forEach((loopItem) => {
            const target = loopItem.target();
            if (slideIndex === loopItem.index && target !== 0) {
              const sign = Math.sign(target);
              if (sign === -1) diffToTarget = scrollSnap - (1 + scrollProgress);
              if (sign === 1) diffToTarget = scrollSnap + (1 - scrollProgress);
            }
          });
        }

        const node = slideNodesRef.current[slideIndex];
        if (!node) return;

        // Normalize distance roughly to [-1.6, 1.6] across visible neighbors
        const dist = clamp(diffToTarget * 2.6, -1.65, 1.65);
        const absDist = Math.abs(dist);

        const rotateY = clamp(dist * -28, -38, 38);
        const scale = clamp(1 - absDist * 0.145, 0.76, 1);
        const translateZ = -absDist * 135;
        const translateX = dist * -24;
        const opacity = clamp(1 - absDist * 0.36, 0.32, 1);
        const blur =
          !isTouchOnly && absDist > 0.65 ? Math.min(2.2, (absDist - 0.65) * 2.0) : 0;

        node.style.transform = `perspective(1200px) translateX(${translateX.toFixed(1)}px) translateZ(${translateZ.toFixed(1)}px) rotateY(${rotateY.toFixed(2)}deg) scale(${scale.toFixed(4)})`;
        node.style.opacity = opacity.toFixed(3);
        node.style.zIndex = String(Math.round(50 - absDist * 20));
        node.style.filter = blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : "none";
      });
    });
  }, [isTouchOnly]);

  useEffect(() => {
    if (!emblaApi) return;

    const onSelectSnap = () => {
      const snap = emblaApi.selectedScrollSnap();
      lastSnapRef.current = snap;
      setSelectedIndex(snap);
    };

    const onPointerDown = () => {
      wasSpinningOnDownRef.current = spinningRef.current;
      stopSpin();
    };

    tween3D(emblaApi);
    onSelectSnap();

    emblaApi.on("reInit", tween3D);
    emblaApi.on("scroll", tween3D);
    emblaApi.on("slideFocus", tween3D);
    emblaApi.on("select", onSelectSnap);
    emblaApi.on("reInit", onSelectSnap);
    emblaApi.on("pointerDown", onPointerDown);

    return () => {
      emblaApi.off("reInit", tween3D);
      emblaApi.off("scroll", tween3D);
      emblaApi.off("slideFocus", tween3D);
      emblaApi.off("select", onSelectSnap);
      emblaApi.off("reInit", onSelectSnap);
      emblaApi.off("pointerDown", onPointerDown);
    };
  }, [emblaApi, tween3D, stopSpin]);

  // Continuous smooth 3D wheel auto-spin until user drags or clicks (paused while offscreen)
  useEffect(() => {
    if (!emblaApi || !isSpinning || !isInView) return;

    let rafId = 0;
    let lastTime = performance.now();

    const tick = (now: number) => {
      if (!spinningRef.current) return;
      const dt = Math.min(0.05, Math.max(0, (now - lastTime) / 1000));
      lastTime = now;

      const engine = emblaApi.internalEngine();
      // Yield cleanly while dragging or finishing a programmed scrollTo glide
      if (!engine.dragHandler.pointerDown() && engine.scrollBody.settled()) {
        const dx = -AUTO_SPIN_PX_PER_SEC * dt;
        engine.location.add(dx);
        engine.offsetLocation.set(engine.location.get());
        engine.previousLocation.set(engine.location.get());
        engine.target.set(engine.location.get());

        if (engine.options.loop && engine.slideLooper.canLoop()) {
          engine.scrollLooper.loop(-1);
          engine.slideLooper.loop();
        }

        engine.translate.to(engine.location.get());
        tween3D(emblaApi);

        const closest = getClosestSnapIndex(emblaApi);
        if (closest !== lastSnapRef.current) {
          lastSnapRef.current = closest;
          engine.index.set(closest);
          setSelectedIndex(closest);
        }
      }

      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafId);
  }, [emblaApi, isInView, isSpinning, tween3D]);

  // Gently center the carousel on the currently active piece when switched from navbar
  useEffect(() => {
    if (!emblaApi) return;
    const matchIdx = SLIDES.findIndex(
      (s) => s.productId === activeId && s.targetProgress === 0
    );
    if (matchIdx !== -1 && matchIdx !== emblaApi.selectedScrollSnap()) {
      emblaApi.scrollTo(matchIdx);
    }
  }, [activeId, emblaApi]);

  const scrollPrev = useCallback(() => {
    stopSpin();
    emblaApi?.scrollPrev();
  }, [emblaApi, stopSpin]);

  const scrollNext = useCallback(() => {
    stopSpin();
    emblaApi?.scrollNext();
  }, [emblaApi, stopSpin]);

  return (
    <section
      ref={sectionRef}
      id="catalog"
      className="relative z-20 overflow-hidden border-t border-white/10 bg-black/68 py-24 sm:py-28"
    >
      {/* Dynamic ambient aura synced to centered carousel card */}
      <motion.div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 transition-opacity duration-700"
        animate={{
          background: `radial-gradient(ellipse 52% 46% at 50% 56%, ${activeSlide.accentGlow}, transparent 72%)`,
        }}
        transition={{ duration: 0.7, ease: "easeOut" }}
      />

      <div className="relative mx-auto max-w-[1440px]">
        {/* Header & carousel arrows */}
        <div className="mb-12 flex flex-col justify-between gap-6 px-5 sm:flex-row sm:items-end sm:px-8 lg:px-14">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.35 }}
            transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
          >
            <p
              className="mb-2 text-[11px] font-medium tracking-[0.28em] uppercase transition-colors duration-300"
              style={{ color: activeSlide.accent }}
            >
              Interactive 3D Catalog &middot; Embla Coverflow
            </p>
            <h2 className="font-serif-display text-[clamp(2.25rem,4.6vw,3.75rem)] leading-[1.02] font-normal text-white">
              Four sculptural studies.
            </h2>
          </motion.div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => (isSpinning ? stopSpin() : startSpin())}
              aria-pressed={isSpinning}
              className="hidden cursor-pointer items-center gap-2 rounded-full border border-white/10 bg-white/[0.03] px-3.5 py-2 text-[10px] tracking-[0.18em] text-white/60 uppercase transition-colors hover:border-white/25 hover:bg-white/[0.07] hover:text-white md:inline-flex"
            >
              <OrbitDragIcon
                className={`h-3.5 w-3.5 ${isSpinning ? "animate-[spin_10s_linear_infinite]" : "opacity-55"}`}
                color={activeSlide.accent}
              />
              <span>{isSpinning ? "Spinning · Drag or click" : "Stopped · Spin"}</span>
            </button>

            <motion.button
              type="button"
              whileHover={{ scale: 1.07 }}
              whileTap={{ scale: 0.93 }}
              onClick={scrollPrev}
              aria-label="Previous 3D card"
              className="flex h-11 w-11 cursor-pointer items-center justify-center rounded-full border border-white/14 bg-white/[0.04] text-white/85 backdrop-blur-xl transition-colors hover:border-white/30 hover:bg-white/[0.1] hover:text-white"
            >
              <LineArrowLeftIcon className="h-4 w-4" />
            </motion.button>

            <motion.button
              type="button"
              whileHover={{ scale: 1.07 }}
              whileTap={{ scale: 0.93 }}
              onClick={scrollNext}
              aria-label="Next 3D card"
              className="flex h-11 w-11 cursor-pointer items-center justify-center rounded-full border border-white/14 bg-white/[0.04] text-white/85 backdrop-blur-xl transition-colors hover:border-white/30 hover:bg-white/[0.1] hover:text-white"
            >
              <LineArrowRightIcon className="h-4 w-4" />
            </motion.button>
          </div>
        </div>

        {/* Embla 3D Perspective Viewport */}
        <div
          ref={emblaRef}
          className="cursor-grab overflow-hidden py-8 active:cursor-grabbing"
          style={{ perspective: "1400px" }}
        >
          <div className="flex touch-pan-y select-none">
            {SLIDES.map((slide, idx) => {
              const product = PRODUCT_MAP[slide.productId];
              const isCentered = idx === selectedIndex;
              const isHovered = hoveredKey === slide.key;
              const isActivePiece = slide.productId === activeId;

              return (
                <div
                  key={slide.key}
                  className="min-w-0 shrink-0 grow-0 basis-[84%] px-2.5 sm:basis-[62%] md:basis-[50%] lg:basis-[44%] xl:basis-[40%]"
                >
                  <div
                    ref={(el) => {
                      slideNodesRef.current[idx] = el;
                    }}
                    className="h-full will-change-transform"
                    style={{ transformStyle: "preserve-3d" }}
                  >
                    <TiltCard3D
                      accentGlow={`${slide.accent}38`}
                      maxTilt={isCentered ? 11 : 6}
                      onHoverChange={(h) => setHoveredKey(h ? slide.key : null)}
                      className="rounded-3xl"
                    >
                      <div
                        role="button"
                        tabIndex={0}
                        onClick={() => {
                          if (wasSpinningOnDownRef.current) {
                            wasSpinningOnDownRef.current = false;
                            stopSpin();
                            emblaApi?.scrollTo(idx);
                            return;
                          }
                          stopSpin();
                          if (!isCentered && emblaApi) {
                            emblaApi.scrollTo(idx);
                          } else {
                            onSelect(slide.productId, slide.targetProgress);
                          }
                        }}
                        onKeyDown={(e) => {
                          if (e.key === "Enter" || e.key === " ") {
                            e.preventDefault();
                            stopSpin();
                            onSelect(slide.productId, slide.targetProgress);
                          }
                        }}
                        className={`group relative flex h-full cursor-pointer flex-col overflow-hidden rounded-3xl border bg-[#07070a] transition-colors duration-400 ${
                          isCentered
                            ? "border-white/24 shadow-[0_28px_80px_rgba(0,0,0,0.85)]"
                            : "border-white/10"
                        }`}
                        style={{
                          transformStyle: "preserve-3d",
                          boxShadow: isCentered
                            ? `0 28px 80px rgba(0,0,0,0.85), 0 0 55px ${slide.accentGlow}`
                            : undefined,
                        }}
                      >
                        {/* 3D Rendered Visual Stage */}
                        <div className="relative aspect-[16/10] w-full overflow-hidden bg-black">
                          <img
                            src={`${product.framePrefix}${pad4(slide.primaryFrame)}.webp`}
                            alt={`${slide.title} view`}
                            loading="lazy"
                            draggable={false}
                            className={`absolute inset-0 h-full w-full object-cover transition-all duration-700 ${
                              isHovered ? "scale-108 opacity-0" : "scale-100 opacity-100"
                            }`}
                          />
                          <img
                            src={`${product.framePrefix}${pad4(slide.hoverFrame)}.webp`}
                            alt={`${slide.title} alternate view`}
                            loading="lazy"
                            draggable={false}
                            className={`absolute inset-0 h-full w-full object-cover transition-all duration-700 ${
                              isHovered ? "scale-108 opacity-100" : "scale-100 opacity-0"
                            }`}
                          />
                          <div
                            aria-hidden="true"
                            className="pointer-events-none absolute inset-0 bg-gradient-to-t from-[#07070a] via-transparent to-black/25"
                          />

                          {/* Floating 3D top badges */}
                          <div
                            className="absolute left-4 top-4 flex items-center gap-2"
                            style={{ transform: "translateZ(26px)" }}
                          >
                            <span className="inline-flex items-center gap-1.5 rounded-full border border-white/14 bg-black/75 px-3 py-1 text-[10px] font-medium tracking-[0.18em] text-white/92 uppercase backdrop-blur-md">
                              <ProductCategoryIcon
                                id={slide.productId}
                                className="h-3 w-3"
                                color={slide.accent}
                              />
                              {isActivePiece && slide.targetProgress === 0
                                ? "Viewing"
                                : slide.badge}
                            </span>
                          </div>

                          <div
                            className="absolute right-4 top-4"
                            style={{ transform: "translateZ(26px)" }}
                          >
                            <span className="inline-flex items-center gap-1.5 rounded-full border border-white/12 bg-black/70 px-2.5 py-1 text-[10px] tracking-[0.14em] text-white/70 uppercase backdrop-blur-md">
                              <ExplodedPlanesIcon className="h-3 w-3" color={slide.accent} />
                              {isHovered ? "Unfolded" : "Assembled"}
                            </span>
                          </div>
                        </div>

                        {/* Floating 3D typography layer */}
                        <div
                          className="flex flex-1 flex-col justify-between p-6"
                          style={{ transform: "translateZ(20px)" }}
                        >
                          <div>
                            <p
                              className="text-[10px] font-medium tracking-[0.26em] uppercase"
                              style={{ color: slide.accent }}
                            >
                              {product.category}
                            </p>
                            <h3 className="font-serif-display mt-1.5 text-3xl text-white">
                              {slide.title}
                            </h3>
                            <p className="mt-2 text-[13px] leading-relaxed font-light text-white/60">
                              {slide.subtitle}
                            </p>
                          </div>

                          <div className="mt-6 flex items-center justify-between border-t border-white/10 pt-4">
                            <span className="text-xs font-medium text-white/80">
                              {slide.priceLabel}
                            </span>
                            <span
                              className="inline-flex items-center gap-1 text-[11px] font-semibold tracking-[0.15em] uppercase transition-transform duration-300 group-hover:translate-x-1"
                              style={{ color: slide.accent }}
                            >
                              {isCentered ? "Open Study" : "Focus"}
                              <DiagonalArrowIcon className="h-3.5 w-3.5" />
                            </span>
                          </div>
                        </div>
                      </div>
                    </TiltCard3D>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Bottom animated indicator dots + live slide caption */}
        <div className="mt-6 flex flex-col items-center justify-between gap-4 px-5 sm:flex-row sm:px-8 lg:px-14">
          <div className="flex items-center gap-2" role="tablist" aria-label="Carousel slides">
            {SLIDES.map((s, idx) => {
              const active = idx === selectedIndex;
              return (
                <button
                  key={s.key}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  aria-label={`Go to ${s.title}`}
                  onClick={() => {
                    stopSpin();
                    emblaApi?.scrollTo(idx);
                  }}
                  className="relative flex h-6 cursor-pointer items-center justify-center px-1"
                >
                  <span
                    className={`block h-1.5 rounded-full transition-all duration-300 ${
                      active ? "w-8" : "w-1.5 bg-white/25 hover:bg-white/50"
                    }`}
                    style={
                      active
                        ? {
                            backgroundColor: activeSlide.accent,
                            boxShadow: `0 0 12px ${activeSlide.accent}`,
                          }
                        : undefined
                    }
                  />
                </button>
              );
            })}
          </div>

          <AnimatePresence mode="wait">
            <motion.div
              key={activeSlide.key}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.24 }}
              className="flex items-center gap-3 text-xs text-white/60"
            >
              <span>
                <strong className="font-medium text-white">{activeSlide.title}</strong>
                <span className="mx-2 text-white/25">&mdash;</span>
                {activeSlide.modeLabel}
              </span>
              <motion.button
                type="button"
                whileHover={{ scale: 1.04 }}
                whileTap={{ scale: 0.96 }}
                onClick={() => {
                  stopSpin();
                  onSelect(activeSlide.productId, activeSlide.targetProgress);
                }}
                className="btn-sheen inline-flex cursor-pointer items-center gap-1.5 rounded-full px-4 py-1.5 text-[10px] font-semibold tracking-[0.16em] text-black uppercase"
                style={{ backgroundColor: activeSlide.accent }}
              >
                <span>Inspect</span>
                <DiagonalArrowIcon className="h-3 w-3" color="#050506" />
              </motion.button>
            </motion.div>
          </AnimatePresence>
        </div>
      </div>
    </section>
  );
}
