import { useCallback, useEffect, useRef, useState } from "react";
import { motion } from "motion/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useGSAP } from "@gsap/react";
import type { ProductShowcase, StoryBeat } from "../data/products";
import type { SequenceFrame } from "../hooks/useImageSequence";
import { LineArrowRightIcon, ScrollThreadIcon } from "./LuxuryIcons";

gsap.registerPlugin(ScrollTrigger, useGSAP);
ScrollTrigger.config({ ignoreMobileResize: true });

interface ScrollStageProps {
  product: ProductShowcase;
  images: SequenceFrame[];
  loaded: boolean[];
  loadedVersion: number;
  initialProgress?: number;
  jumpToken?: number;
  onAction: (action: NonNullable<StoryBeat["ctaAction"]>) => void;
}

function frameDimensions(frame: SequenceFrame | undefined): { w: number; h: number } {
  if (!frame) return { w: 0, h: 0 };
  if (typeof ImageBitmap !== "undefined" && frame instanceof ImageBitmap) {
    return { w: frame.width, h: frame.height };
  }
  const img = frame as HTMLImageElement;
  return { w: img.naturalWidth, h: img.naturalHeight };
}

function clamp(v: number, lo: number, hi: number) {
  return Math.max(lo, Math.min(hi, v));
}

export function ScrollStage({
  product,
  images,
  loaded,
  loadedVersion,
  initialProgress = 0,
  jumpToken = 0,
  onAction,
}: ScrollStageProps) {
  const trackRef = useRef<HTMLElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const imagesRef = useRef(images);
  const loadedRef = useRef(loaded);
  imagesRef.current = images;
  loadedRef.current = loaded;

  const playheadRef = useRef({ frame: 0 });
  const beatIdxRef = useRef(0);
  const beatTweenRef = useRef<gsap.core.Tween | null>(null);
  const animateToBeatRef = useRef<(idx: number) => void>(() => {});
  const lastDrawnIdxRef = useRef(-1);
  const lastUiSigRef = useRef("");
  const drawCurrentRef = useRef<() => void>(() => {});

  const [uiProgress, setUiProgress] = useState(0);
  const [isMd, setIsMd] = useState(() =>
    typeof window !== "undefined" ? window.matchMedia("(min-width: 768px)").matches : true,
  );
  const [isTouchOnly, setIsTouchOnly] = useState(() =>
    typeof window !== "undefined"
      ? window.matchMedia("(hover: none) and (pointer: coarse)").matches
      : false,
  );

  useEffect(() => {
    const mq = window.matchMedia("(min-width: 768px)");
    const mqTouch = window.matchMedia("(hover: none) and (pointer: coarse)");
    const onChange = (e: MediaQueryListEvent) => setIsMd(e.matches);
    const onTouchChange = (e: MediaQueryListEvent) => setIsTouchOnly(e.matches);
    setIsMd(mq.matches);
    setIsTouchOnly(mqTouch.matches);
    mq.addEventListener("change", onChange);
    mqTouch.addEventListener("change", onTouchChange);
    return () => {
      mq.removeEventListener("change", onChange);
      mqTouch.removeEventListener("change", onTouchChange);
    };
  }, []);

  const totalFrames = product.totalFrames;
  const desktopPxPerFrame = 12;

  const findNearestBeatIndex = useCallback(
    (p: number) => {
      let best = 0;
      let bestDist = Infinity;
      product.beats.forEach((b, i) => {
        const d = Math.abs(b.jumpProgress - p);
        if (d < bestDist) {
          bestDist = d;
          best = i;
        }
      });
      return best;
    },
    [product.beats],
  );

  const scrollToProgress = useCallback(
    (p: number, smooth = true) => {
      const clamped = clamp(p, 0, 1);
      if (isTouchOnly) {
        const targetIdx = findNearestBeatIndex(clamped);
        beatIdxRef.current = targetIdx;
        if (window.scrollY > 4) {
          window.scrollTo({ top: 0, behavior: smooth ? "smooth" : "auto" });
        }
        if (smooth) {
          animateToBeatRef.current(targetIdx);
        } else {
          beatTweenRef.current?.kill();
          playheadRef.current.frame = product.beats[targetIdx].jumpProgress * (totalFrames - 1);
          lastDrawnIdxRef.current = -1;
          lastUiSigRef.current = "";
          drawCurrentRef.current();
        }
        return;
      }
      const track = trackRef.current;
      if (!track) return;
      const scrollable = Math.max(1, track.offsetHeight - window.innerHeight);
      const top = track.offsetTop + clamped * scrollable;
      window.scrollTo({ top, behavior: smooth ? "smooth" : "auto" });
    },
    [isTouchOnly, findNearestBeatIndex, product.beats, totalFrames],
  );

  // Reset or jump cleanly when switching products or selecting a specific 3D study card
  useEffect(() => {
    const p = clamp(initialProgress, 0, 1);
    beatTweenRef.current?.kill();
    beatIdxRef.current = findNearestBeatIndex(p);
    playheadRef.current.frame = p * (totalFrames - 1);
    lastDrawnIdxRef.current = -1;
    lastUiSigRef.current = "";
    setUiProgress(p);
    requestAnimationFrame(() => {
      if (isTouchOnly) {
        window.scrollTo({ top: 0, behavior: "auto" });
        drawCurrentRef.current();
      } else {
        scrollToProgress(p, false);
        drawCurrentRef.current();
      }
    });
  }, [product.id, initialProgress, jumpToken, scrollToProgress, totalFrames, isTouchOnly, findNearestBeatIndex]);

  // High-DPI canvas sizing + GSAP ScrollTrigger scrub (desktop) OR Swipe-to-Beat 60fps (touch mobile)
  useGSAP(
    () => {
      const canvas = canvasRef.current;
      const track = trackRef.current;
      if (!canvas || !track) return;
      const stageEl = canvas.parentElement;
      if (!stageEl) return;
      const ctx = canvas.getContext("2d", { alpha: false });
      if (!ctx) return;

      let stageW = 0;
      let stageH = 0;
      let stageDpr = 0;
      let cachedTopFade: CanvasGradient | null = null;
      let cachedFadeKey = "";

      const findBest = (idx: number) => {
        const ld = loadedRef.current;
        if (ld[idx]) return idx;
        for (let d = 1; d < totalFrames; d++) {
          if (idx - d >= 0 && ld[idx - d]) return idx - d;
          if (idx + d < totalFrames && ld[idx + d]) return idx + d;
        }
        return -1;
      };

      const computeBeatSig = (p: number) =>
        product.beats
          .map((b) => {
            const isCur = p >= b.start && p <= b.end ? 1 : 0;
            let a = 0;
            if (isCur) {
              const inA = b.start <= 0 ? 1 : clamp((p - b.start) / b.fade, 0, 1);
              const outA = b.end >= 1 ? 1 : clamp((b.end - p) / b.fade, 0, 1);
              a = Math.round(Math.min(inA, outA) * 50);
            }
            return `${isCur}:${a}`;
          })
          .join("|");

      const drawFrame = (img: SequenceFrame, vw: number, vh: number) => {
        const dims = frameDimensions(img);
        const isPortraitMobile = vw < 768 && vh > vw;
        const navSafeTop = isPortraitMobile
          ? Math.min(82, Math.max(70, Math.round(vh * 0.1)))
          : Math.min(98, Math.max(82, Math.round(vh * 0.115)));

        let drawW: number;
        let drawH: number;
        let drawX: number;
        let drawY: number;

        if (isPortraitMobile) {
          // Reserve bottom band for story-beat copy; showcase product big & centered in upper band
          const mobileBottomSafe = Math.min(248, Math.max(204, Math.round(vh * 0.31)));
          const upperH = Math.max(180, vh - navSafeTop - mobileBottomSafe);
          const mobileZoomMap: Record<ProductShowcase["id"], number> = {
            watch: 1.12,
            jewelry: 1.38,
            pendant: 1.44,
            perfume: 1.36,
          };
          const zoom = mobileZoomMap[product.id] ?? 1.25;
          const imgRatio = dims.w / dims.h;
          drawW = vw * zoom;
          drawH = drawW / imgRatio;
          if (drawH > upperH * 1.06) {
            drawH = upperH * 1.06;
            drawW = drawH * imgRatio;
          }
          drawX = (vw - drawW) * 0.5;
          drawY = navSafeTop + (upperH - drawH) * 0.5;
        } else {
          // Keep the entire animation strictly clear below the floating pill navbar on desktop/landscape
          const stagePadBottom = Math.min(34, Math.max(18, Math.round(vh * 0.032)));
          const sidePad = Math.min(28, Math.max(0, Math.round(vw * 0.015)));
          const availW = Math.max(120, vw - sidePad * 2);
          const availH = Math.max(120, vh - navSafeTop - stagePadBottom);

          const imgRatio = dims.w / dims.h;
          const availRatio = availW / availH;
          drawW = availW;
          drawH = availH;
          if (availRatio > imgRatio) {
            drawH = availH;
            drawW = drawH * imgRatio;
          } else {
            drawW = availW;
            drawH = drawW / imgRatio;
          }

          drawX = (vw - drawW) * 0.5;
          drawY = navSafeTop + (availH - drawH) * 0.5;
        }

        ctx.fillStyle = "#000000";
        ctx.fillRect(0, 0, vw, vh);
        ctx.drawImage(img, drawX, drawY, drawW, drawH);

        // Soft top feather (black = transparent with mix-blend-lighten) so pendant chain dissolves cleanly under navbar
        const fadeH = isPortraitMobile ? 20 : 26;
        const fadeKey = `${navSafeTop}:${fadeH}`;
        if (!cachedTopFade || cachedFadeKey !== fadeKey) {
          cachedTopFade = ctx.createLinearGradient(0, navSafeTop, 0, navSafeTop + fadeH);
          cachedTopFade.addColorStop(0, "rgba(0,0,0,1)");
          cachedTopFade.addColorStop(1, "rgba(0,0,0,0)");
          cachedFadeKey = fadeKey;
        }
        ctx.fillStyle = "#000000";
        ctx.fillRect(0, 0, vw, navSafeTop);
        ctx.fillStyle = cachedTopFade;
        ctx.fillRect(0, navSafeTop, vw, fadeH);
      };

      const renderCurrent = () => {
        const idx = clamp(Math.round(playheadRef.current.frame), 0, totalFrames - 1);
        const best = findBest(idx);
        if (best !== -1 && best !== lastDrawnIdxRef.current) {
          const frame = imagesRef.current[best];
          if (frameDimensions(frame).w > 0) {
            drawFrame(frame, stageW, stageH);
            lastDrawnIdxRef.current = best;
          }
        }
        const pNow = clamp(playheadRef.current.frame / Math.max(1, totalFrames - 1), 0, 1);
        const uiSig = computeBeatSig(pNow);
        if (uiSig !== lastUiSigRef.current) {
          lastUiSigRef.current = uiSig;
          setUiProgress(pNow);
        }
      };

      drawCurrentRef.current = renderCurrent;

      const resize = () => {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const rect = stageEl.getBoundingClientRect();
        const w = Math.max(1, Math.round(rect.width || window.innerWidth));
        const h = Math.max(1, Math.round(rect.height || window.innerHeight));
        // On mobile touch browsers, ignore height-only shifts from the collapsing address/bottom toolbar
        // so the product never jumps or zooms mid-swipe (only resize on real width / orientation changes).
        if (isTouchOnly && stageW > 0 && Math.abs(w - stageW) < 8 && dpr === stageDpr) {
          return;
        }
        if (w !== stageW || h !== stageH || dpr !== stageDpr) {
          stageW = w;
          stageH = h;
          stageDpr = dpr;
          canvas.width = Math.round(w * dpr);
          canvas.height = Math.round(h * dpr);
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
          cachedFadeKey = "";
          cachedTopFade = null;
          lastDrawnIdxRef.current = -1;
          renderCurrent();
        }
      };

      resize();
      window.addEventListener("resize", resize);
      const vv = window.visualViewport;
      if (!isTouchOnly) {
        vv?.addEventListener("resize", resize);
      }
      const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(resize) : null;
      ro?.observe(stageEl);

      const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      if (isTouchOnly) {
        // Touch mobile (Option 1): free 1:1 thumb drag (8px/frame = 952px arc) + crisp short ~0.28s stop
        // Eliminates iOS's 2-second slow-crawl momentum tail and toolbar collapse zoom jumps.
        const totalDragPx = Math.max(1, (totalFrames - 1) * 8);
        const animateToBeat = (targetIdx: number) => {
          const clampedIdx = clamp(targetIdx, 0, product.beats.length - 1);
          beatIdxRef.current = clampedIdx;
          const targetP = product.beats[clampedIdx].jumpProgress;
          const curP = clamp(playheadRef.current.frame / Math.max(1, totalFrames - 1), 0, 1);
          const dist = Math.abs(targetP - curP);
          beatTweenRef.current?.kill();
          if (reducedMotion || dist < 0.005) {
            playheadRef.current.frame = targetP * (totalFrames - 1);
            renderCurrent();
            return;
          }
          beatTweenRef.current = gsap.to(playheadRef.current, {
            frame: targetP * (totalFrames - 1),
            duration: clamp(0.45 + dist * 0.9, 0.5, 0.95),
            ease: "power2.inOut",
            onUpdate: renderCurrent,
          });
        };
        animateToBeatRef.current = animateToBeat;

        let startX = 0;
        let lastY = 0;
        let startScrollY = 0;
        let axis: "none" | "x" | "y" = "none";
        let samples: Array<{ t: number; y: number }> = [];

        const onTouchStart = (e: TouchEvent) => {
          if (e.touches.length !== 1) return;
          beatTweenRef.current?.kill();
          const y = e.touches[0].clientY;
          startX = e.touches[0].clientX;
          lastY = y;
          startScrollY = window.scrollY;
          axis = "none";
          samples = [{ t: performance.now(), y }];
        };

        const onTouchMove = (e: TouchEvent) => {
          if (e.touches.length !== 1 || startScrollY > 4) return;
          const clientX = e.touches[0].clientX;
          const clientY = e.touches[0].clientY;
          const totalDx = startX - clientX;
          const stepDy = lastY - clientY;
          lastY = clientY;

          if (axis === "none") {
            const totalDy = samples[0] ? samples[0].y - clientY : stepDy;
            if (Math.abs(totalDx) < 5 && Math.abs(totalDy) < 5) return;
            axis = Math.abs(totalDy) >= Math.abs(totalDx) ? "y" : "x";
          }
          if (axis !== "y") return;

          const curFrame = playheadRef.current.frame;
          const maxFrame = totalFrames - 1;

          // Escape hatches: native pull-to-refresh at top, native scroll into #specs at end
          if (curFrame <= 0.05 && stepDy < 0) return;
          if (curFrame >= maxFrame - 0.05 && stepDy > 0) return;

          if (e.cancelable) e.preventDefault();

          const nextFrame = clamp(curFrame + (stepDy / totalDragPx) * maxFrame, 0, maxFrame);
          playheadRef.current.frame = nextFrame;
          beatIdxRef.current = findNearestBeatIndex(nextFrame / Math.max(1, maxFrame));
          renderCurrent();

          const now = performance.now();
          samples.push({ t: now, y: clientY });
          while (samples.length > 2 && now - samples[0].t > 90) {
            samples.shift();
          }
        };

        const onTouchEnd = () => {
          if (startScrollY > 4 || axis !== "y" || reducedMotion) return;
          if (samples.length < 2) return;
          const first = samples[0];
          const last = samples[samples.length - 1];
          const dtSec = Math.max(0.016, (last.t - first.t) / 1000);
          // Positive velocity = flicking finger UP (advancing animation forward)
          const rawVel = (first.y - last.y) / dtSec;
          const vel = clamp(rawVel, -2800, 2800);
          if (Math.abs(vel) < 130) return;

          const maxFrame = totalFrames - 1;
          // Smooth ~2x shorter than iOS momentum (~0.75–1.05s, power2.out): effortless glide with clean stop
          const throwPx = vel * 0.34;
          const targetFrame = clamp(
            playheadRef.current.frame + (throwPx / totalDragPx) * maxFrame,
            0,
            maxFrame,
          );
          if (Math.abs(targetFrame - playheadRef.current.frame) < 0.25) return;

          const duration = clamp(0.65 + Math.abs(throwPx) / 2400, 0.75, 1.05);
          beatTweenRef.current?.kill();
          beatTweenRef.current = gsap.to(playheadRef.current, {
            frame: targetFrame,
            duration,
            ease: "power2.out",
            onUpdate: () => {
              beatIdxRef.current = findNearestBeatIndex(
                playheadRef.current.frame / Math.max(1, maxFrame),
              );
              renderCurrent();
            },
          });
        };

        stageEl.addEventListener("touchstart", onTouchStart, { passive: true });
        stageEl.addEventListener("touchmove", onTouchMove, { passive: false });
        stageEl.addEventListener("touchend", onTouchEnd, { passive: true });
        stageEl.addEventListener("touchcancel", onTouchEnd, { passive: true });

        return () => {
          beatTweenRef.current?.kill();
          stageEl.removeEventListener("touchstart", onTouchStart);
          stageEl.removeEventListener("touchmove", onTouchMove);
          stageEl.removeEventListener("touchend", onTouchEnd);
          stageEl.removeEventListener("touchcancel", onTouchEnd);
          window.removeEventListener("resize", resize);
          ro?.disconnect();
        };
      }

      // Desktop / mouse wheel: GSAP ScrollTrigger scrub (tight 0.12 stop eliminates trailing creep, 12px/frame)
      const tween = gsap.to(playheadRef.current, {
        frame: totalFrames - 1,
        ease: "none",
        onUpdate: renderCurrent,
        scrollTrigger: {
          trigger: track,
          start: "top top",
          end: "bottom bottom",
          scrub: reducedMotion ? true : 0.12,
          fastScrollEnd: true,
        },
      });

      return () => {
        tween.scrollTrigger?.kill();
        tween.kill();
        window.removeEventListener("resize", resize);
        vv?.removeEventListener("resize", resize);
        ro?.disconnect();
      };
    },
    { dependencies: [product.id, product.beats, totalFrames, isTouchOnly], scope: trackRef },
  );

  // Immediately repaint frame 0001 (or a sharper nearby frame) the instant progressive loading emits
  useEffect(() => {
    drawCurrentRef.current();
  }, [images, loaded, loadedVersion]);

  const beatAlignClass: Record<StoryBeat["align"], string> = {
    "bottom-left":
      "inset-x-5 bottom-[max(1.25rem,env(safe-area-inset-bottom))] text-left md:inset-x-auto md:bottom-12 md:left-10 lg:left-14",
    "top-left":
      "inset-x-5 bottom-[max(1.25rem,env(safe-area-inset-bottom))] text-left md:inset-x-auto md:bottom-auto md:top-28 md:left-10 lg:left-14",
    "top-center":
      "inset-x-5 bottom-[max(1.25rem,env(safe-area-inset-bottom))] text-left md:inset-x-auto md:bottom-auto md:top-22 md:left-1/2 md:-translate-x-1/2 md:text-center",
    "right-mid":
      "inset-x-5 bottom-[max(1.25rem,env(safe-area-inset-bottom))] text-left md:inset-x-auto md:bottom-auto md:right-14 lg:right-24 md:top-1/2 md:-translate-y-1/2 md:text-right",
    "bottom-right":
      "inset-x-5 bottom-[max(1.25rem,env(safe-area-inset-bottom))] text-left md:inset-x-auto md:bottom-12 md:right-10 lg:right-14 md:text-right",
  };

  return (
    <section
      ref={trackRef}
      id="stage"
      aria-label={`${product.brand} interactive scroll showcase`}
      className="relative w-full bg-transparent"
      style={{
        height: isTouchOnly ? "100svh" : `calc(100dvh + ${(totalFrames - 1) * desktopPxPerFrame}px)`,
      }}
    >
      <div className="sticky top-0 h-[100svh] w-full overflow-hidden bg-black md:h-[100dvh]">
        {/* Opaque Apple-style DPR canvas (alpha: false, zero full-screen mix-blend pass) */}
        <canvas
          ref={canvasRef}
          className="relative z-10 block h-full w-full bg-black"
        />

        {/* Soft edge vignette */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 z-10"
          style={{
            background:
              "radial-gradient(ellipse 78% 78% at 50% 50%, transparent 60%, rgba(0,0,0,0.46) 100%), linear-gradient(to top, rgba(0,0,0,0.52) 0%, transparent 16%)",
          }}
        />

        {/* Right-edge chapter jump rail (desktop only) */}
        <div
          aria-label="Chapter navigation"
          className="absolute right-6 top-1/2 z-30 hidden -translate-y-1/2 flex-col items-end gap-3 lg:flex"
        >
          {product.beats.map((b) => {
            const isCurrent = uiProgress >= b.start && uiProgress <= b.end;
            return (
              <button
                key={b.id}
                type="button"
                aria-label={b.label}
                onClick={() => scrollToProgress(b.jumpProgress, true)}
                className="group flex cursor-pointer items-center gap-2.5"
              >
                <span
                  className={`text-[10px] font-medium tracking-[0.2em] uppercase drop-shadow-[0_2px_10px_rgba(0,0,0,0.9)] transition-all duration-300 ${
                    isCurrent
                      ? "translate-x-0 text-white opacity-100"
                      : "translate-x-1 text-white/65 opacity-0 group-hover:translate-x-0 group-hover:opacity-100"
                  }`}
                >
                  {b.label}
                </span>
                <span
                  className="block rounded-full transition-all duration-300"
                  style={{
                    width: isCurrent ? 18 : 6,
                    height: 6,
                    backgroundColor: isCurrent ? product.accent : "rgba(255,255,255,0.28)",
                    boxShadow: isCurrent ? `0 0 12px ${product.accent}` : "none",
                  }}
                />
              </button>
            );
          })}
        </div>

        {/* Synchronized Motion Story Beats */}
        {product.beats.map((beat) => {
          let alpha = 0;
          if (uiProgress >= beat.start && uiProgress <= beat.end) {
            const inA = beat.start <= 0 ? 1 : clamp((uiProgress - beat.start) / beat.fade, 0, 1);
            const outA = beat.end >= 1 ? 1 : clamp((beat.end - uiProgress) / beat.fade, 0, 1);
            alpha = Math.min(inA, outA);
          }

          if (alpha <= 0.01) return null;
          const isRightAligned = beat.align === "right-mid" || beat.align === "bottom-right";
          const isWatchTrainBar = product.id === "watch" && beat.id === "train";

          return (
            <article
              key={`${product.id}-${beat.id}`}
              className={`pointer-events-none absolute z-20 ${
                isWatchTrainBar
                  ? "inset-x-5 bottom-[max(1.25rem,env(safe-area-inset-bottom))] flex flex-col gap-3 text-left sm:bottom-7 sm:left-10 sm:right-auto sm:max-w-[min(640px,62vw)] md:flex-row md:items-end md:gap-7 lg:left-14"
                  : `${
                      beat.align === "right-mid"
                        ? "md:max-w-[min(320px,84vw)]"
                        : "md:max-w-[min(365px,86vw)]"
                    } ${beatAlignClass[beat.align]}`
              }`}
              style={{
                opacity: alpha,
                textShadow: "0 2px 22px rgba(0, 0, 0, 0.92)",
                transform: `${
                  !isWatchTrainBar && beat.align === "top-center" && isMd
                    ? "translateX(-50%) "
                    : !isWatchTrainBar && beat.align === "right-mid" && isMd
                    ? "translateY(-50%) "
                    : ""
                }translateY(${(1 - alpha) * 18}px)`,
              }}
            >
              <div className={isWatchTrainBar ? "min-w-0 flex-1" : undefined}>
                <p
                  className={`${isWatchTrainBar ? "mb-1" : "mb-1.5 md:mb-2"} text-[10px] font-semibold tracking-[0.26em] uppercase`}
                  style={{ color: product.accent }}
                >
                  {beat.eyebrow}
                </p>

                {beat.id === "hero" ? (
                  <h1 className="font-serif-display mb-2 text-[clamp(2.05rem,9vw,4.7rem)] leading-[1.0] font-normal tracking-[-0.02em] text-[#faf7f2] md:mb-3 md:text-[clamp(2.6rem,5.5vw,4.7rem)] md:leading-[0.98]">
                    {beat.title}
                  </h1>
                ) : (
                  <h2
                    className={`font-serif-display font-normal tracking-[-0.015em] text-[#faf7f2] ${
                      isWatchTrainBar
                        ? "mb-1.5 text-[clamp(1.65rem,3vw,2.5rem)] leading-[1.02]"
                        : "mb-2 text-[clamp(1.75rem,7.2vw,3.2rem)] leading-[1.02] md:mb-3 md:text-[clamp(2rem,3.8vw,3.2rem)]"
                    }`}
                  >
                    {beat.title}
                  </h2>
                )}

                <p
                  className={`font-light text-white/85 ${
                    isWatchTrainBar
                      ? "max-w-[440px] text-[12px] leading-[1.52] sm:text-[13px]"
                      : "text-[12.5px] leading-[1.54] md:text-[14px] md:leading-[1.66]"
                  }`}
                >
                  {beat.body}
                </p>
              </div>

              {/* Contextual interactive buttons inside story beats */}
              <div
                className={`${isWatchTrainBar ? "shrink-0 md:pb-0.5" : "mt-3.5 md:mt-5"} flex flex-wrap items-center gap-x-4 gap-y-2 ${
                  isWatchTrainBar
                    ? "justify-start"
                    : beat.align === "top-center"
                    ? "justify-start md:justify-center"
                    : isRightAligned
                    ? "justify-start md:justify-end"
                    : "justify-start"
                }`}
              >
                {beat.ctaLabel && beat.ctaAction && (
                  <motion.button
                    type="button"
                    whileHover={{ y: -1, scale: 1.02 }}
                    whileTap={{ scale: 0.96 }}
                    onClick={() => {
                      if (beat.ctaAction === "exploded") {
                        scrollToProgress(product.explodedProgress, true);
                      } else {
                        onAction(beat.ctaAction!);
                      }
                    }}
                    className="btn-sheen pointer-events-auto inline-flex cursor-pointer items-center gap-2 rounded-full border border-white/18 bg-white/[0.08] px-4 py-1.5 text-[10px] font-medium tracking-[0.16em] text-white uppercase backdrop-blur-xl transition-colors hover:bg-white/[0.15] md:px-4.5 md:py-2 md:text-[11px]"
                    style={{
                      borderColor: `${product.accent}66`,
                    }}
                  >
                    <span>{beat.ctaLabel}</span>
                    <LineArrowRightIcon className="h-3.5 w-3.5" color={product.accent} />
                  </motion.button>
                )}

                {beat.id === "hero" && (
                  <span className="inline-flex items-center gap-1.5 text-[10px] tracking-[0.22em] text-white/52 uppercase">
                    <motion.span
                      animate={{ y: [0, 3, 0] }}
                      transition={{ duration: 1.8, repeat: Infinity, ease: "easeInOut" }}
                    >
                      <ScrollThreadIcon className="h-3.5 w-3.5" color={product.accent} />
                    </motion.span>
                    Scroll to explore
                  </span>
                )}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
