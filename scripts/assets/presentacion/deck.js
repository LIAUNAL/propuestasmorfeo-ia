/* Navigation of the graduate defense deck. Same behaviour as the PIML deck
   (LIAUNAL/presentacion-piml, DeckShell.jsx and Rail.jsx) without React: the rail
   with one dot per slide, arrows, Home/End, F for focus mode, swipe, and MathJax
   only on the current slide and its neighbours. */
(() => {
  "use strict";
  const MATH_WINDOW = 2;
  const app = document.querySelector(".deck-app");
  const slides = Array.from(document.querySelectorAll(".slide"));
  const modules = Array.from(document.querySelectorAll(".rail-module"));
  const counter = document.getElementById("counter");
  const prev = document.getElementById("prev");
  const next = document.getElementById("next");
  const storageKey = `morfeo-tesis:${app.dataset.deck}`;
  const typeset = new Set();
  let current = -1;

  document.querySelectorAll("img[data-logo]").forEach((image) => {
    image.src = document.getElementById(`logo-${image.dataset.logo}`).src;
  });

  const firstOf = (module) => slides.findIndex((slide) => slide.dataset.module === module);

  modules.forEach((module) => {
    const dots = module.querySelector(".rail-dots");
    slides.forEach((slide, index) => {
      if (slide.dataset.module !== module.dataset.module) return;
      const pip = document.createElement("button");
      pip.type = "button";
      pip.className = "rail-pip";
      pip.dataset.slide = index;
      pip.setAttribute("aria-label", slide.getAttribute("aria-label") || String(index + 1));
      pip.addEventListener("click", () => show(index));
      dots.appendChild(pip);
    });
    module.querySelector(".rail-title").addEventListener("click", () => show(firstOf(module.dataset.module)));
  });
  const pips = Array.from(document.querySelectorAll(".rail-pip"));

  function typesetAround(index) {
    const math = window.MathJax;
    if (!math || !math.typesetPromise) return;
    const pending = [];
    for (let i = index - MATH_WINDOW; i <= index + MATH_WINDOW; i += 1) {
      if (!slides[i] || typeset.has(i)) continue;
      typeset.add(i);
      if (slides[i].hasAttribute("data-math")) pending.push(slides[i]);
    }
    if (pending.length) {
      math.startup.promise = math.startup.promise
        .then(() => math.typesetPromise(pending))
        .catch((error) => console.error("MathJax", error));
    }
  }

  function show(target) {
    const index = Math.max(0, Math.min(target, slides.length - 1));
    if (index === current) return;
    current = index;
    slides.forEach((slide, i) => {
      slide.classList.toggle("is-active", i === index);
      slide.setAttribute("aria-hidden", i === index ? "false" : "true");
    });
    const slide = slides[index];
    app.className = `deck-app tone-${slide.dataset.tone}`;
    modules.forEach((module) => {
      const active = module.dataset.module === slide.dataset.module;
      if (active && !module.classList.contains("is-active-module") && module.scrollIntoView) {
        module.scrollIntoView({ block: "nearest", inline: "center" });
      }
      module.classList.toggle("is-active-module", active);
    });
    pips.forEach((pip) => pip.classList.toggle("is-active", Number(pip.dataset.slide) === index));
    counter.textContent = `${String(index + 1).padStart(2, "0")} / ${slides.length}`;
    prev.disabled = index === 0;
    next.disabled = index === slides.length - 1;
    try { sessionStorage.setItem(storageKey, String(index)); } catch (_) { /* file:// without storage */ }
    typesetAround(index);
  }

  prev.addEventListener("click", () => show(current - 1));
  next.addEventListener("click", () => show(current + 1));
  document.querySelectorAll("[data-goto]").forEach((button) => {
    button.addEventListener("click", () => show(firstOf(button.dataset.goto)));
  });
  window.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const onButton = event.target instanceof Element && event.target.closest("button");
    if (event.key === "ArrowRight" || event.key === "PageDown" || (event.key === " " && !onButton)) {
      event.preventDefault();
      show(current + 1);
    } else if (event.key === "ArrowLeft" || event.key === "PageUp") {
      event.preventDefault();
      show(current - 1);
    } else if (event.key === "Home") {
      show(0);
    } else if (event.key === "End") {
      show(slides.length - 1);
    } else if (event.key.toLowerCase() === "f") {
      document.body.classList.toggle("focus-mode");
    }
  });
  let touchX = 0;
  window.addEventListener("touchstart", (event) => { touchX = event.changedTouches[0].screenX; }, { passive: true });
  window.addEventListener("touchend", (event) => {
    const delta = event.changedTouches[0].screenX - touchX;
    if (Math.abs(delta) > 40) show(current + (delta < 0 ? 1 : -1));
  }, { passive: true });

  let saved = 0;
  try { saved = Number(sessionStorage.getItem(storageKey)) || 0; } catch (_) { /* same as above */ }
  show(saved);
  if (window.MathJax && window.MathJax.startup) window.MathJax.startup.promise.then(() => typesetAround(current));
})();
