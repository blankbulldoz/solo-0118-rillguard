import { el, select, request, notify } from "./common.js";
let revision, picked, instance;
export function profile(view) {
  const p = view.profile;
  if (p.revision !== revision || view.process.instance !== instance) {
    revision = p.revision;
    instance = view.process.instance;
    picked = p.width;
    select("widths", (b) => +b.textContent === picked);
  }
  el("revision").textContent = "第 " + revision + " 代";
  el("profile").textContent =
    `当前每格 ${p.width} 个扇区。调整仅影响新申请，在途操作沿用原格宽。`;
  el("undo").disabled = view.history.length < 2;
}
export function controls(refresh) {
  el("widths").onclick = (e) => {
    if (e.target.tagName !== "BUTTON") return;
    picked = +e.target.textContent;
    select("widths", (b) => +b.textContent === picked);
  };
  async function change(undo) {
    try {
      const result = await request(
        undo ? "undo" : "tune",
        undo ? { revision } : { revision, width: picked },
      );
      notify(
        `第 ${result.revision} 代已生效，每格 ${result.width} 个扇区。原代在途 ${result.running.length + result.waiting.length} 笔`,
      );
    } catch (err) {
      notify(err.message);
    }
    refresh();
  }
  el("apply").onclick = () => change(false);
  el("undo").onclick = () => change(true);
}
