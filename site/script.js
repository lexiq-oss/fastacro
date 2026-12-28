// Seconds per run for a 30-page document, measured with bench/run.sh
const TIMES = {
  25: { fast: 0.62, acro: 4.59 },
  50: { fast: 0.67, acro: 6.72 },
  100: { fast: 0.65, acro: 17.08 },
  200: { fast: 0.76, acro: 90.06 },
  500: { fast: 0.82, acro: 1038.81 },
};
const form = document.querySelector(".controls");
const status = document.querySelector(".race .status");
const lanes = [...document.querySelectorAll(".lane")].map((el) => ({ key: el.dataset.lane, bar: el.querySelector("i"), clock: el.querySelector("output") }));
let frame = 0;

const words = (s) => (s < 60 ? `${s.toFixed(1)} seconds` : `${Math.floor(s / 60)} min ${Math.floor(s % 60)} s`);
const clock = (s, end) => (s < 60 ? `${s.toFixed(end && s < 1 ? 2 : 1)} s` : `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, "0")}`);
const chosen = () => TIMES[new FormData(form).get("n")];

function draw(times, t) {
  for (const { key, bar, clock: out } of lanes) {
    const now = Math.min(t, times[key]);
    bar.style.transform = `scaleX(${now / times[key]})`;
    out.textContent = clock(now, now === times[key]);
  }
}
function button(text, running) {
  const b = form.querySelector("button");
  b.classList.toggle("running", running);
  b.querySelector(".label").textContent = text;
}
/** At rest, the bars compare the two times on one scale. */
function rest() {
  cancelAnimationFrame(frame);
  const times = chosen();
  draw(times, Infinity);
  for (const { key, bar } of lanes) bar.style.transform = `scaleX(${Math.max(times[key] / times.acro, 0.004)})`;
  status.textContent = `acro takes ${Math.round(times.acro / times.fast)} times as long.`;
  button("Start both builds", false);
}
form.addEventListener("change", rest);
form.addEventListener("submit", (e) => {
  e.preventDefault();
  cancelAnimationFrame(frame);
  const times = chosen();
  const start = performance.now();
  let told = false;
  status.textContent = "Building both.";
  button("Start again", true);
  const tick = () => {
    const t = (performance.now() - start) / 1000;
    draw(times, t);
    if (!told && t >= times.fast) {
      told = true;
      status.textContent = `fastacro is done. acro needs ${words(times.acro)}.`;
    }
    if (t < times.acro) frame = requestAnimationFrame(tick);
    else status.textContent = `Both are done. acro took ${Math.round(times.acro / times.fast)} times as long.`;
  };
  tick();
});
rest();

// The one-line change: make it, or put it back.
const demo = document.querySelector(".demo");
demo.addEventListener("click", (e) => {
  const next = e.target.closest("[data-do]")?.dataset.do;
  if (!next) return;
  demo.dataset.state = next;
  demo.querySelector("[role=status] b").textContent = next === "open" ? "17.1 s" : "0.65 s";
  demo.querySelector(next === "open" ? ".yes" : ".undo").focus({ preventScroll: true });
});

for (const copy of document.querySelectorAll("[data-copy]")) {
  copy.addEventListener("click", async () => {
    const code = document.getElementById(copy.dataset.copy);
    try {
      await navigator.clipboard.writeText(code.textContent);
      copy.classList.add("done");
      setTimeout(() => copy.classList.remove("done"), 2000);
    } catch {
      getSelection().selectAllChildren(code);
    }
  });
}

// Example tabs. Without JavaScript every example is visible.
document.documentElement.classList.add("js");
const tabs = [...document.querySelectorAll("[role=tab]")];
function show(tab) {
  for (const t of tabs) {
    const on = t === tab;
    t.setAttribute("aria-selected", on);
    t.tabIndex = on ? 0 : -1;
    document.getElementById(t.getAttribute("aria-controls")).classList.toggle("on", on);
  }
  document.querySelector(".says").textContent = tab.dataset.says;
}
for (const [i, tab] of tabs.entries()) {
  tab.addEventListener("click", () => show(tab));
  tab.addEventListener("keydown", (e) => {
    const to = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault();
    const next = tabs[(to + tabs.length) % tabs.length];
    show(next);
    next.focus();
  });
}

// The eye in the mark follows the pointer.
const pupil = document.getElementById("pupil");
const mark = pupil.closest("svg");
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  addEventListener("pointermove", (e) => {
    const box = mark.getBoundingClientRect();
    if (box.bottom < 0 || box.top > innerHeight) return;
    const dx = e.clientX - (box.left + box.width * 0.39);
    const dy = e.clientY - (box.top + box.height * 0.39);
    const reach = Math.min(34, Math.hypot(dx, dy) / 4);
    const angle = Math.atan2(dy, dx);
    pupil.setAttribute("cx", 208 + Math.cos(angle) * reach);
    pupil.setAttribute("cy", 208 + Math.sin(angle) * reach);
  }, { passive: true });
}
