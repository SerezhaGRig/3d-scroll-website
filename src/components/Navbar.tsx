import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { PRODUCTS, type ProductId, type ProductShowcase } from "../data/products";
import {
  AtelierCrestIcon,
  BoutiqueBagIcon,
  CloseCrossIcon,
  DiagonalArrowIcon,
  MenuLinesIcon,
  ProductCategoryIcon,
} from "./LuxuryIcons";

interface NavbarProps {
  activeProduct: ProductShowcase;
  onSelectProduct: (id: ProductId) => void;
  onScrollToSection: (id: string) => void;
  onOpenInquiry: () => void;
}

export function Navbar({
  activeProduct,
  onSelectProduct,
  onScrollToSection,
  onOpenInquiry,
}: NavbarProps) {
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 48);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setMobileOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <>
      <motion.header
        initial={{ y: -24, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
        className="fixed inset-x-0 top-0 z-40 px-4 pt-3 sm:px-6 sm:pt-4 lg:px-8"
      >
        <div
          className={`relative mx-auto flex max-w-[1440px] items-center justify-between gap-3 overflow-hidden rounded-full border px-4 py-2 transition-all duration-500 sm:px-5 ${
            scrolled
              ? "border-white/14 bg-[#09090b]/84 shadow-[0_14px_45px_rgba(0,0,0,0.65)] backdrop-blur-2xl"
              : "border-white/10 bg-[#09090b]/55 backdrop-blur-xl"
          }`}
        >
          {/* Brand monogram with animated procedural Atelier crest */}
          <button
            type="button"
            onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
            className="group flex cursor-pointer items-center gap-2.5 text-left"
          >
            <AtelierCrestIcon
              className="h-6 w-6 shrink-0 transition-transform duration-300 group-hover:scale-105"
              color={activeProduct.accent}
            />
            <div className="flex flex-col leading-none">
              <span className="text-[11px] font-semibold tracking-[0.28em] text-white uppercase">
                Atelier
              </span>
              <span className="mt-0.5 hidden text-[9px] tracking-[0.2em] text-white/45 uppercase sm:block">
                {activeProduct.brand}
              </span>
            </div>
          </button>

          {/* Center shared-element layoutId product switcher with procedural emblems */}
          <nav
            aria-label="Product showcase switcher"
            className="hidden items-center gap-1 rounded-full border border-white/8 bg-black/45 p-1 md:flex"
          >
            {PRODUCTS.map((item) => {
              const isActive = item.id === activeProduct.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => onSelectProduct(item.id)}
                  className={`relative inline-flex cursor-pointer items-center gap-1.5 rounded-full px-3.5 py-1.5 text-[11px] font-medium tracking-[0.14em] uppercase transition-colors duration-200 ${
                    isActive ? "text-black" : "text-white/62 hover:text-white"
                  }`}
                >
                  {isActive && (
                    <motion.span
                      layoutId="activeNavPill"
                      className="absolute inset-0 rounded-full"
                      style={{
                        backgroundColor: activeProduct.accent,
                        boxShadow: `0 0 22px ${activeProduct.accentSoft}`,
                      }}
                      transition={{ type: "spring", stiffness: 420, damping: 32 }}
                    />
                  )}
                  <ProductCategoryIcon
                    id={item.id}
                    className="relative z-10 h-3.5 w-3.5"
                    color={isActive ? "#050506" : item.id === "pendant" ? "#e6c68f" : item.accent}
                  />
                  <span className="relative z-10">{item.shortLabel}</span>
                </button>
              );
            })}
          </nav>

          {/* Right actions */}
          <div className="flex items-center gap-2 sm:gap-3">
            <button
              type="button"
              onClick={() => onScrollToSection("specs")}
              className="hidden cursor-pointer rounded-full px-3 py-1.5 text-[11px] font-medium tracking-[0.12em] text-white/70 uppercase transition-colors hover:bg-white/6 hover:text-white lg:inline-flex"
            >
              Specs
            </button>
            <button
              type="button"
              onClick={() => onScrollToSection("catalog")}
              className="hidden cursor-pointer rounded-full px-3 py-1.5 text-[11px] font-medium tracking-[0.12em] text-white/70 uppercase transition-colors hover:bg-white/6 hover:text-white lg:inline-flex"
            >
              Catalog
            </button>

            <motion.button
              type="button"
              whileHover={{ scale: 1.03 }}
              whileTap={{ scale: 0.96 }}
              onClick={onOpenInquiry}
              className="btn-sheen hidden cursor-pointer items-center gap-1.5 rounded-full px-4 py-1.5 text-[11px] font-semibold tracking-[0.14em] text-black uppercase transition-shadow sm:inline-flex"
              style={{
                backgroundColor: activeProduct.accent,
                boxShadow: `0 0 24px ${activeProduct.accentSoft}`,
              }}
            >
              <BoutiqueBagIcon className="h-3.5 w-3.5" color="#050506" />
              <span>Reserve</span>
            </motion.button>

            {/* Mobile menu toggle */}
            <button
              type="button"
              onClick={() => setMobileOpen((v) => !v)}
              aria-label={mobileOpen ? "Close navigation menu" : "Open navigation menu"}
              className="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-full border border-white/12 bg-white/5 text-white/90 transition-colors hover:bg-white/10 md:hidden"
            >
              {mobileOpen ? <CloseCrossIcon className="h-4 w-4" /> : <MenuLinesIcon className="h-4 w-4" />}
            </button>
          </div>
        </div>
      </motion.header>

      {/* Mobile animated drawer */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            initial={{ opacity: 0, y: -16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }}
            transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
            className="fixed inset-x-4 top-[72px] z-40 rounded-3xl border border-white/14 bg-[#0a0a0d]/95 p-5 shadow-2xl backdrop-blur-2xl md:hidden"
          >
            <p className="mb-3 text-[10px] font-medium tracking-[0.26em] text-white/45 uppercase">
              Select Showcase
            </p>
            <div className="grid grid-cols-2 gap-2">
              {PRODUCTS.map((item, idx) => {
                const active = item.id === activeProduct.id;
                return (
                  <motion.button
                    key={item.id}
                    type="button"
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.04 }}
                    onClick={() => {
                      onSelectProduct(item.id);
                      setMobileOpen(false);
                    }}
                    className={`flex flex-col items-start rounded-2xl border p-3 text-left transition-all ${
                      active
                        ? "border-white/25 bg-white/10 text-white"
                        : "border-white/8 bg-white/[0.02] text-white/70"
                    }`}
                  >
                    <ProductCategoryIcon
                      id={item.id}
                      className="mb-2 h-4 w-4"
                      color={item.id === "pendant" && !active ? "#e6c68f" : item.accent}
                    />
                    <span className="text-[11px] font-medium tracking-[0.1em] uppercase">
                      {item.shortLabel}
                    </span>
                    <span className="mt-0.5 text-[9px] text-white/45">{item.brand}</span>
                  </motion.button>
                );
              })}
            </div>

            <div className="mt-4 flex flex-col gap-2 border-t border-white/10 pt-4">
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => {
                    onScrollToSection("specs");
                    setMobileOpen(false);
                  }}
                  className="rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5 text-xs font-medium tracking-[0.12em] text-white/80 uppercase"
                >
                  Specs
                </button>
                <button
                  type="button"
                  onClick={() => {
                    onScrollToSection("catalog");
                    setMobileOpen(false);
                  }}
                  className="rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5 text-xs font-medium tracking-[0.12em] text-white/80 uppercase"
                >
                  Catalog
                </button>
              </div>
              <button
                type="button"
                onClick={() => {
                  setMobileOpen(false);
                  onOpenInquiry();
                }}
                className="flex w-full items-center justify-center gap-2 rounded-xl px-4 py-3 text-xs font-semibold tracking-[0.16em] text-black uppercase"
                style={{ backgroundColor: activeProduct.accent }}
              >
                <span>Reserve {activeProduct.shortLabel}</span>
                <DiagonalArrowIcon className="h-3.5 w-3.5" color="#050506" />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
