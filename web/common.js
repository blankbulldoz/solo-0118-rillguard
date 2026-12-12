export const el = (id) => document.getElementById(id);
export const kinds = { read: "读取", fill: "填充", xor: "异或" };
export const volumes = { jade: "青砾", rust: "赤砾" };
export const states = {
  waiting: "等待中",
  running: "执行中",
  cancelled: "已撤回",
  failed: "访问失败",
  mismatch: "摘要不符",
  done: "完成",
};
export const span = (a, b) => `[${a}, ${b})`;
let timer;
export function notify(text) {
  clearTimeout(timer);
  el("toast").textContent = text;
  el("toast").hidden = false;
  timer = setTimeout(() => (el("toast").hidden = true), 3500);
}
export function select(id, selected) {
  for (const btn of el(id).children)
    btn.setAttribute("aria-pressed", selected(btn));
}
export async function request(action, data) {
  const options = data
    ? {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      }
    : {};
  const reply = await fetch("/rill/" + action, options);
  const result = await reply.json();
  if (!reply.ok) throw Error(result.error);
  return result;
}
