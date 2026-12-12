# 砺格 · Rillguard

在一个 Python 进程中对两块临时卷执行并发读、填充和异或。打开中文网页可看进度、检查冲突、带流量切换保护格，再按票号读回结果。数据只用于隔离环境中的存储演练。每次启动都会新建两块 1 MiB 临时卷。

## 启动

需要 Linux 或 macOS、Python 3.11 以上及可写临时目录。只用标准库。进入项目根目录运行以下命令，浏览器打开 `http://127.0.0.1:8718/`。

```sh
python3 -m compileall -q rill flow serve.py
python3 serve.py
```

`RILL_HOST` 默认为本机环回地址，`RILL_PORT` 默认为 8718。也可以用隔离的 Linux 容器。仅在受信任本机访问，服务没有用户隔离，能访问端口的客户端均可改写合成数据。

```sh
docker build -t rillguard:local .
docker run --rm --name rill-demo -p 127.0.0.1:8718:8718 rillguard:local
```

容器内可以用 `docker exec rill-demo python3 -m flow.load near --details`。使用本机 Python 时直接在另一终端运行下列命令。负载会改写青砾卷。

```sh
python3 -m flow.load near --rounds 8 --details
python3 -m flow.load same --rounds 8
python3 -m flow.load far --rounds 8
python3 -m flow.watch --samples 20 --interval 100
python3 -m flow.capture
```

## 第一次操作

1. 保留默认选区读取青砾卷，打开操作流详情。新卷的 `[12,20)` 首字节依次为 12 到 19。复制结果摘要，选填充并填入前置摘要，提交两次。第一次写入默认值 85，第二次摘要不符，卷内容维持第一次结果。
2. 点“模拟相邻写入”，确认后可在操作流展开等待票，观察保护范围和冲突票号。运行期间把保护格从 16 改为 1。核对在途票和后来票的保护代，尝试撤回一个仍在等待的请求。复原会生成下一代。网页演示每路 5 笔，每区 60 毫秒。
3. `flow.load` 使用四路各自串行的异或写，掩码分别为 1、2、4、8，每笔 4 区，每区 8 毫秒。`near` 起点为 0、4、8、12，`same` 都为 0，`far` 为 0、64、128、192。每路默认 8 笔，偶数轮完整跑完且无其他写时字节应恢复。可在另一终端同时用 `flow.watch` 采集实例、资源、保护代、在途进度和等待依赖。网页和采样都是瞬时观察，不能据此断言两次采样之间没有操作。
4. 负载结果 `ops_s` 是本轮完成笔数除以四路总墙钟秒数。`latency_p95` 从发送到取得终态，`wait_p95` 仅统计服务端等待，均以毫秒计，取升序第 95 百分位向上取整。网页等待统计覆盖最近 100 笔实际执行且结束的请求。比较档位时保持客户端、卷起点、轮次和每区占用一致。`pace` 是每区额外占用下限，调度和文件操作另计。

## 公开接口

`GET /rill/view` 取现场。余下入口都用 `POST /rill/操作名` 和 JSON 对象，最多 8192 字节。以下 Python 片段可在根目录用已启动的服务运行。

```python
from flow.client import Client
c = Client()
v = c.call('view')
t = c.call('submit', volume='rust', start=48, count=16, kind='xor', value=7, pace=20)
print(c.call('inspect', id=t['id'], wait=10))
change = c.call('tune', revision=v['profile']['revision'], width=1)
print(change, c.finish(t['id']))
print(c.call('undo', revision=change['revision']))
print(c.operate(volume='rust', start=48, count=16, kind='read'))
```

| 操作名 | 输入与语义 |
| --- | --- |
| `submit` | `volume` 为 `jade` 或 `rust`，`start` 为 0 至 255，`count` 为 1 至 64，不能越过卷末。`kind` 为 `read`、`fill`、`xor`。后两者必填 `value` 字节，可带 `expected` 小写 SHA-256。`pace` 默认为 0，可选 0 至 80 毫秒。立即返回受理票。 |
| `inspect` | 输入 `id` 和可选 `wait`（0 至 5000 毫秒）。`waiting` 和 `running` 仍在途。`done`、`mismatch`、`cancelled`、`failed` 是终态。`heads` 按扇区顺序列出首字节，`before`、`after` 对整段字节求摘要。 |
| `withdraw` | 输入 `id`。只允许撤回等待者。撤回不会改写卷。 |
| `tune` 和 `undo` | 都需当前 `revision`，前者还需 `width`，取 1、4、16、64。后者重复发布紧邻上一代的宽度。返回的 `through` 为发布时最后受理的票号，还列出当时正在运行和等待的票号。 |
| `history` | `instance` 取自 `view.process`，`after` 是已读的结束位置，`limit` 为 1 至 64。返回 `next`、`through` 和 `receipts`。首次可用 `view.oldest_after`。这里的 `through` 为已结束数量。 |

无效参数返回 400，票号缺失返回 404，代际或状态冲突返回 409，回执窗口已滑过返回 410，排队已满返回 503。`mismatch` 表示执行时条件不成立，是正常终态。`flow.capture` 按结束顺序输出逐行 JSON，末行给出实例与边界。用 `--instance 实例号 --after 结束位置` 续读，没有末行的导出不能视为完整。监看和负载均可传 `--port`。Linux 进程信息中 `io` 来自本进程的 `/proc/self/io`，统计含服务本身的其他调用，不等同于介质字节。

## 独立演示

`python3 -m flow.demo conditional` 在随机环回端口开启独立服务、执行一次真实操作序列、打印可核验回执后关闭。末项可换为 `read`、`fill`、`xor`、`contention`、`inspect`、`withdraw`、`tune`、`undo`、`traffic`、`watch`、`history`。例如 `contention` 可看到相交读等待和另一卷并行，`history` 返回按结束顺序的四份回执及旧实例拒绝。详细约束见 [项目规格](PROJECT_SPEC.md)。自动化测试留待后续，当前构建和有界工作流检查见 `.project-runtime.json`。
