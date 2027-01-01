import { useRef, type MouseEvent, type ReactNode } from "react";
import {
  motion,
  useMotionTemplate,
  useMotionValue,
  useSpring,
  useTransform,
} from "motion/react";

interface TiltCard3DProps {
  children: ReactNode;
  className?: string;
  accentGlow?: string;
  maxTilt?: number;
  perspective?: number;
  disabled?: boolean;
  onHoverChange?: (hovered: boolean) => void;
}

export function TiltCard3D({
  children,
  className = "",
  accentGlow = "rgba(226, 164, 126, 0.22)",
  maxTilt = 10,
  perspective = 1100,
  disabled = false,
  onHoverChange,
}: TiltCard3DProps) {
  const cardRef = useRef<HTMLDivElement>(null);

  const mouseX = useMotionValue(0.5);
  const mouseY = useMotionValue(0.5);
  const glareOpacity = useMotionValue(0);

  const springCfg = { stiffness: 260, damping: 24, mass: 0.55 };
  const smoothX = useSpring(mouseX, springCfg);
  const smoothY = useSpring(mouseY, springCfg);
  const smoothGlare = useSpring(glareOpacity, { stiffness: 220, damping: 26 });

  const rotateX = useTransform(smoothY, [0, 1], [maxTilt, -maxTilt]);
  const rotateY = useTransform(smoothX, [0, 1], [-maxTilt, maxTilt]);
  const glareX = useTransform(smoothX, [0, 1], [0, 100]);
  const glareY = useTransform(smoothY, [0, 1], [0, 100]);

  const glareBg = useMotionTemplate`radial-gradient(320px circle at ${glareX}% ${glareY}%, ${accentGlow}, transparent 68%)`;
  const borderBg = useMotionTemplate`radial-gradient(240px circle at ${glareX}% ${glareY}%, rgba(255,255,255,0.28), transparent 65%)`;

  const handleMouseMove = (e: MouseEvent<HTMLDivElement>) => {
    if (disabled || !cardRef.current) return;
    const rect = cardRef.current.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return;
    const nx = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const ny = Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height));
    mouseX.set(nx);
    mouseY.set(ny);
    glareOpacity.set(1);
  };

  const handleMouseEnter = () => {
    if (!disabled) glareOpacity.set(1);
    onHoverChange?.(true);
  };

  const handleMouseLeave = () => {
    mouseX.set(0.5);
    mouseY.set(0.5);
    glareOpacity.set(0);
    onHoverChange?.(false);
  };

  return (
    <div
      ref={cardRef}
      onMouseMove={handleMouseMove}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      style={{ perspective: `${perspective}px` }}
      className="h-full w-full"
    >
      <motion.div
        style={{
          rotateX: disabled ? 0 : rotateX,
          rotateY: disabled ? 0 : rotateY,
          transformStyle: "preserve-3d",
        }}
        className={`relative h-full w-full will-change-transform ${className}`}
      >
        {/* Cursor-tracking specular border highlight */}
        <motion.div
          aria-hidden="true"
          style={{
            opacity: smoothGlare,
            background: borderBg,
          }}
          className="pointer-events-none absolute -inset-[1px] z-0 rounded-[inherit]"
        />

        {/* Inner card content */}
        <div
          className="relative z-10 h-full w-full rounded-[inherit]"
          style={{ transformStyle: "preserve-3d" }}
        >
          {children}
        </div>

        {/* Dynamic glass sheen glare overlay */}
        <motion.div
          aria-hidden="true"
          style={{
            opacity: smoothGlare,
            background: glareBg,
          }}
          className="pointer-events-none absolute inset-0 z-20 rounded-[inherit] mix-blend-screen"
        />
      </motion.div>
    </div>
  );
}
