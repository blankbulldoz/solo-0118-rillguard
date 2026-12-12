import { el, notify, request, volumes } from "./common.js";
export async function burst(volume, refresh) {
  if (
    !confirm(
      `将在${volumes[volume]}卷 0 到 15 号扇区提交四路异或写，每路 5 次，每扇区占用 60 毫秒。此操作会改变卷内字节。继续吗？`,
    )
  )
    return;
  const button = el("burst");
  button.disabled = true;
  button.textContent = "相邻写入中…";
  async function lane(i) {
    for (let n = 0; n < 5; n++) {
      let t = await request("submit", {
        volume,
        start: 4 * i,
        count: 4,
        kind: "xor",
        value: 1 << i,
        pace: 60,
      });
      while (["waiting", "running"].includes(t.state))
        t = await request("inspect", { id: t.id, wait: 1000 });
      if (t.state !== "done") throw Error(`操作 #${t.id} 未完成`);
    }
  }
  const results = await Promise.allSettled([0, 1, 2, 3].map(lane));
  const error = results.find((r) => r.status === "rejected");
  notify(error ? error.reason.message : "四路写入完成，共 20 笔");
  button.disabled = false;
  button.textContent = "模拟相邻写入 ↗";
  refresh();
}
