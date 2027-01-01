(() => {
  const TOTAL_FRAMES = 120;
  const FRAME_PREFIX = "frames/frame_";
  const FRAME_EXT = ".webp";

  const canvas = document.getElementById("watchCanvas");
  const ctx = canvas.getContext("2d", { alpha: false });
  const scrollTrack = document.getElementById("scrollTrack");
  const loader = document.getElementById("loader");
  const loaderBar = document.getElementById("loaderBar");
  const loaderText = document.getElementById("loaderText");
  const frameCounter = document.getElementById("frameCounter");
  const scrollPct = document.getElementById("scrollPct");
  const scrubRange = document.getElementById("scrubRange");
  const playBtn = document.getElementById("playBtn");
  const playIcon = document.getElementById("playIcon");
  const playLabel = document.getElementById("playLabel");
  const topBtn = document.getElementById("topBtn");
  const beats = Array.from(document.querySelectorAll(".story-beat"));

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const images = new Array(TOTAL_FRAMES);
  const loaded = new Array(TOTAL_FRAMES).fill(false);

  let loadedCount = 0;
  let targetProgress = 0;
  let currentProgress = 0;
  let lastDrawnIdx = -1;
  let isPlaying = false;
  let playStartTime = 0;
  let playBaseProgress = 0;
  let isUserScrubbing = false;

  const pad4 = (n) => String(n).padStart(4, "0");
  const pad3 = (n) => String(n).padStart(3, "0");
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

  function resizeCanvas() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = window.innerWidth;
    const h = window.innerHeight;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    canvas.style.width = `${w}px`;
    canvas.style.height = `${h}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    lastDrawnIdx = -1;
    drawFrame(Math.round(currentProgress * (TOTAL_FRAMES - 1)));
  }

  function findBestLoadedFrame(idx) {
    if (loaded[idx]) return idx;
    for (let d = 1; d < TOTAL_FRAMES; d++) {
      if (idx - d >= 0 && loaded[idx - d]) return idx - d;
      if (idx + d < TOTAL_FRAMES && loaded[idx + d]) return idx + d;
    }
    return -1;
  }

  function drawFrame(rawIdx) {
    const idx = clamp(rawIdx, 0, TOTAL_FRAMES - 1);
    const best = findBestLoadedFrame(idx);
    if (best === -1) return;
    if (best === lastDrawnIdx) return;

    const img = images[best];
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, vw, vh);

    const imgRatio = img.naturalWidth / img.naturalHeight;
    const viewRatio = vw / vh;

    // Contain-fit so the full exploded watch stays visible on any aspect ratio
    let drawW, drawH;
    if (viewRatio > imgRatio) {
      drawH = vh;
      drawW = drawH * imgRatio;
    } else {
      drawW = vw;
      drawH = drawW / imgRatio;
    }
    const dx = (vw - drawW) * 0.5;
    const dy = (vh - drawH) * 0.5;
    ctx.drawImage(img, dx, dy, drawW, drawH);
    lastDrawnIdx = best;
  }

  function updateBeats(progress) {
    for (const el of beats) {
      const start = parseFloat(el.dataset.start);
      const end = parseFloat(el.dataset.end);
      const fade = parseFloat(el.dataset.fade || "0.05");
      let alpha = 0;
      if (progress >= start && progress <= end) {
        const inA = start <= 0 ? 1 : clamp((progress - start) / fade, 0, 1);
        const outA = end >= 1 ? 1 : clamp((end - progress) / fade, 0, 1);
        alpha = Math.min(inA, outA);
      }
      const isCentered = el.classList.contains("beat-top-center");
      const shiftY = (1 - alpha) * 16;
      el.style.opacity = alpha.toFixed(3);
      el.style.transform = isCentered
        ? `translate(-50%, ${shiftY.toFixed(1)}px)`
        : `translateY(${shiftY.toFixed(1)}px)`;
    }
  }

  function readScrollProgress() {
    const rect = scrollTrack.getBoundingClientRect();
    const scrollable = Math.max(1, scrollTrack.offsetHeight - window.innerHeight);
    return clamp(-rect.top / scrollable, 0, 1);
  }

  function setScrollToProgress(p) {
    const scrollable = Math.max(1, scrollTrack.offsetHeight - window.innerHeight);
    window.scrollTo({ top: scrollTrack.offsetTop + p * scrollable, behavior: "auto" });
  }

  function stopAutoPlay() {
    if (!isPlaying) return;
    isPlaying = false;
    playIcon.innerHTML = "&#9654;";
    playLabel.textContent = "Play";
  }

  function startAutoPlay() {
    isPlaying = true;
    playStartTime = performance.now();
    playBaseProgress = currentProgress >= 0.99 ? 0 : currentProgress;
    playIcon.innerHTML = "&#10074;&#10074;";
    playLabel.textContent = "Pause";
  }

  function tick(now) {
    if (isPlaying) {
      const durationMs = 6800; // smooth full showcase loop
      const elapsed = (now - playStartTime) / durationMs;
      const p = (playBaseProgress + elapsed) % 1.0;
      targetProgress = p;
      currentProgress = p;
      setScrollToProgress(p);
    } else if (!isUserScrubbing) {
      targetProgress = readScrollProgress();
      const lerp = reducedMotion ? 1.0 : 0.14;
      currentProgress += (targetProgress - currentProgress) * lerp;
      if (Math.abs(targetProgress - currentProgress) < 0.0004) {
        currentProgress = targetProgress;
      }
    }

    const frameIdx = Math.round(currentProgress * (TOTAL_FRAMES - 1));
    drawFrame(frameIdx);
    updateBeats(currentProgress);

    frameCounter.textContent = `${pad3(frameIdx + 1)} / ${TOTAL_FRAMES}`;
    scrollPct.textContent = `${Math.round(currentProgress * 100)}%`;
    if (!isUserScrubbing) {
      scrubRange.value = String(frameIdx);
    }

    requestAnimationFrame(tick);
  }

  function preloadFrames() {
    const hideLoaderIfReady = () => {
      const pct = Math.round((loadedCount / TOTAL_FRAMES) * 100);
      loaderBar.style.width = `${pct}%`;
      loaderText.textContent = `Loading sequence ${pct}%`;
      // Reveal experience as soon as frames finish loading (or >= 15% + frame 1 if huge latency)
      if (loadedCount === TOTAL_FRAMES || (loaded[0] && loadedCount >= 24 && loader.dataset.opened !== "1")) {
        if (loadedCount === TOTAL_FRAMES) {
          loader.classList.add("is-hidden");
        } else if (loadedCount >= 24) {
          loader.dataset.opened = "1";
          setTimeout(() => loader.classList.add("is-hidden"), 250);
        }
      }
    };

    for (let i = 0; i < TOTAL_FRAMES; i++) {
      const img = new Image();
      img.decoding = "async";
      img.onload = () => {
        loaded[i] = true;
        loadedCount++;
        if (i === 0) drawFrame(0);
        hideLoaderIfReady();
      };
      img.onerror = () => {
        loadedCount++;
        hideLoaderIfReady();
      };
      img.src = `${FRAME_PREFIX}${pad4(i + 1)}${FRAME_EXT}`;
      images[i] = img;
    }
  }

  // Controls
  scrubRange.addEventListener("input", () => {
    stopAutoPlay();
    isUserScrubbing = true;
    const p = Number(scrubRange.value) / (TOTAL_FRAMES - 1);
    targetProgress = p;
    currentProgress = p;
    setScrollToProgress(p);
  });

  scrubRange.addEventListener("change", () => {
    isUserScrubbing = false;
  });

  playBtn.addEventListener("click", () => {
    if (isPlaying) stopAutoPlay();
    else startAutoPlay();
  });

  topBtn.addEventListener("click", () => {
    stopAutoPlay();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  window.addEventListener("wheel", stopAutoPlay, { passive: true });
  window.addEventListener("touchstart", stopAutoPlay, { passive: true });
  window.addEventListener("resize", resizeCanvas);

  resizeCanvas();
  preloadFrames();
  requestAnimationFrame(tick);
})();
