import { useEffect, useMemo, useState } from "react";
import type { ProductShowcase } from "../data/products";

export type SequenceFrame = HTMLImageElement | ImageBitmap;

interface SequenceCacheEntry {
  images: SequenceFrame[];
  loaded: boolean[];
  inFlight: boolean[];
  loadedCount: number;
  evicted: boolean;
}

const cache = new Map<string, SequenceCacheEntry>();

function disposeEntry(entry: SequenceCacheEntry) {
  entry.evicted = true;
  for (let i = 0; i < entry.images.length; i++) {
    const item = entry.images[i];
    if (!item) continue;
    if (typeof ImageBitmap !== "undefined" && item instanceof ImageBitmap) {
      try {
        item.close();
      } catch {
        // Ignore already-closed bitmaps
      }
    } else if (item instanceof HTMLImageElement) {
      item.onload = null;
      item.onerror = null;
    }
  }
  entry.images.length = 0;
  entry.loaded.length = 0;
  entry.inFlight.length = 0;
}

function touchAndPruneCache(activeKey: string, maxEntries: number) {
  const activeEntry = cache.get(activeKey);
  if (activeEntry) {
    // Re-insert so Map iteration order tracks least-recently-used first
    cache.delete(activeKey);
    cache.set(activeKey, activeEntry);
  }
  while (cache.size > maxEntries) {
    const oldestKey = cache.keys().next().value;
    if (!oldestKey || oldestKey === activeKey) break;
    const oldest = cache.get(oldestKey);
    cache.delete(oldestKey);
    if (oldest) disposeEntry(oldest);
  }
}

function pad4(n: number) {
  return String(n).padStart(4, "0");
}

