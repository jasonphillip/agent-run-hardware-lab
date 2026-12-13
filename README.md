# Agent-run hardware lab

**Building a quantum sensor controller with AI agents while learning how to verify their work.**

In April 2026, my FPGA design passed timing. The synthesis software had removed the controller I was trying to build.

In July, I withdrew a result showing that my neural network outperformed a classical tracker. The classical detector had never found a single peak.

Both results initially looked convincing. Each changed how I worked with AI.

[Engineering decisions](docs/engineering-decisions.md) · [Original conversations](planning/excerpts/README.md) · [Technical overview](docs/technical-overview.md) · [Reproduce the evidence](docs/reproduce-evidence.md)

<p align="center">
  <a href="docs/lab.md"><img src="docs/media/icicle-kit-in-enclosure.jpg" width="420" alt="My Microchip PolarFire SoC Icicle Kit in its enclosure, photographed in July 2026"></a>
</p>
<p align="center"><em>The controller on this PolarFire SoC Icicle Kit completed <a href="workers/polarfire-hybrid-control/docs/mss_paced_loop_measured_2026-07-02.md">95.7 million updates in eight hours</a> using replayed synthetic inputs.</em></p>

## How this started

This lab is the latest project in [four years of learning with LLMs](https://jasonphillip.com/blog/road-map-from-blue-collar-to-space-programs/). Before this project, I wrote data pipelines and a starfield simulator in Python and used TypeScript to define AWS infrastructure.

In summer 2025, I developed a [proposal](docs/proposal/README.md) to use a nitrogen-vacancy (NV) diamond magnetometer for satellite navigation. I had no formal training in quantum sensing, FPGA design or control theory.

The plan called for three additional engineers. While waiting for funding, I began building the simulator, neural network and controller with coding agents. When the proposal was declined, I kept going.

**One of the hardest parts was [deciding what I needed to learn myself](docs/how-i-decided-what-to-learn.md), what I could delegate and how I would recognize a wrong answer.**

## Learning enough to challenge the agents

I began [studying Microchip’s FPGA manuals](docs/method.md#grounded-qa-over-vendor-manuals) in April 2025. By August, I had collected 22 sources in one notebook. In September, I [asked Gemini](planning/excerpts/learning-and-waiting-2025-26.md#a2) how reliably models could guide me through a smaller vendor’s tools.

In April 2026, a convolutional neural network (CNN) failed to compile for the VectorBlox accelerator. Claude recommended setting the CNN aside for the first phase. I’d used the same tools for a CNN on a star tracker, so I [asked for a second opinion](docs/learning-evidence.md#the-cnn-compiled) before ruling out the whole architecture.

Gemini suggested [replacing the final dense layer with a convolution](https://github.com/jasonphillip/agent-run-hardware-lab/blob/9d68596e712547464f69dbbd0c0bd736953ec2c3/archive/v0/tychon-odmr-ml/src/tychon_odmr_ml/models/fcnn.py). The revised network compiled. We recorded the workaround in the build machine’s instructions for future sessions.

## How the workflow developed

I ran separate sessions for simulation, machine learning and hardware. The models supplied most of the code and much of the mathematics. I directed experiments, commissioned reviews and decided when to proceed.

```mermaid
flowchart TD
    A["I define the question and the test"] --> B["Research and plan"]
    B --> C["Simulate spectra on DGX Spark"]
    B --> D["Train and export the model"]
    B --> E["Build the FPGA design on x86"]
    C --> F["Check the source records"]
    D --> F
    E --> F
    E --> G["Test on the PolarFire kit"]
    F --> H{"Does the evidence support the claim?"}
    G --> H
    H -->|Yes| I["Record the result and its limits"]
    H -->|No| J["Investigate and revise the test"]
    J --> B
    style A fill:#17365d,color:#fff,stroke:#17365d
    style H fill:#fff2cc,color:#523b00,stroke:#c99c2a
    style I fill:#d9ead3,color:#234719,stroke:#6aa84f
    style J fill:#fce5cd,color:#733b0b,stroke:#e69138
```

[Workflow and tools](docs/method.md) · [My decisions and the agents’ contributions](planning/excerpts/human-steering.md) · [Verification workbench](orchestrator/README.md)

## When a successful build was wrong

On April 29, an agent found that several controller inputs were constant and nothing used the outputs. The synthesis tool removed the PID controller. The timing report described the circuit that remained.

A reviewer proposed an automated check. [I asked for it before the repair](planning/excerpts/05-research-and-verification.md#3-replace-apparent-synthesis-success-with-a-structural-verification-gate). The [audit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/3abaf59845ab7f865ebeb110c50c31aec20eb949) was committed 13 minutes before the [wiring fix](https://github.com/jasonphillip/agent-run-hardware-lab/commit/aab22e0f74a90858abcefa124c5d8241ed4463a2).

| April 29 build reports | [Before repair](workers/polarfire-hybrid-control/libero/reports/2026-04-29-recovered/) | [After repair](workers/polarfire-hybrid-control/libero/reports/2026-04-29-pid-real/) |
|---|---:|---:|
| Timing passed | Yes | Yes |
| Controller entries in the compiled hierarchy | **0** | **45** |
| Worst timing slack across the design | +1.215 ns | +0.728 ns |

**Check the reports from the repository root.** All you need is `grep`.

```bash
r=workers/polarfire-hybrid-control/libero/reports
grep -c '^nv_pid_top_0/' \
  "$r"/2026-04-29-recovered/*_hier_resources.csv \
  "$r"/2026-04-29-pid-real/*_hier_resources.csv
```

Expect `0` and `45`. These counts check the controller’s presence. Testing its behavior took a separate experiment.

## Other failures that changed how I worked

| What went wrong | What changed | Evidence |
|---|---|---|
| An agent kept guessing at vendor commands. | I stopped the attempts and asked for research. The manuals had a gap. | [April 2](planning/excerpts/05-research-and-verification.md#1-stop-speculative-patching-and-ask-for-research) |
| A critic cited an obsolete build. | I separated the experimental records and compared the verdicts. | [May](orchestrator/tvw/audits/audit-002-vs-003-diff.md) |
| The software expected a V250. The board held a V500. | I asked for [rules](workers/polarfire-hybrid-control/docs/agent_ground_truth_contract.md) that put hardware readings ahead of session memory. | [June 16](workers/polarfire-hybrid-control/docs/codex_compaction_handoff_2026-06-16.md#user-intent) · [Board readings](workers/polarfire-hybrid-control/docs/rung_f_v250_on_silicon_results_2026-06-16.md) |
| A broken comparator made a neural tracker look better. | I withdrew the result. The revised test checks detector lock before scoring. | [July 1](docs/engineering-decisions.md#1-withdraw-a-comparison-after-discovering-a-broken-baseline) |
| A [pasted review](orchestrator/tvw/audits/dispatch-2a-rebaseline-2026-07-01.md) lost its first three findings. | I switched to files with checksums and explicit acknowledgments. | [July 10](https://github.com/jasonphillip/agent-run-hardware-lab/commit/5615049173e79094e46db34febe4fc053f08fa17) |

## What reached hardware

| Measurement | Result |
|---|---:|
| [Sustained processing rate](workers/polarfire-hybrid-control/docs/mss_paced_loop_measured_2026-07-02.md) | **3,319 Hz** |
| Continuous test duration | **8.01 hours** |
| Processing iterations | **95,681,736** |
| [Median watchdog trip time over 120 trips](workers/polarfire-hybrid-control/docs/watchdog_trip_measured_2026-07-01.md) | **2.000 ms** |

The kit’s RISC-V processor paced the updates. We replayed synthetic spectra without a live diamond sensor. Controller outputs could not affect the next input. The navigation application remains unproven.

[Complete results and limitations](docs/results-index.md) · [Board recording](docs/board-demo-2026-10-22.md) · [Technical overview](docs/technical-overview.md)

## Explore the repository

| Topic | Start here |
|---|---|
| Engineering | [Simulator](workers/nv-sensor-sim/) · [Neural models](workers/odmr-edge-ml/) · [FPGA controller](workers/polarfire-hybrid-control/) · [Vector tracker](workers/odmr-vector-tracking/) |
| Agent systems | [Orchestrator](orchestrator/) · [Operating rules](workers/polarfire-hybrid-control/docs/agent_ground_truth_contract.md) · [Handoff script](orchestrator/tvw/scripts/dispatch.sh) |
| Research record | [Learning history](docs/method.md#how-i-came-up-to-speed) · [Conversations](planning/excerpts/README.md) · [Decisions](planning/docs/decision-log.md) · [Case study](docs/case-study.md) |
| Reproduction | [Quick start](docs/technical-overview.md#try-it) · [CPU benchmark](bench/README.md) · [Evidence checks](docs/reproduce-evidence.md) |

**Jason Phillip** · [Personal website](https://jasonphillip.com) · [GitHub](https://github.com/jasonphillip) · [LinkedIn](https://www.linkedin.com/in/jasonphillip/)

[License](LICENSE) · [Third-party notices](NOTICE) · [Citation](CITATION.cff)
