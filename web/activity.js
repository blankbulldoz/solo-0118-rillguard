import { el, states, kinds, volumes, span, request, notify } from "./common.js";
import { receipt } from "./details.js";
export function activity(view, refresh) {
  const running = view.live.filter((t) => t.state === "running").length;
  el("used").textContent = `${running} / ${view.slots}`;
  el("queued").textContent = view.live.length - running;
  el("p95").textContent = view.p95 == null ? "—" : view.p95 + " ms";
  el("done").textContent = view.totals.done || 0;
  const rows = el("rows"),
    data = [...view.live, ...view.recent];
  if (!data.length) {
    rows.innerHTML =
      '<tr><td class="empty" colspan="7">还没有操作。提交一次读取，或模拟相邻写入来观察等待。</td></tr>';
    return;
  }
  const kept = new Map(
    Array.from(rows.children).map((r) => [+r.dataset.id, r]),
  );
  data.forEach((t, index) => {
    const row = kept.get(t.id) || document.createElement("tr");
    row.dataset.id = t.id;
    const values = [
      "#" + t.id,
      volumes[t.volume] + " · " + kinds[t.kind],
      span(t.start, t.end),
      "第 " + t.revision + " 代",
      states[t.state],
      `${t.wait_ms.toFixed(1)} / ${t.run_ms.toFixed(1)}`,
    ];
    while (row.cells.length < 7) row.insertCell();
    values.forEach((value, i) => (row.cells[i].textContent = value));
    row.cells[4].className = t.state;
    const cell = row.cells[6];
    if (cell.dataset.state !== t.state) {
      cell.dataset.state = t.state;
      cell.innerHTML = '<button class="plain">详情</button>';
      if (t.state === "waiting") {
        const btn = document.createElement("button");
        btn.className = "plain";
        btn.textContent = "撤回";
        btn.onclick = async () => {
          try {
            await request("withdraw", { id: t.id });
            notify(`已撤回 #${t.id}`);
          } catch (err) {
            notify(err.message);
          }
          refresh();
        };
        cell.append(btn);
      }
    }
    cell.firstChild.onclick = () => receipt(t);
    if (row !== rows.children[index])
      rows.insertBefore(row, rows.children[index] || null);
  });
  while (rows.children.length > data.length) rows.lastChild.remove();
}
