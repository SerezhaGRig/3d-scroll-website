import { useEffect, useState } from "react";
import {
  motion,
  useMotionTemplate,
  useMotionValue,
  useSpring,
  useTransform,
} from "motion/react";

interface InteractiveBackgroundGridProps {
  accent: string;
  accentGlow: string;
}

export function InteractiveBackgroundGrid({
  accent,
  accentGlow,
}: InteractiveBackgroundGridProps) {
  const [disableInteractive, setDisableInteractive] = useState(() => {
    if (typeof window === "undefined") return false;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const isTouchOnly = window.matchMedia("(hover: none) and (pointer: coarse)").matches;
    return reduced || isTouchOnly;
  });

  useEffect(() => {
    const mqReduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    const mqTouch = window.matchMedia("(hover: none) and (pointer: coarse)");
    const sync = () => setDisableInteractive(mqReduced.matches || mqTouch.matches);
    sync();
    mqReduced.addEventListener("change", sync);
    mqTouch.addEventListener("change", sync);
    return () => {
      mqReduced.removeEventListener("change", sync);
      mqTouch.removeEventListener("change", sync);
    };
  }, []);

  if (disableInteractive) {
    // Lightweight static grid on touch phones/tablets & reduced-motion: zero per-frame GPU masks
    return (
      <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-0 overflow-hidden bg-black">
        <div
          className="absolute inset-0"
          style={{
            backgroundImage: `
              linear-gradient(to right, rgba(255, 255, 255, 0.04) 1px, transparent 1px),
              linear-gradient(to bottom, rgba(255, 255, 255, 0.04) 1px, transparent 1px)
            `,
            backgroundSize: "56px 56px",
          }}
        />
        <div
          className="absolute inset-0"
          style={{
            background:
              "radial-gradient(ellipse 84% 84% at 50% 50%, transparent 45%, rgba(0, 0, 0, 0.85) 100%)",
          }}
        />
      </div>
    );
  }

  return <DesktopInteractiveGrid accent={accent} accentGlow={accentGlow} />;
}

