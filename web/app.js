import { el, request } from "./common.js";
import { mountGrid, paint } from "./grid.js";
import { composer, choice } from "./compose.js";
import { controls, profile } from "./profile.js";
import { activity } from "./activity.js";
import { processInfo } from "./details.js";
import { burst } from "./burst.js";
let view,
  pending = false;
function redraw() {
  if (view) paint(view, choice.volume);
}
async function refresh() {
  if (pending) return;
  pending = true;
  try {
    view = await request("view");
    el("link").textContent = "运行中";
    el("link").classList.remove("off");
    profile(view);
    redraw();
    activity(view, refresh);
  } catch (err) {
    el("link").textContent = "连接异常";
    el("link").classList.add("off");
    console.error(err);
  } finally {
    pending = false;
  }
}
mountGrid((i) => {
  el("start").value = i;
  el("count").value = Math.min(+el("count").value || 1, 256 - i);
  redraw();
});
composer(redraw, refresh);
controls(refresh);
el("process").onclick = () => view && processInfo(view);
el("burst").onclick = () => burst(choice.volume, refresh);
refresh();
setInterval(refresh, 450);
