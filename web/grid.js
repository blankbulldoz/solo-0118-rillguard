import { el, span } from "./common.js";
const mobile = matchMedia("(max-width:640px)");
const cells = [];
export function mountGrid(onPick) {
  function build() {
    const grid = el("grid");
    grid.replaceChildren();
    cells.length = 0;
    for (let i = 0; i < 256; i++) {
      if (i % (mobile.matches ? 16 : 32) === 0) {
        const label = document.createElement("span");
        label.textContent = String(i).padStart(3, "0");
        grid.append(label);
      }
      const cell = document.createElement("button");
      cell.title = `扇区 ${i}`;
      cell.setAttribute("aria-label", cell.title);
      cell.onclick = () => onPick(i);
      cells.push(cell);
      grid.append(cell);
    }
  }
  build();
  mobile.addEventListener("change", () => {
    build();
    onPick(+el("start").value);
  });
}
export function paint(view, volume) {
  const start = +el("start").value,
    end = start + +el("count").value;
  const width = view.profile.width;
  const lo = Math.floor(start / width) * width,
    hi = Math.ceil(end / width) * width;
  const valid =
    start >= 0 &&
    end <= 256 &&
    end > start &&
    end - start <= 64 &&
    Number.isInteger(start) &&
    Number.isInteger(end);
  el("range").textContent = valid ? span(start, end) : "选区无效";
  el("guard").textContent = valid ? span(lo, hi) : "—";
  const live = view.live.filter((t) => t.volume === volume);
  cells.forEach((cell, i) => {
    const active = live.find((t) => i >= t.start && i < t.end);
    cell.className =
      active?.state ||
      (valid && i >= start && i < end
        ? "pick"
        : valid && i >= lo && i < hi
          ? "cover"
          : "");
  });
}