function DesktopInteractiveGrid({
  accent,
  accentGlow,
}: InteractiveBackgroundGridProps) {
  const rawX = useMotionValue(-1000);
  const rawY = useMotionValue(-1000);
  const normX = useMotionValue(0.5);
  const normY = useMotionValue(0.5);
  const activeOpacity = useMotionValue(0);

  // Tight spring for crisp grid illumination & hairlines
  const springX = useSpring(rawX, { stiffness: 260, damping: 28, mass: 0.45 });
  const springY = useSpring(rawY, { stiffness: 260, damping: 28, mass: 0.45 });

  // Slower dreamy spring for the ambient aura & parallax drift
  const auraX = useSpring(rawX, { stiffness: 95, damping: 24, mass: 0.9 });
  const auraY = useSpring(rawY, { stiffness: 95, damping: 24, mass: 0.9 });
  const smoothNormX = useSpring(normX, { stiffness: 120, damping: 26 });
  const smoothNormY = useSpring(normY, { stiffness: 120, damping: 26 });
  const smoothVisible = useSpring(activeOpacity, { stiffness: 180, damping: 28 });

  // Subtle 3D perspective & opposite-direction parallax drift
  const gridShiftX = useTransform(smoothNormX, [0, 1], [18, -18]);
  const gridShiftY = useTransform(smoothNormY, [0, 1], [14, -14]);
  const gridRotateX = useTransform(smoothNormY, [0, 1], [2.2, -2.2]);
  const gridRotateY = useTransform(smoothNormX, [0, 1], [-2.2, 2.2]);

  // Cursor spotlight mask for the illuminated accent grid
  const spotlightMask = useMotionTemplate`radial-gradient(360px circle at ${springX}px ${springY}px, rgba(0, 0, 0, 1) 0%, rgba(0, 0, 0, 0.55) 42%, transparent 76%)`;
  const dotMask = useMotionTemplate`radial-gradient(240px circle at ${springX}px ${springY}px, rgba(0, 0, 0, 1) 0%, transparent 74%)`;
  const ambientGlowBg = useMotionTemplate`radial-gradient(520px circle at ${auraX}px ${auraY}px, ${accentGlow}, transparent 68%)`;

  useEffect(() => {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced) return;

    // Seed gentle center position on first load until mouse moves
    const initX = window.innerWidth * 0.5;
    const initY = window.innerHeight * 0.48;
    rawX.set(initX);
    rawY.set(initY);
    activeOpacity.set(0.65);

    const onMove = (e: MouseEvent) => {
      rawX.set(e.clientX);
      rawY.set(e.clientY);
      normX.set(e.clientX / Math.max(1, window.innerWidth));
      normY.set(e.clientY / Math.max(1, window.innerHeight));
      activeOpacity.set(1);
    };

    const onLeave = () => {
      activeOpacity.set(0.35);
      normX.set(0.5);
      normY.set(0.5);
    };

    window.addEventListener("mousemove", onMove, { passive: true });
    document.addEventListener("mouseleave", onLeave);
    return () => {
      window.removeEventListener("mousemove", onMove);
      document.removeEventListener("mouseleave", onLeave);
    };
  }, [activeOpacity, normX, normY, rawX, rawY]);

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 z-0 overflow-hidden bg-black"
      style={{ perspective: "1200px" }}
    >
      {/* Layer 1: Subtle base architectural grid with gentle 3D mouse parallax */}
      <motion.div
        className="absolute -inset-12 will-change-transform"
        style={{
          x: gridShiftX,
          y: gridShiftY,
          rotateX: gridRotateX,
          rotateY: gridRotateY,
          backgroundImage: `
            linear-gradient(to right, rgba(255, 255, 255, 0.045) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(255, 255, 255, 0.045) 1px, transparent 1px)
          `,
          backgroundSize: "56px 56px",
        }}
      />

      {/* Layer 2: Mouse-illuminated accent precision grid (masked to radial cursor spotlight) */}
      <motion.div
        className="absolute inset-0 will-change-transform"
        style={{
          opacity: smoothVisible,
          WebkitMaskImage: spotlightMask,
          maskImage: spotlightMask,
        }}
      >
        <motion.div
          className="absolute -inset-12"
          style={{
            x: gridShiftX,
            y: gridShiftY,
            rotateX: gridRotateX,
            rotateY: gridRotateY,
            backgroundImage: `
              linear-gradient(to right, ${accent}52 1px, transparent 1px),
              linear-gradient(to bottom, ${accent}52 1px, transparent 1px),
              linear-gradient(to right, ${accent}85 1px, transparent 1px),
              linear-gradient(to bottom, ${accent}85 1px, transparent 1px)
            `,
            backgroundSize: "56px 56px, 56px 56px, 168px 168px, 168px 168px",
          }}
        />
      </motion.div>

      {/* Layer 3: Glowing grid intersection micro-dots around cursor */}
      <motion.div
        className="absolute inset-0"
        style={{
          opacity: smoothVisible,
          WebkitMaskImage: dotMask,
          maskImage: dotMask,
        }}
      >
        <motion.div
          className="absolute -inset-12"
          style={{
            x: gridShiftX,
            y: gridShiftY,
            backgroundImage: `radial-gradient(circle, ${accent}d9 1.25px, transparent 1.25px)`,
            backgroundSize: "56px 56px",
            backgroundPosition: "-0.5px -0.5px",
          }}
        />
      </motion.div>

      {/* Layer 4: Subtle precision scanning hairlines intersecting at cursor */}
      <motion.div
        className="absolute inset-x-0 top-0 h-px"
        style={{
          y: springY,
          opacity: useTransform(smoothVisible, [0, 1], [0, 0.28]),
          background: `linear-gradient(90deg, transparent 0%, ${accent}40 25%, ${accent}b0 50%, ${accent}40 75%, transparent 100%)`,
        }}
      />
      <motion.div
        className="absolute inset-y-0 left-0 w-px"
        style={{
          x: springX,
          opacity: useTransform(smoothVisible, [0, 1], [0, 0.28]),
          background: `linear-gradient(180deg, transparent 0%, ${accent}40 25%, ${accent}b0 50%, ${accent}40 75%, transparent 100%)`,
        }}
      />

      {/* Layer 5: Dreamy soft ambient radial aura trailing cursor */}
      <motion.div
        className="absolute inset-0"
        style={{
          opacity: smoothVisible,
          background: ambientGlowBg,
        }}
      />

      {/* Soft edge fade vignette so viewport borders stay pure black */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 84% 84% at 50% 50%, transparent 45%, rgba(0, 0, 0, 0.85) 100%)",
        }}
      />
    </div>
  );
}
