<img src="assets/first-divergence.svg" width="100%" alt="First Divergence — 工程师带领三个 AI Agent 调试 FPGA。第 3 笔数据进入时是 43，离开时却变成了 42。">

**[打开中文波形实验室](https://leecdiang.github.io/first-divergence/#zh)** &nbsp;·&nbsp; [三方协作手册](playbook.zh-CN.md) &nbsp;·&nbsp; [下载离线版](https://github.com/leecdiang/first-divergence/releases/latest/download/first-divergence.html) &nbsp;·&nbsp; [English](README.md)

## 进了四笔，出了四笔，可以验收吗？

缓冲区两侧的计数器都显示 4。接收端依次收到了 `41、42、42、44`。缓冲区把上一笔又发了一遍，还是上游本来就发了两次 42？

**这两种故障的输出波形逐拍相同。** 即使把输出端的每一拍都看完，你依然可能改错模块。

我把半年 FPGA 网卡研发中逐渐形成的三方协作方法整理成了 First Divergence。调试时，我经常会追问，**“再看到什么，我就会改变下一步的决定？”**

[花七个时钟周期试一次。](https://leecdiang.github.io/first-divergence/#zh) 先做 B 组，再做 C 组。你来做工程决策。三个 Agent 的回复是预先写好的，波形来自专门编写的 SystemVerilog 教学电路。打开浏览器就能运行，无需账号、模型或板卡。

## 分别问三个 Agent 一个问题

| 工程师问什么 | 对方带回什么 |
| --- | --- |
| **EDA Agent** · 到底怎样才算传输一笔？ | 在上升沿采样 `valid && ready`。该缓冲区保序，可以按传输序号对齐输入与输出。 |
| **测试 Agent** · 哪几笔数据真的被接收了？ | 有效信号持续了六拍。接收端只在第 2、5、6、7 拍接收了数据，第 3 笔标签是 42。 |
| **主 Agent** · 哪条证据能区分这两种解释？ | 查同一次实验中**实际接收的第 3 笔输入**。如果直接去看第 6 拍，输入已经到了第 4 笔。 |

工程师定义验收条件，判断哪条证据值得追，决定是否修改设计。这一次，查清已有记录中的一个数，可能就省掉一轮完整编译。

<details>
<summary><strong>展开三组对照，看看下一步该查哪里</strong></summary>

| 组别 | 实际接收的输入 | 实际接收的输出 | 工程判断 |
| --- | --- | --- | --- |
| A | 41 42 **43** 44 | 41 42 **43** 44 | 这条记录通过，留作后续对照。 |
| B | 41 42 **43** 44 | 41 42 **42** 44 | 检查反压解除后，缓冲区第一次接收数据时的更新逻辑。 |
| C | 41 42 **42** 44 | 41 42 **42** 44 | 上游已经送来了重复标签，沿输入方向追查，暂不改缓冲区。 |

B 组第 3 笔输入在第 5 拍进入，寄存器保留了旧值，第 6 拍输出的仍是 42。C 组则由数据源连续送出两个 42。可以对照[缓冲区实现](example/stage.sv)和[测试平台](example/tb.sv)核实两处故障。

这套对齐方法有前提。缓冲区从空状态开始，全程保序，采集持续到最后一笔排空。若设计允许乱序，需要用事务标识匹配，并说明重试如何计数。

</details>

## 带回自己的项目

打开[三份简短任务单](playbook.zh-CN.md#三份任务单)，分别交给三个独立会话。EDA 侧拿到设计版本，测试侧拿到实验编号，两边回答同一个工程问题。跨环境只传递允许共享的证据。

[协作手册](playbook.zh-CN.md)写了两边说法对不上时如何追问、什么时候值得加探针、改完 RTL 如何做回归和时序验收，以及下一位工程师如何接手。工作流不依赖特定 Agent 平台，也无需安装插件。

## 复现实验

可以把[单文件网页](docs/index.html)下载到本地直接打开，也可以用 Python 3 检查采样记录。最后一条命令需要安装 Icarus Verilog，能执行 `iverilog` 和 `vvp`。

```sh
git clone https://github.com/leecdiang/first-divergence.git
cd first-divergence
python3 verify.py
python3 verify.py --rtl
```

第一项检查逐笔传输以及反压期间的数据稳定性。第二项会重新编译仿真，逐行对照网页里的 21 个样本。检查通过意味着教学实验按预期复现了两处故障。

[自动复现实验](https://github.com/leecdiang/first-divergence/actions/workflows/replay.yml) · [MIT + NO CLAUDE（MITNC-1.0）许可](LICENSE) · 源码公开，保留第 2 条对 Anthropic 等主体的限制。
