// Seconds per run for a 30-page document, measured with bench/run.sh
const TIMES = {
  25: { fast: 0.62, acro: 4.59 },
  50: { fast: 0.67, acro: 6.72 },
  100: { fast: 0.65, acro: 17.08 },
  200: { fast: 0.76, acro: 90.06 },
  500: { fast: 0.82, acro: 1038.81 },
};
const PAGES = 30;
const form = document.querySelector(".controls");
const status = document.querySelector(".status");
const lanes = [...document.querySelectorAll(".lane")].map((el) => {
  const pages = el.querySelector(".pages");
  pages.innerHTML = "<i></i>".repeat(PAGES);
  return { key: el.dataset.lane, cells: [...pages.children], clock: el.querySelector("output") };
});
let frame = 0;

const words = (s) => (s < 60 ? `${s.toFixed(1)} s` : `${Math.floor(s / 60)} min ${Math.floor(s % 60)} s`);
const clock = (s, end) => (s < 60 ? `${s.toFixed(end && s < 10 ? 2 : 1)} s` : `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, "0")}`);
const chosen = () => TIMES[new FormData(form).get("n")];

function draw(times, t) {
  for (const { key, cells, clock: out } of lanes) {
    const total = times[key];
    const now = Math.min(t, total);
    const done = Math.floor((now / total) * PAGES);
    cells.forEach((c, i) => c.classList.toggle("on", i < done));
    out.textContent = clock(now, now === total);
  }
}
function finish() {
  cancelAnimationFrame(frame);
  draw(chosen(), Infinity);
  status.textContent = "";
}
form.addEventListener("change", finish);
form.addEventListener("submit", (e) => {
  e.preventDefault();
  cancelAnimationFrame(frame);
  const times = chosen();
  const start = performance.now();
  let told = false;
  status.textContent = "";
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
finish();

for (const button of document.querySelectorAll("[data-copy]")) {
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(document.getElementById(button.dataset.copy).textContent);
      button.textContent = "Copied";
    } catch {
      button.textContent = "Press Ctrl+C";
      getSelection().selectAllChildren(document.getElementById(button.dataset.copy));
    }
    setTimeout(() => (button.textContent = "Copy"), 2000);
  });
}
