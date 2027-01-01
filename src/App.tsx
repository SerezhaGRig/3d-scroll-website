import { useCallback, useEffect, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { PRODUCTS, PRODUCT_MAP, type ProductId, type StoryBeat } from "./data/products";
import { useImageSequence } from "./hooks/useImageSequence";
import { Navbar } from "./components/Navbar";
import { ScrollStage } from "./components/ScrollStage";
import { SpecsSection } from "./components/SpecsSection";
import { CollectionCarousel3D } from "./components/CollectionCarousel3D";
import { InquiryModal } from "./components/InquiryModal";
import { Footer } from "./components/Footer";
import { InteractiveBackgroundGrid } from "./components/InteractiveBackgroundGrid";

function getInitialProduct(): ProductId {
  const hash = window.location.hash.replace("#", "") as ProductId;
  if (hash in PRODUCT_MAP) return hash;
  return "watch";
}

export default function App() {
  const [activeId, setActiveId] = useState<ProductId>(getInitialProduct);
  const [targetProgress, setTargetProgress] = useState(0);
  const [jumpToken, setJumpToken] = useState(0);
  const [inquiryOpen, setInquiryOpen] = useState(false);

  const activeProduct = PRODUCT_MAP[activeId];
  const sequence = useImageSequence(activeProduct);

  // Sync dynamic CSS accent custom properties per product
  useEffect(() => {
    const root = document.documentElement;
    root.style.setProperty("--accent", activeProduct.accent);
    root.style.setProperty("--accent-soft", activeProduct.accentSoft);
    root.style.setProperty("--accent-glow", activeProduct.accentGlow);
    root.style.setProperty("--accent-secondary", activeProduct.accentSecondary);
    document.title = `${activeProduct.brand} — Atelier`;
  }, [activeProduct]);

  const selectProduct = useCallback((id: ProductId, progress = 0) => {
    setActiveId(id);
    setTargetProgress(progress);
    setJumpToken((t) => t + 1);
    window.history.replaceState(null, "", `#${id}`);
  }, []);

  const selectNextProduct = useCallback(() => {
    const idx = PRODUCTS.findIndex((p) => p.id === activeId);
    const next = PRODUCTS[(idx + 1) % PRODUCTS.length];
    selectProduct(next.id, 0);
  }, [activeId, selectProduct]);

  const scrollToSection = useCallback((id: string) => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  }, []);

  const handleBeatAction = useCallback(
    (action: NonNullable<StoryBeat["ctaAction"]>) => {
      if (action === "specs") scrollToSection("specs");
      else if (action === "collection") scrollToSection("catalog");
      else if (action === "inquire") setInquiryOpen(true);
      else if (action === "next") selectNextProduct();
    },
    [scrollToSection, selectNextProduct]
  );

  // Number keys 1-4 switch products
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      const map: Record<string, ProductId> = {
        "1": "watch",
        "2": "jewelry",
        "3": "pendant",
        "4": "perfume",
      };
      if (map[e.key]) {
        selectProduct(map[e.key], 0);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [selectProduct]);

  return (
    <div className="relative min-h-screen bg-transparent text-[#f4f0ea]">
      <InteractiveBackgroundGrid
        accent={activeProduct.accent}
        accentGlow={activeProduct.accentGlow}
      />

      <Navbar
        activeProduct={activeProduct}
        onSelectProduct={(id) => selectProduct(id, 0)}
        onScrollToSection={scrollToSection}
        onOpenInquiry={() => setInquiryOpen(true)}
      />

      <main className="relative z-10">
        <AnimatePresence mode="wait">
          <motion.div
            key={activeProduct.id}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.32, ease: "easeOut" }}
          >
            <ScrollStage
              product={activeProduct}
              images={sequence.images}
              loaded={sequence.loaded}
              loadedVersion={sequence.progress}
              initialProgress={targetProgress}
              jumpToken={jumpToken}
              onAction={handleBeatAction}
            />

            <SpecsSection
              product={activeProduct}
              onReplayTop={() => window.scrollTo({ top: 0, behavior: "smooth" })}
              onOpenInquiry={() => setInquiryOpen(true)}
              onNextProduct={selectNextProduct}
            />
          </motion.div>
        </AnimatePresence>

        <CollectionCarousel3D activeId={activeId} onSelect={selectProduct} />
      </main>

      <Footer
        activeProduct={activeProduct}
        onSelectProduct={(id) => selectProduct(id, 0)}
        onOpenInquiry={() => setInquiryOpen(true)}
      />

      <InquiryModal
        open={inquiryOpen}
        defaultProduct={activeProduct}
        onClose={() => setInquiryOpen(false)}
      />
    </div>
  );
}
