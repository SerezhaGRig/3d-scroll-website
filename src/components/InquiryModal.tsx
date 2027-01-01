import { useEffect, useState, type FormEvent } from "react";
import { AnimatePresence, motion } from "motion/react";
import { PRODUCTS, type ProductId, type ProductShowcase } from "../data/products";
import {
  BoutiqueBagIcon,
  CloseCrossIcon,
  CoutureCheckIcon,
  HairlineMinusIcon,
  HairlinePlusIcon,
  ProductCategoryIcon,
} from "./LuxuryIcons";

interface InquiryModalProps {
  open: boolean;
  defaultProduct: ProductShowcase;
  onClose: () => void;
}

export function InquiryModal({ open, defaultProduct, onClose }: InquiryModalProps) {
  const [selectedId, setSelectedId] = useState<ProductId>(defaultProduct.id);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [quantity, setQuantity] = useState(1);
  const [notes, setNotes] = useState("");
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    if (open) {
      setSelectedId(defaultProduct.id);
      setSubmitted(false);
    }
  }, [open, defaultProduct.id]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const product = PRODUCTS.find((p) => p.id === selectedId) ?? defaultProduct;

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!email.trim()) return;
    setSubmitted(true);
  };

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.25 }}
          onClick={onClose}
          className="fixed inset-0 z-50 grid place-items-center bg-black/80 p-4 backdrop-blur-lg"
          role="dialog"
          aria-modal="true"
          aria-label="Private client reservation"
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.94, y: 18 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 14 }}
            transition={{ type: "spring", stiffness: 360, damping: 30 }}
            onClick={(e) => e.stopPropagation()}
            className="relative w-full max-w-lg overflow-hidden rounded-3xl border border-white/14 bg-[#0b0b0e] p-6 shadow-[0_30px_90px_rgba(0,0,0,0.85)] sm:p-8"
          >
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-x-0 top-0 h-px"
              style={{
                background: `linear-gradient(90deg, transparent, ${product.accent}, transparent)`,
              }}
            />

            <button
              type="button"
              onClick={onClose}
              aria-label="Close modal"
              className="absolute right-5 top-5 flex h-8 w-8 cursor-pointer items-center justify-center rounded-full border border-white/10 bg-white/5 text-white/70 transition-colors hover:bg-white/12 hover:text-white"
            >
              <CloseCrossIcon className="h-4 w-4" />
            </button>

            {submitted ? (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="py-6 text-center"
              >
                <div
                  className="mx-auto mb-5 flex h-14 w-14 items-center justify-center rounded-full text-black"
                  style={{ backgroundColor: product.accent }}
                >
                  <CoutureCheckIcon className="h-6 w-6" color="#050506" />
                </div>
                <p
                  className="text-[10px] font-medium tracking-[0.28em] uppercase"
                  style={{ color: product.accent }}
                >
                  Reservation Logged (Demo)
                </p>
                <h3 className="font-serif-display mt-2 text-3xl text-white">
                  Request received.
                </h3>
                <p className="mx-auto mt-3 max-w-sm text-sm leading-relaxed text-white/60">
                  Saved locally for <span className="text-white">{quantity}&times; {product.brand}</span>.
                  A specialist preview confirmation would be sent to{" "}
                  <span className="text-white">{email}</span>.
                </p>
                <button
                  type="button"
                  onClick={onClose}
                  className="mt-7 inline-flex cursor-pointer items-center rounded-full border border-white/15 bg-white/8 px-6 py-2.5 text-xs font-medium tracking-[0.16em] text-white uppercase transition-colors hover:bg-white/15"
                >
                  Return to Showcase
                </button>
              </motion.div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-5">
                <div>
                  <p
                    className="text-[10px] font-medium tracking-[0.28em] uppercase"
                    style={{ color: product.accent }}
                  >
                    Private Client Inquiry
                  </p>
                  <h3 className="font-serif-display mt-1 text-3xl text-white">
                    Reserve {product.brand}
                  </h3>
                  <p className="mt-1 text-xs text-white/50">
                    {product.priceLabel} &middot; {product.leadTime}
                  </p>
                </div>

                {/* Piece selector */}
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                  {PRODUCTS.map((p) => {
                    const active = p.id === selectedId;
                    return (
                      <button
                        key={p.id}
                        type="button"
                        onClick={() => setSelectedId(p.id)}
                        className={`inline-flex cursor-pointer items-center justify-center gap-1.5 rounded-xl border px-2 py-2.5 text-[11px] font-medium tracking-[0.08em] uppercase transition-all ${
                          active
                            ? "border-transparent text-black"
                            : "border-white/10 bg-white/[0.03] text-white/65 hover:border-white/25 hover:text-white"
                        }`}
                        style={{
                          backgroundColor: active ? p.accent : undefined,
                        }}
                      >
                        <ProductCategoryIcon
                          id={p.id}
                          className="h-3.5 w-3.5"
                          color={active ? "#050506" : p.accent}
                        />
                        <span>{p.shortLabel}</span>
                      </button>
                    );
                  })}
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <label className="block">
                    <span className="mb-1.5 block text-[10px] tracking-[0.18em] text-white/50 uppercase">
                      Full Name
                    </span>
                    <input
                      type="text"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      placeholder="Alex Mercer"
                      className="w-full rounded-xl border border-white/12 bg-black/60 px-3.5 py-2.5 text-sm text-white placeholder-white/28 outline-none transition-colors focus:border-white/35"
                    />
                  </label>

                  <label className="block">
                    <span className="mb-1.5 block text-[10px] tracking-[0.18em] text-white/50 uppercase">
                      Email *
                    </span>
                    <input
                      type="email"
                      required
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="alex@atelier.com"
                      className="w-full rounded-xl border border-white/12 bg-black/60 px-3.5 py-2.5 text-sm text-white placeholder-white/28 outline-none transition-colors focus:border-white/35"
                    />
                  </label>
                </div>

                <div className="flex items-center justify-between rounded-xl border border-white/10 bg-white/[0.02] px-4 py-2.5">
                  <span className="text-xs tracking-[0.14em] text-white/65 uppercase">
                    Quantity
                  </span>
                  <div className="flex items-center gap-3">
                    <button
                      type="button"
                      onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                      aria-label="Decrease quantity"
                      className="flex h-7 w-7 cursor-pointer items-center justify-center rounded-full border border-white/14 bg-white/5 text-white hover:bg-white/12"
                    >
                      <HairlineMinusIcon className="h-3.5 w-3.5" />
                    </button>
                    <span className="tabular-mono w-5 text-center text-sm text-white">
                      {quantity}
                    </span>
                    <button
                      type="button"
                      onClick={() => setQuantity((q) => Math.min(10, q + 1))}
                      aria-label="Increase quantity"
                      className="flex h-7 w-7 cursor-pointer items-center justify-center rounded-full border border-white/14 bg-white/5 text-white hover:bg-white/12"
                    >
                      <HairlinePlusIcon className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>

                <label className="block">
                  <span className="mb-1.5 block text-[10px] tracking-[0.18em] text-white/50 uppercase">
                    Bespoke Notes
                  </span>
                  <textarea
                    rows={2}
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    placeholder="Sizing, engraving, finish request, or private viewing date..."
                    className="w-full resize-none rounded-xl border border-white/12 bg-black/60 px-3.5 py-2.5 text-sm text-white placeholder-white/28 outline-none transition-colors focus:border-white/35"
                  />
                </label>

                <motion.button
                  type="submit"
                  whileHover={{ scale: 1.015 }}
                  whileTap={{ scale: 0.97 }}
                  className="btn-sheen flex w-full cursor-pointer items-center justify-center gap-2 rounded-full px-5 py-3 text-xs font-semibold tracking-[0.18em] text-black uppercase"
                  style={{
                    backgroundColor: product.accent,
                    boxShadow: `0 0 28px ${product.accentSoft}`,
                  }}
                >
                  <BoutiqueBagIcon className="h-3.5 w-3.5" color="#050506" />
                  <span>Submit Reservation</span>
                </motion.button>
              </form>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
