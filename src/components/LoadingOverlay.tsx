import { AnimatePresence, motion } from "motion/react";
import type { ProductShowcase } from "../data/products";

interface LoadingOverlayProps {
  product: ProductShowcase;
  progress: number;
  visible: boolean;
}

export function LoadingOverlay({ product, progress, visible }: LoadingOverlayProps) {
  const pct = Math.min(100, Math.round(progress * 100));

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          key="loader"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0, scale: 1.02 }}
          transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
          className="fixed inset-0 z-50 grid place-items-center bg-black/95 backdrop-blur-xl"
          aria-live="polite"
        >
          <div className="w-[min(360px,82vw)] text-center">
            <motion.p
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className="mb-2 text-[10px] font-medium tracking-[0.34em] uppercase"
              style={{ color: product.accent }}
            >
              {product.category}
            </motion.p>
            <motion.h2
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.05 }}
              className="font-serif-display mb-7 text-3xl font-normal tracking-wide text-[#f6f2eb]"
            >
              {product.brand}
            </motion.h2>

            <div className="relative h-[2px] w-full overflow-hidden rounded-full bg-white/12">
              <motion.div
                className="h-full origin-left rounded-full"
                style={{
                  background: `linear-gradient(90deg, ${product.accentSoft}, ${product.accent})`,
                  boxShadow: `0 0 18px ${product.accent}`,
                }}
                initial={{ scaleX: 0 }}
                animate={{ scaleX: Math.max(0.02, progress) }}
                transition={{ duration: 0.2, ease: "easeOut" }}
              />
            </div>

            <div className="mt-3.5 flex items-center justify-between text-[11px] tracking-[0.14em] text-white/55 uppercase">
              <span>Preloading sequence</span>
              <span className="tabular-mono text-white/85">{pct}%</span>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
