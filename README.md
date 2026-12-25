# FPGA Multi-Agent Workflow

[简体中文](README.zh-CN.md) · [Playbook](playbook.md) · [Workflow](https://leecdiang.com/fpga-multi-agent-workflow/) · [Task list](https://leecdiang.com/fpga-multi-agent-workflow/#roles-en)

During six months of work on an FPGA network card, I usually kept three sessions open. One agent helped me plan experiments, another worked with the RTL and simulator on the EDA server, and a third tested the card over SSH.

I ran the same tests on different machines. The host was less of a bottleneck on the machine with faster CPUs and memory. When two throughput numbers differ, I check which host produced each one before looking for a regression in the RTL.

![The engineer sets the acceptance test. The coordinator compares design and bench records. The team collects missing evidence, changes the RTL or checks the host, then tests again.](docs/workflow.en.png)

## A throughput drop after an image change

I start with two short requests.

**Bench**

> Put the two runs side by side. Include the host, card, image, driver, CPU affinity and traffic settings. What else changed besides the image? Point me to the logs. Hold off on rerunning the test.

**EDA**

> Check the build records for both images. Which RTL revisions and constraints went into them? List changes on the data path. Please hold off on a new build.

**Back in the coordinator session**

> Match each run to its build. Which settings changed together? What would you hold constant in the next test?

If the host changed too, I can't tell how much of the drop came from the image. I'd approve an A/B/A test on one machine with the same driver, CPU affinity and workload. Test the old image, switch to the new one, then switch back.

If the original throughput fails to return, I want the host and board state from before and after the test. If only the new image is consistently slower, I check counters or traces around the changed interfaces. Is the source leaving gaps between valid words, or is the receiver applying backpressure? Those two observations send me to different parts of the RTL.

![Questions for the coordinator, seven design and verification tasks, and six bench checks with the evidence each should return.](docs/roles.en.png)

## Using this workflow

Start with [the three briefs](playbook.md#three-briefs) and substitute your own versions and acceptance criteria. The coordinator can run on any platform. The EDA agent needs access to the project, and the bench agent needs access to the test host. The briefs work without installing any agent skills.

## First Divergence · Ready/valid simulation

[View the traces](https://leecdiang.com/fpga-multi-agent-workflow/#first-divergence-en) · [Download the offline HTML](https://github.com/leecdiang/fpga-multi-agent-workflow/releases/latest/download/first-divergence.html)

The browser replays a SystemVerilog example with scripted replies. Runs B and C have identical output waveforms. To tell them apart, find the third accepted input.

<details>
<summary>Compare the captures and reproduce the simulation</summary>

| Run | Accepted input | Accepted output | Decision |
| --- | --- | --- | --- |
| A | 41 42 **43** 44 | 41 42 **43** 44 | Keep as a control. |
| B | 41 42 **43** 44 | 41 42 **42** 44 | Check the buffer write enable after the stall. |
| C | 41 42 **42** 44 | 41 42 **42** 44 | Look upstream. The duplicate was already present at the input. |

Count rising edges where `valid && ready` holds. In B the [buffer](example/stage.sv) accepts 43 at edge 5 but keeps the old register value. In C the [testbench](example/tb.sv) sends 42 twice. The third output leaves at edge 6, when the input is already on word four.

This comparison works because the stage starts empty, preserves order and drains before capture ends. A design that reorders traffic needs a transaction key and a matching rule for retries.

```sh
git clone https://github.com/leecdiang/fpga-multi-agent-workflow.git
cd fpga-multi-agent-workflow
python3 verify.py
python3 verify.py --rtl
```

The Python check covers transfer order and stability during stalls. With Icarus Verilog (`iverilog` and `vvp`) installed, the last command also reruns the simulation and compares all 21 samples with the lab. [Replay checks](https://github.com/leecdiang/fpga-multi-agent-workflow/actions/workflows/replay.yml)

</details>

[Source available under MIT + NO CLAUDE (MITNC-1.0)](LICENSE). Section 2 reserves rights against Anthropic and the other defined excluded parties.
