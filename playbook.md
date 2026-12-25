# Leading an FPGA debug session

[First Divergence](README.md) · [中文手册](playbook.zh-CN.md) · [Try the seven-edge lab](https://leecdiang.github.io/first-divergence/#en)

**Write down the decision before asking for work.** “Should we spend an overnight build on the receive buffer?” sets a useful budget. “Find the bug” leaves three agents free to spend it three times.

You can run this with three separate conversations. The engineer sets the technical goal, chooses among competing explanations, approves changes to shared systems and signs off on the result. The coordinator keeps the reasoning and the evidence together. The design and bench agents work in their own environments.

```mermaid
flowchart TD
    E["Engineer sets a decision, baseline and acceptance rule"] --> C["Coordinator writes two short requests"]
    C --> D["EDA checks the design contract"]
    C --> B["Bench checks the observed behavior"]
    D --> J["Align versions, events and evidence"]
    B --> J
    J --> Q{"What can the engineer conclude?"}
    Q -->|Need evidence| X["Ask one question that separates the explanations"]
    X --> C
    Q -->|Source or host| U["Check upstream with the same control"]
    U --> J
    Q -->|RTL change justified| R["Review the change and verify the failing case"]
    R --> F["Full regression, build and timing review"]
    F -->|Passed and authorized| T["Test the identified image on the bench"]
    F -->|Failed| J
    T --> J
    Q -->|Criteria met| A["Accept the tested scope and record open risks"]
    classDef lead fill:#123472,color:#fff,stroke:#3156a1
    classDef agent fill:#e4effd,color:#112f60,stroke:#608bd2
    classDef decision fill:#ffdfa9,color:#492d0c,stroke:#d79740
    classDef accepted fill:#c8f7eb,color:#0c423b,stroke:#30967d
    class E lead
    class C,D,B agent
    class Q decision
    class A accepted
```

## Start with one decision

Pick a known baseline and a single outcome that would change your plan. Have the engineer fill in these five lines and share them with the coordinator.

```text
Decision     Should we change the buffer or inspect the producer?
Baseline     Run A, one ordered stream, empty at reset, fully drained.
Candidate    Run B, same four intended tags and same two-cycle stall.
Acceptance   The four accepted output tags must be 41, 42, 43, 44 in order.
Limits       Existing records only. Stop on missing trace or uncertain sampling.
```

On a real target, add the design revision, image identifier, host and driver versions, board identity, workload and capture window. Map the image back to its build. When one of these changes, label the new run and preserve the old one. Keep raw files in the environment where they belong. Send only approved excerpts across boundaries.

## Three briefs

Attach the five lines above. Each role should get only the access it needs. These briefs start a read-only round.

### Coordinator

> Name the decision and two plausible causes. Predict one result for each. Write separate short requests for design and bench, each with a scope, expected evidence and stop condition. On return, check that the reports describe the same run and event. Separate observations from inferences. Recommend the cheapest check that could change our decision. State what result would make you change your mind.

### Design / EDA

> At the agreed revision, find the rule for accepting a word. Identify the clock, sampling edge, signal polarities, reset state and ordering guarantee. Cite the relevant logic or assertion and show what each explanation predicts. Report evidence gaps. Use existing sources and traces only. Stop before editing RTL, submitting jobs or adding probes.

### Bench

> For the agreed run, identify the image, target, software and workload. From existing records, return the first unexpected accepted event, its neighbors, the counting rule and the capture window. Mark missing data and any state that could be lost on reset. Stop on identity mismatch. Leave the board and processes unchanged.

For a practice round, give the design session [the stage](example/stage.sv) and ask it to describe the interface contract only. Give the bench session the output columns of run B from the lab CSV. Hold the input columns and the testbench back until someone specifies what they need. Repeat with C. This keeps the first report independent of the answer.

## Review the replies

First reconcile identity and units. Then find the earliest event at which the observations and the expected behavior diverge. This bounds the search. The underlying cause may have happened much earlier.

| If someone says… | Ask for… | Why the answer matters |
| --- | --- | --- |
| “Six sends.” | The edges where the receiver actually accepted data. | Six cycles of `valid` include two stalled cycles in the lab. |
| “The tag is 44 on edge 6.” | Which port and which transfer number? | The fourth input and third output overlap on edge 6. |
| “The simulation passed.” | The exact assertion, stimulus, revision and a failing control. | A count-only checker misses both duplicates. |
| “The new image is slower.” | A paired comparison on the same host, driver, CPU placement and traffic profile. | A host change can move the bottleneck. Keep cross-host results separate. |
| “All tests passed.” | Planned, started, completed, failed, interrupted and unrun counts, with the case list. | A passing subset leaves work outstanding. Coverage is a separate claim. |

**A good follow-up fits in one message.**

> For this run, return the third accepted input as (edge, tag) using the same rising-edge rule. Include the adjacent accepted inputs. If the capture starts mid-stream or the stream can reorder, stop and identify the missing alignment key.

Predict the branches before reading the answer. If the third input is 43 and the third output is 42, inspect the stage. If both are 42, look upstream. If the input is missing, leave the cause open. In the lab, B returns `(5, 43)` and C returns `(5, 42)`. Both produce `(6, 42)` at the output.

## Choose the next experiment

1. **Reuse the capture.** Check logs, counter deltas, saved fault registers and simulation traces. Choose a native viewer, a query tool or both based on the question, availability and completeness of the result. Record signal paths, units, sample point, interval and truncation. Cross-check a second way when an ambiguity could change the verdict.
2. **Change one thing.** State the control, variable, competing predictions and stop rule before running. For B, keep the stimulus and stall schedule fixed and disable only the injected replay. The expected output becomes `41, 42, 43, 44`. The reference run A exercises this setting. If the duplicate persists, reopen the hypothesis.
3. **Add instrumentation only for a specific gap.** A narrow first-fault snapshot can retain a tag, state and neighboring counters. Specify latch, freeze, overflow and clear semantics. Treat any instrumentation change as a new design revision.
4. **Keep Signal Tap off by default.** Propose it only when existing evidence cannot separate the causes, the missing fact depends on cycle-level ordering, and the competing predictions imply different visible waveforms. Specify the clock, probes, trigger, depth, expected traces and build cost. Get approval before changing the image.

For instance, “find out if it is stuck” gives no useful trigger. “On the first accepted word after a stall, does the payload enable stay low while the handshake advances?” identifies a clocked event and two distinct outcomes.

## From a proposed fix to a release

| Checkpoint | Who owns the decision | Evidence to retain |
| --- | --- | --- |
| Change scope | Engineer and EDA lead | One reproducer, allowed files, expected effect and rollback. Split independent RTL, testbench and review work by file ownership. One integrator resolves interface conflicts and reviews the complete diff. |
| Directed verification | EDA | Demonstrate the failing condition before the fix, then replay the same stimulus. Check the control and at least one nearby boundary case. |
| Full regression | EDA | Reconcile every planned case with its terminal result. Keep seeds, failed logs, skips and coverage limits. Resolve blockers before promoting the build. |
| Compilation and timing | EDA and engineer | Verify project inputs, constraints and seed. Record full compilation status, required timing corners, setup and hold results, unconstrained paths, artifact hash and build identity. Synthesis alone leaves timing open. |
| Hardware | Engineer and bench | Confirm target and image, recovery path, test budget and explicit authorization. Start with a smoke test, then functionality, performance and stability. On failure preserve the first evidence before any reset. |
| Acceptance | Engineer | Sign off each criterion separately. Keep failures, skipped work and untested configurations visible. A new symptom reopens the investigation against the recorded baseline. |

If the evidence points to the source, driver or test setup, assign the next controlled check there. Keep the existing RTL as the control. When authorized work ends or the environment no longer matches the plan, stop and record the discrepancy.

## Leave a decision the next engineer can check

Save the lab’s Markdown decision record for an example. For a live round, leave this short record next to the relevant run.

```text
Decision and owner
Baseline, candidate, environment and run IDs
Acceptance rule, units and window
Observed facts and evidence locations
Competing explanations and first observed difference
Next check, predicted outcomes and stop condition
Authorized actions, rollback and actions still awaiting approval
Accepted scope, open risks and the next person to act
```

A useful handoff lets a new engineer answer two questions without reading the chat. What can I safely conclude now? Which single observation would make me change direction?
