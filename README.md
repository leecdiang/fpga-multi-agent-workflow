<img src="assets/first-divergence.svg" width="100%" alt="First Divergence — FPGA debugging with three AI agents. Transfer three enters as 43 and leaves as 42.">

**[Open the trace lab](https://leecdiang.github.io/first-divergence/#en)** &nbsp;·&nbsp; [Read the playbook](playbook.md) &nbsp;·&nbsp; [Download the offline lab](https://github.com/leecdiang/first-divergence/releases/latest/download/first-divergence.html) &nbsp;·&nbsp; [简体中文](README.zh-CN.md)

## Both counters say four. Would you sign off?

A buffer accepts four words and delivers four. The receiver sees `41, 42, 42, 44`. Did the buffer replay a word, or did the sender supply the same tag twice?

**The two faults produce identical output waveforms.** You can stare at the output for the entire run and still pick the wrong module to fix.

First Divergence is a way to lead three AI agents through FPGA debugging. I developed the workflow over six months of FPGA network interface work. The most useful habit was to ask, *“Which observation would change what we do next?”*

[Try it in seven clock edges.](https://leecdiang.github.io/first-divergence/#en) Start with B, then try C. You play the engineer. The agent replies are scripted and the traces come from a small SystemVerilog simulation. The lab runs locally in your browser without an account, a model or a board.

## One question for each agent

| You ask | What comes back |
| --- | --- |
| **Design / EDA** · What counts as a transfer? | Sample `valid && ready` on a rising edge. This buffer preserves order, so match the first input with the first output, and so on. |
| **Bench** · Which words actually moved? | Six cycles had valid output. The receiver accepted four words at edges 2, 5, 6 and 7. The third tag was 42. |
| **Coordinator** · What would separate the two explanations? | Read the third **accepted input** from this run. Looking at the input at edge 6 would give us the fourth word. |

The engineer sets the acceptance rule, chooses the next observation and decides whether the evidence warrants a change. Here, one value from an existing capture can save a rebuild.

<details>
<summary><strong>Compare all three runs and make the call</strong></summary>

| Run | Accepted input | Accepted output | Engineering decision |
| --- | --- | --- | --- |
| A | 41 42 **43** 44 | 41 42 **43** 44 | Accept this trace. Keep it as a control. |
| B | 41 42 **43** 44 | 41 42 **42** 44 | Inspect the stage on the first transfer after the stall. |
| C | 41 42 **42** 44 | 41 42 **42** 44 | Trace the repeated tag upstream. Leave the stage alone. |

In B, input #3 enters on edge 5. The register keeps its old value. Output #3 leaves on edge 6. In C, the source itself supplies 42 twice. The [stage](example/stage.sv) and [testbench](example/tb.sv) expose both mechanisms.

This comparison works because the stage starts empty, never reorders and drains before capture ends. A reordering design needs a transaction key and a rule for matching retries.

</details>

## Run it on your own project

Use [the three short briefs](playbook.md#three-briefs) in separate sessions. Give the design side the revision, give the bench side the run, and give both the same question. Bring back only the evidence each side is allowed to share.

The [playbook](playbook.md) covers conflicting reports, measurements that would change the decision, when to add probes, how to take an RTL change through regression and timing review, and what the next engineer needs to resume. There is no agent framework to install.

## Reproduce the lab

Open [the single HTML file](docs/index.html) locally, or check the samples with Python 3. The optional second check requires Icarus Verilog (`iverilog` and `vvp`).

```sh
git clone https://github.com/leecdiang/first-divergence.git
cd first-divergence
python3 verify.py
python3 verify.py --rtl
```

The first command after `cd` checks the captured transfers, including stability under backpressure. The second recompiles the circuit and compares all 21 samples with the lab. A passing replay means the two injected faults were reproduced as intended.

[Replay checks](https://github.com/leecdiang/first-divergence/actions/workflows/replay.yml) · [Source available under MIT + NO CLAUDE (MITNC-1.0)](LICENSE) · Section 2 reserves rights against Anthropic and the other defined excluded parties.
