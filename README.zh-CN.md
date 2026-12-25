# FPGA Multi-Agent Workflow

[English](README.md) · [协作手册](playbook.zh-CN.md) · [流程图](https://leecdiang.com/fpga-multi-agent-workflow/#workflow-zh) · [分工表](https://leecdiang.com/fpga-multi-agent-workflow/#roles-zh)

过去半年做 FPGA 网卡，我通常开三个会话。一个和我一起分析问题，一个在 EDA 服务器上看 RTL、跑仿真和编译，另一个通过 SSH 连到插着板卡的测试机。

我在不同的服务器上测过这张网卡。CPU 和内存性能好一些的那台，主机侧的瓶颈就没那么明显。所以两次测出来的带宽相差比较大时，我一般先看用的是哪台机器。

![FPGA 研发的三方协作流程。工程师确定验收条件，主 Agent 分派任务、核对两端记录。证据不足时补实验，修改 RTL 后做验证、回归、编译和板测。](docs/workflow.zh-CN.png)

## 换了镜像以后带宽降了，怎么查？

我会把问题拆开，分别发给两个会话。

**测试端**

> 先把两次测试的主机、板卡、镜像、驱动、CPU 绑核和流量参数列在一起。除了镜像，还有什么变了？把原始记录位置也带上，先别重跑。

**EDA 端**

> 按这两个镜像各自的编译记录查一下，实际用了哪版 RTL、哪些约束？列出数据通路上有差异的地方，先别启动编译。

**回到主 Agent 的会话**

> 把两次测试分别和编译记录对上。哪些条件跟着镜像一起变了？下一轮对照要固定哪些条件？

如果主机也换了，就很难说带宽下降是不是镜像造成的。我会选定一台机器，固定驱动、绑核和负载，确认可以上板后，按旧版、新版、旧版各测一次。换回旧版，带宽还是没恢复，就先查测试前后的主机和板卡状态。

如果只有新版反复变慢，再结合 EDA 端列出的改动，看对应接口的计数器或已有波形。比如，接收端是没拿到有效数据，还是收到了数据却一直在反压？这两种情况要查的逻辑就不一样。

![三个 Agent 的任务、问题和回传记录。包括 EDA 侧的七项工作和测试端的六种常用测试。](docs/roles.zh-CN.png)

## 在自己的项目里用

把[三份任务单](playbook.zh-CN.md#三份任务单)分别发给对应会话，填上自己的版本和验收条件即可。主 Agent 不限平台，EDA 端需要能访问工程，测试端需要能访问测试机。使用这些任务单无需安装 Skill。

## First Divergence · 握手时序仿真

[逐拍查看波形](https://leecdiang.com/fpga-multi-agent-workflow/#first-divergence-zh) · [下载离线网页](https://github.com/leecdiang/fpga-multi-agent-workflow/releases/latest/download/first-divergence.html)

测试端收到了四笔数据，计数器和发送端对得上。再看内容，预期的 `41、42、43、44` 却成了 `41、42、42、44`。网页使用 SystemVerilog 仿真数据和预设回复，可以离线运行。

<details>
<summary>查看逐笔记录和复现命令</summary>

| 工程师要核实的事 | 回复 |
| --- | --- |
| EDA 端怎样定义一次传输？ | 在时钟上升沿，`valid` 和 `ready` 同时为高。缓冲区从空状态开始，保序，采集到排空。 |
| 测试端看到六拍 `valid`，哪几拍真的接收了数据？ | 第 2、5、6、7 拍。第 3、4 拍处于反压状态，标签保持为 42。 |
| 主 Agent 接下来该向哪端要什么？ | 请测试端返回同一条记录中第 3 笔输入的拍号和标签，再请 EDA 端核对该拍的写使能。 |

这里要按第几笔传输来对齐。第 3 笔输入在第 5 拍进来，第 3 笔输出在第 6 拍出去。如果直接对比第 6 拍的输入和输出，输入已经是第 4 笔了。允许乱序的接口还需要事务标识和重试规则。

### 三组对照

| 组别 | 接收的输入 | 接收的输出 | 判断 |
| --- | --- | --- | --- |
| A | 41 42 **43** 44 | 41 42 **43** 44 | 这一组通过，留作对照。 |
| B | 41 42 **43** 44 | 41 42 **42** 44 | 输入正确，检查缓冲区在反压解除时有没有更新数据。 |
| C | 41 42 **42** 44 | 41 42 **42** 44 | 上游已经送来了重复标签，先查数据源。 |

B 组在[缓冲区](example/stage.sv)里注入了故障。第 5 拍接受了 43，寄存器却保留了旧值。C 组则由[测试平台](example/tb.sv)送出了两个 42。两组输出逐拍相同。

### 本地复现

```sh
git clone https://github.com/leecdiang/fpga-multi-agent-workflow.git
cd fpga-multi-agent-workflow
python3 verify.py
python3 verify.py --rtl
```

第一项检查传输顺序和反压期间的数据稳定性。最后一条命令需要 Icarus Verilog（`iverilog` 和 `vvp`），会重新仿真并核对网页里的 21 个样本。[查看自动检查记录](https://github.com/leecdiang/fpga-multi-agent-workflow/actions/workflows/replay.yml)

</details>

[MIT + NO CLAUDE（MITNC-1.0）](LICENSE) · 源码公开，保留第 2 条对 Anthropic 等主体的限制。
