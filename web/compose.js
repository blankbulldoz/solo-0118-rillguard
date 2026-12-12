import { el, kinds, request, select, notify } from "./common.js";
export const choice = { volume: "jade", kind: "read" };
export function composer(redraw, refresh) {
  el("volumes").onclick = (e) => {
    if (!e.target.dataset.volume) return;
    choice.volume = e.target.dataset.volume;
    select("volumes", (b) => b.dataset.volume === choice.volume);
    redraw();
  };
  el("kinds").onclick = (e) => {
    if (!e.target.dataset.kind) return;
    choice.kind = e.target.dataset.kind;
    select("kinds", (b) => b.dataset.kind === choice.kind);
    el("valueBox").hidden = el("expectBox").hidden = choice.kind === "read";
    el("value").disabled = el("expected").disabled = choice.kind === "read";
    el("submit").textContent = `提交${kinds[choice.kind]} →`;
  };
  el("operation").oninput = () => {
    el("delay").textContent = el("pace").value + " 毫秒";
    redraw();
  };
  el("operation").onsubmit = async (event) => {
    event.preventDefault();
    const op = {
      ...choice,
      start: +el("start").value,
      count: +el("count").value,
      pace: +el("pace").value,
    };
    if (op.kind !== "read") {
      op.value = +el("value").value;
      if (el("expected").value) op.expected = el("expected").value;
    }
    try {
      const ticket = await request("submit", op);
      notify(`已受理 #${ticket.id}，可在操作流查看回执`);
      refresh();
    } catch (err) {
      notify(err.message);
    }
  };
}
