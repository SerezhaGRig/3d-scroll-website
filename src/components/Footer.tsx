import { PRODUCTS, type ProductId, type ProductShowcase } from "../data/products";
import { AtelierCrestIcon, LineArrowUpIcon, ProductCategoryIcon } from "./LuxuryIcons";

interface FooterProps {
  activeProduct: ProductShowcase;
  onSelectProduct: (id: ProductId) => void;
  onOpenInquiry: () => void;
}

export function Footer({ activeProduct, onSelectProduct, onOpenInquiry }: FooterProps) {
  return (
    <footer className="relative z-20 border-t border-white/10 bg-[#030304]/84 px-5 py-16 backdrop-blur-[2px] sm:px-8 lg:px-14">
      <div className="mx-auto grid max-w-[1320px] gap-10 md:grid-cols-4">
        <div className="md:col-span-2">
          <div className="flex items-center gap-2.5">
            <AtelierCrestIcon className="h-5 w-5" color={activeProduct.accent} />
            <span className="text-xs font-semibold tracking-[0.28em] text-white uppercase">
              Atelier Catalog
            </span>
          </div>
          <p className="mt-4 max-w-md text-sm leading-relaxed font-light text-white/55">
            Four procedural luxury studies—horology, two haute joaillerie
            creations, and haute parfumerie—crafted in Blender Cycles and brought
            to life through scroll-driven cinema.
          </p>
          <button
            type="button"
            onClick={onOpenInquiry}
            className="mt-6 inline-flex cursor-pointer items-center gap-2 rounded-full border border-white/14 bg-white/[0.04] px-4 py-2 text-[11px] font-medium tracking-[0.14em] text-white/85 uppercase transition-colors hover:border-white/30 hover:bg-white/[0.09]"
          >
            Private Client Inquiry
          </button>
        </div>

        <div>
          <p className="mb-3 text-[10px] font-medium tracking-[0.24em] text-white/40 uppercase">
            Experiences
          </p>
          <ul className="space-y-2.5 text-sm">
            {PRODUCTS.map((p) => (
              <li key={p.id}>
                <button
                  type="button"
                  onClick={() => onSelectProduct(p.id)}
                  className={`inline-flex cursor-pointer items-center gap-2 transition-colors ${
                    p.id === activeProduct.id
                      ? "text-white"
                      : "text-white/55 hover:text-white"
                  }`}
                >
                  <ProductCategoryIcon
                    id={p.id}
                    className="h-3.5 w-3.5"
                    color={p.id === "pendant" ? "#e6c68f" : p.accent}
                  />
                  <span>
                    {p.shortLabel} &mdash;{" "}
                    <span className="text-white/40">{p.brand}</span>
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <p className="mb-3 text-[10px] font-medium tracking-[0.24em] text-white/40 uppercase">
            Navigation
          </p>
          <ul className="space-y-2 text-xs text-white/55">
            <li className="flex items-center justify-between gap-4">
              <span>Animate</span>
              <kbd className="tabular-mono rounded border border-white/14 bg-white/5 px-2 py-0.5 text-[10px] text-white/80">
                Scroll
              </kbd>
            </li>
            <li className="flex items-center justify-between gap-4">
              <span>Switch Piece</span>
              <kbd className="tabular-mono rounded border border-white/14 bg-white/5 px-2 py-0.5 text-[10px] text-white/80">
                1 &ndash; 4
              </kbd>
            </li>
          </ul>
        </div>
      </div>

      <div className="mx-auto mt-14 flex max-w-[1320px] flex-col items-center justify-between gap-4 border-t border-white/8 pt-6 text-xs text-white/40 sm:flex-row">
        <span>&copy; 2026 Atelier Catalog &middot; Private Digital Flagship</span>
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
          className="inline-flex cursor-pointer items-center gap-1.5 tracking-[0.16em] text-white/60 uppercase transition-colors hover:text-white"
        >
          Back to top
          <LineArrowUpIcon className="h-3.5 w-3.5" />
        </button>
      </div>
    </footer>
  );
}
