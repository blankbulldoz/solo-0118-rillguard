import { el, states, kinds, volumes, span } from "./common.js";
function show(title, data) {
  el("title").textContent = title;
  const list = document.createElement("dl");
  for (const [key, value] of Object.entries(data)) {
    if (value == null) continue;
    const term = document.createElement("dt"),
      item = document.createElement("dd");
    term.textContent = key;
    item.textContent = value;
    list.append(term, item);
  }
  el("body").replaceChildren(list);
  el("close").onclick = () => el("detail").close();
  el("detail").showModal();
}
export function receipt(t) {
  show(`#${t.id} · ${volumes[t.volume]}卷${kinds[t.kind]}`, {
    状态: states[t.state],
    实际范围: span(t.start, t.end),
    保护范围: span(...t.guard),
    保护代: t.revision,
    字节值: t.value,
    进度: `${t.progress} / ${t.end - t.start}`,
    等待毫秒: t.wait_ms,
    执行毫秒: t.run_ms,
    冲突票号: t.blockers?.join("、") || (t.state === "waiting" ? "暂无" : null),
    逐区首字节: t.heads?.join(" "),
    写前摘要: t.kind === "read" ? null : t.before,
    结果摘要: t.after,
    原因: t.error,
  });
}
export function processInfo(view) {
  const p = view.process;
  show("进程快照", {
    实例: p.instance,
    进程号: p.pid,
    运行秒数: p.uptime,
    处理器毫秒: p.cpu_ms,
    峰值内存: p.peak_kib + " KiB",
    读调用: p.io?.syscr,
    写调用: p.io?.syscw,
    已处理扇区: view.totals.sectors || 0,
    等待样本数: view.samples,
    近代格宽: view.history
      .map((x) => `${x.revision} 代 / ${x.width}`)
      .join("，"),
  });
}