function selectSequencePrefix(product: ProductShowcase): {
  prefix: string;
  isCompact: boolean;
} {
  if (typeof window === "undefined") {
    return {
      prefix: product.stageFramePrefix ?? product.framePrefix,
      isCompact: false,
    };
  }
  const minDim = Math.min(window.innerWidth, window.innerHeight);
  const saveData = Boolean(
    (navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData,
  );
  // Serve all 120 frames at lighter 720p (q=72) on mobile/Data Saver
  const isCompact = window.innerWidth < 768 || minDim < 768 || saveData;
  const prefix = isCompact
    ? (product.mobileFramePrefix ?? product.framePrefix)
    : (product.stageFramePrefix ?? product.framePrefix);
  return { prefix, isCompact };
}

function buildLoadOrder(total: number): number[] {
  const order: number[] = [];
  const seen = new Set<number>();
  const push = (idx: number) => {
    if (idx < 0 || idx >= total || seen.has(idx)) return;
    seen.add(idx);
    order.push(idx);
  };

  // Pass 1: Hero frame + evenly spaced keyframes so scrolling works smoothly almost immediately
  push(0);
  for (let i = 10; i < total; i += 10) push(i);
  push(total - 1);

  // Pass 2: Medium density
  for (let i = 5; i < total; i += 5) push(i);

  // Pass 3: Even frames
  for (let i = 0; i < total; i += 2) push(i);

  // Pass 4: Remaining odd frames
  for (let i = 1; i < total; i += 2) push(i);

  return order;
}

function isReady(entry: SequenceCacheEntry, total: number): boolean {
  // Apple-style instant reveal: open immediately once hero frame 0001 is decoded
  return entry.loaded[0] || entry.loadedCount >= total;
}

export function useImageSequence(product: ProductShowcase) {
  const { prefix, isCompact } = useMemo(() => selectSequencePrefix(product), [product]);
  const cacheKey = `${product.id}:${prefix}`;

  const [state, setState] = useState<{
    images: SequenceFrame[];
    loaded: boolean[];
    progress: number;
    ready: boolean;
    complete: boolean;
  }>(() => {
    const existing = cache.get(cacheKey);
    if (existing && !existing.evicted) {
      return {
        images: existing.images,
        loaded: existing.loaded,
        progress: existing.loadedCount / product.totalFrames,
        ready: isReady(existing, product.totalFrames),
        complete: existing.loadedCount >= product.totalFrames,
      };
    }
    return {
      images: [],
      loaded: [],
      progress: 0,
      ready: false,
      complete: false,
    };
  });

  useEffect(() => {
    let active = true;
    const total = product.totalFrames;
    const useImageBitmap = !isCompact && typeof createImageBitmap === "function";
    // Keep 1 active product decoded at a time so mobile WebKit stays within memory bounds
    // and desktop ImageBitmaps stay cleanly bounded with explicit .close() cleanup on switch
    const maxCachedProducts = 1;

    let entry = cache.get(cacheKey);
    if (!entry || entry.evicted) {
      entry = {
        images: new Array<SequenceFrame>(total),
        loaded: new Array<boolean>(total).fill(false),
        inFlight: new Array<boolean>(total).fill(false),
        loadedCount: 0,
        evicted: false,
      };
      cache.set(cacheKey, entry);
    }
    touchAndPruneCache(cacheKey, maxCachedProducts);

    if (entry.loadedCount >= total) {
      setState({
        images: entry.images,
        loaded: entry.loaded,
        progress: 1,
        ready: true,
        complete: true,
      });
      return;
    }

    const currentEntry = entry;
    const controller = new AbortController();
    let lastEmitAt = 0;
    let lastReady = isReady(currentEntry, total);
    let emitTimer: number | null = null;

    const flushEmit = () => {
      emitTimer = null;
      if (!active || currentEntry.evicted) return;
      lastEmitAt = performance.now();
      const readyNow = isReady(currentEntry, total);
      lastReady = readyNow;
      setState({
        images: currentEntry.images,
        loaded: currentEntry.loaded,
        progress: currentEntry.loadedCount / total,
        ready: readyNow,
        complete: currentEntry.loadedCount >= total,
      });
    };

    const scheduleEmit = (force = false) => {
      if (!active || currentEntry.evicted) return;
      const readyNow = isReady(currentEntry, total);
      const completeNow = currentEntry.loadedCount >= total;
      const elapsed = performance.now() - lastEmitAt;

      if (force || completeNow || (readyNow && !lastReady) || elapsed >= 100) {
        if (emitTimer !== null) {
          window.clearTimeout(emitTimer);
          emitTimer = null;
        }
        flushEmit();
      } else if (emitTimer === null) {
        emitTimer = window.setTimeout(flushEmit, Math.max(16, 100 - elapsed));
      }
    };

    // Emit immediate snapshot if partially cached
    scheduleEmit(true);

    const queue = buildLoadOrder(total).filter(
      (idx) => !currentEntry.loaded[idx] && !currentEntry.inFlight[idx],
    );
    let cursor = 0;
    const concurrency = isCompact ? 6 : 8;

    const loadViaImage = (idx: number, url: string) =>
      new Promise<void>((resolve) => {
        if (currentEntry.evicted || currentEntry.loaded[idx]) {
          resolve();
          return;
        }
        const img = new Image();
        img.decoding = "async";

        let settled = false;
        const finalize = (ok: boolean) => {
          if (settled) return;
          settled = true;
          if (currentEntry.evicted) {
            resolve();
            return;
          }
          currentEntry.inFlight[idx] = false;
          if (ok) {
            currentEntry.images[idx] = img;
            currentEntry.loaded[idx] = true;
          }
          currentEntry.loadedCount += 1;
          scheduleEmit(idx === 0);
          resolve();
        };

        img.onload = () => {
          if (currentEntry.evicted) {
            resolve();
            return;
          }
          if (typeof img.decode === "function") {
            let timedOut = false;
            const timer = window.setTimeout(() => {
              timedOut = true;
              finalize(true);
            }, 1200);
            img
              .decode()
              .catch(() => {})
              .finally(() => {
                window.clearTimeout(timer);
                if (!timedOut) finalize(true);
              });
          } else {
            finalize(true);
          }
        };
        img.onerror = () => finalize(false);
        img.src = url;
      });

    const loadOne = async (idx: number) => {
      if (currentEntry.evicted || currentEntry.loaded[idx] || currentEntry.inFlight[idx]) {
        return;
      }
      currentEntry.inFlight[idx] = true;
      const url = `${prefix}${pad4(idx + 1)}.webp`;

      if (useImageBitmap) {
        try {
          const res = await fetch(url, { signal: controller.signal });
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          const blob = await res.blob();
          if (currentEntry.evicted || !active) {
            currentEntry.inFlight[idx] = false;
            return;
          }
          const bmp = await createImageBitmap(blob);
          if (currentEntry.evicted || !active) {
            bmp.close();
            currentEntry.inFlight[idx] = false;
            return;
          }
          currentEntry.inFlight[idx] = false;
          currentEntry.images[idx] = bmp;
          currentEntry.loaded[idx] = true;
          currentEntry.loadedCount += 1;
          scheduleEmit(idx === 0);
          return;
        } catch (err) {
          if ((err as DOMException)?.name === "AbortError") {
            currentEntry.inFlight[idx] = false;
            return;
          }
          // Fall back gracefully to HTMLImageElement if ImageBitmap decode fails
        }
      }

      await loadViaImage(idx, url);
    };

    const runWorker = async () => {
      while (active && !currentEntry.evicted && cursor < queue.length) {
        const nextIdx = queue[cursor];
        cursor += 1;
        await loadOne(nextIdx);
      }
    };

    const workerCount = Math.min(concurrency, queue.length);
    for (let w = 0; w < workerCount; w += 1) {
      void runWorker();
    }

    return () => {
      active = false;
      controller.abort();
      if (emitTimer !== null) {
        window.clearTimeout(emitTimer);
      }
    };
  }, [cacheKey, isCompact, prefix, product.totalFrames]);

  return state;
}
