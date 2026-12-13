# Agent-run hardware lab

**How I directed coding agents to build a quantum sensor controller and tested whether their work held up on real hardware.**

In April 2026, my FPGA design passed timing. The synthesis tool had removed the controller I was trying to build.

In July, two review agents independently found a bug that invalidated a result in favor of my neural tracker. The session responsible for fixing it received my message starting halfway through finding number four. The bug was finding number one.

I needed a way to check what survived each step, from a review passed between agents to a circuit programmed onto a board. This repository contains the [checks](scripts/replay_checks.py), the [original failures](docs/engineering-decisions.md) and the [measurements](docs/results-index.md).

[Five-minute review](docs/start-here-reviewers.md#five-minute-review) · [Technical overview](docs/technical-overview.md) · [Who did what](planning/excerpts/human-steering.md) · [Board recording](docs/board-demo-2026-10-22.md)

<p align="center">
  <a href="docs/lab.md"><img src="docs/media/icicle-kit-in-enclosure.jpg" width="420" alt="My PolarFire SoC Icicle Kit mounted in its enclosure"></a>
</p>
<p align="center"><em>My PolarFire SoC Icicle Kit completed <a href="#what-reached-hardware">95.7 million control iterations in 8.01 hours</a> using replayed synthetic inputs.</em></p>

## When a successful build was wrong

An FPGA is a chip you can configure to implement a circuit. The timing report tells you whether signals in that circuit can arrive on time. It can give you a perfectly good answer about the wrong circuit.

On April 29 an agent found that several inputs to the controller were constant and nothing used its outputs. The synthesis tool had optimized it away. A reviewer proposed an automated check for missing circuitry. [I asked for the check first](planning/excerpts/05-research-and-verification.md#3-replace-apparent-synthesis-success-with-a-structural-verification-gate). The [audit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/3abaf59845ab7f865ebeb110c50c31aec20eb949) went in 13 minutes before the [wiring repair](https://github.com/jasonphillip/agent-run-hardware-lab/commit/aab22e0f74a90858abcefa124c5d8241ed4463a2).

| April 29 build reports | [Before repair](workers/polarfire-hybrid-control/libero/reports/2026-04-29-recovered/) | [After repair](workers/polarfire-hybrid-control/libero/reports/2026-04-29-pid-real/) |
|---|---:|---:|
| Timing passed | Yes | Yes |
| Controller entries in the compiled hierarchy | **0** | **45** |
| Worst timing slack across the design | +1.215 ns | +0.728 ns |

The next day, a stricter audit flagged four more removals. All four were legitimate compiler optimizations. [We had to test the check itself](docs/engineering-decisions.md#4-check-that-the-controller-survived-synthesis).

### Replay four checks locally

The checks need Python 3.11 and Bash on macOS or Linux. Run this command from the repository root.

```bash
python3 -B -m scripts.replay_checks
```

You can reproduce the **0 and 45** counts, check every interval of the eight-hour board log, remove three findings from a copy of the July review and rescore the local AI reviewers. The [replay guide](docs/reproduce-evidence.md#replay-four-checks) explains the expected results. Everything runs offline using files in this checkout.

## How I organized the work

In 2025 I [proposed](docs/proposal/README.md) using a nitrogen-vacancy (NV) diamond magnetometer for satellite navigation. The plan called for three additional engineers. While waiting for funding I started building the system with coding agents. When the proposal was declined, I kept going.

The simulator generates spectra like those a sensor would produce. A classical controller tracks a dip in the spectrum. A small neural network estimates a correction, and logic on the FPGA limits how much it can change the command.

ChatGPT proposed starting three repositories at once. [I kept the split and rejected the schedule](planning/docs/repo-architecture-decisions.md#overall-architecture). The training code needed a stable dataset from the simulator. The hardware build needed a model the accelerator compiler could accept. I started each stage when the preceding one could supply its input.

```mermaid
flowchart TD
    S["Simulation agent"] -->|"Spectra and dataset manifest"| M["Training agent"]
    M -->|"INT8 model"| F["FPGA agent"]
    S -.->|"Spectrum sequences"| V["Vector tracking study — software"]
    F -->|"FPGA image and model"| K["PolarFire kit"]
    F -.->|"Synthesis reports"| R["I reviewed the evidence"]
    K -.->|"Hardware counters"| R
```

I coordinated separate sessions for simulation, machine learning and hardware. Claude Code and Codex wrote most of the implementation. Models supplied much of the mathematics and proposed designs. I specified interfaces, chose experiments, commissioned independent reviews and decided which results we could use.

Each session needed a reliable record of what the others had done. In July an agent dated a quotation by the file name, missing that the passage was added days later. I [changed the instructions](docs/method.md#how-the-agents-kept-context) to require the date of the passage itself.

The [lab setup](docs/lab.md) shows how the agents drove the machines over SSH. The [decision log](planning/docs/decision-log.md) records alternatives we rejected. I began using Claude Code with Microchip’s tools [in March](docs/technical-overview.md#timeline-against-vendor-tooling). Microchip published its [SmartHLS assistant example](https://github.com/MicrochipTech/fpga-hls-examples/releases/tag/2025.2.1) on June 19.

## What happened when I used AI to verify AI

In May I built a [verification workbench](orchestrator/README.md) to check my technical report. Local models searched project documents, source code and build records for evidence behind each claim.

One critic disputed the **+0.728 ns** timing result above. Its source was genuine. It came from an older build.

I archived the older run, added the final reports and reran the audit. [Five of 97 verdicts changed](orchestrator/tvw/audits/audit-002-vs-003-diff.md). The critic accepted the timing result and introduced a new error elsewhere. A citation needed to identify which experiment produced the number.

In an [October follow-up](docs/engineering-decisions.md#5-test-the-claim-checker), I tested the critics on 30 report claims and 30 deliberately altered claims. Acceptance required unanimous support.

| Local reviewers | Claims accepted | Accepted but unsupported by the key | No verdict |
|---|---:|---:|---:|
| Two critics | 36 | 27 | 24 |
| Three critics | 16 | 10 | 35 |

Even the three-critic panel accepted four deliberately altered claims. The reference key had limits too. Three model labelers agreed on only 14 of the 30 original claims. I use the critics to flag things to investigate. For numerical results, I want a calculation someone else can run.

![Build, index, verify. Agents produce code, reports and measurements. Two local critics check claims against retrieved project records. A failed check sends the claim back for up to two repair attempts.](docs/media/verification-system-2026-12-02.png)

*The two-critic workflow. [View the full diagram](docs/media/verification-system-2026-12-02.png) or [inspect the saved verdicts](orchestrator/tvw/audits/claim-eval/verdicts-n2.csv).*

## What agents could decide on their own

In June, inference stalled on the board. The software expected a V250 accelerator. The project notes said V250. Claude checked the generated design and read the board’s version register. Both showed **V500**. After a rebuild, the board reported V250 and [inference completed three times out of three](workers/polarfire-hybrid-control/docs/rung_f_v250_on_silicon_results_2026-06-16.md).

[I asked Codex](workers/polarfire-hybrid-control/docs/codex_compaction_handoff_2026-06-16.md#user-intent) to examine how the parallel Claude session was investigating the problem. I wanted the next session to keep working without waiting for me to relay every step.

The resulting [operating rules](workers/polarfire-hybrid-control/docs/agent_ground_truth_contract.md) let an agent inspect the board and run bounded tests on its own. Reprogramming the board required my approval. Before recording a cause as confirmed, an agent had to state a prediction, show the raw result and say what could still disprove it.

One question we could settle without reprogramming anything was whether the output limit explained the neural network’s modest benefit. In a [5,000-example test](docs/engineering-decisions.md#7-test-whether-the-output-limit-explained-the-error), widening the limit by 25% cut the share of outputs exceeding it from 7.38% to 0.20%. The reduction in mean absolute error barely moved, from 4.90% to 4.95%.

## The review that got lost

In a separate simulation, a learned tracker appeared to beat a classical one at following spectral lines as they crossed. I commissioned a three-agent review. Two reviewers found that the classical detector’s threshold exceeded every peak it was supposed to find. The tracker had stayed frozen at its starting position.

I withdrew the comparison. We added a check that the tracker had locked on before scoring. On the [corrected 16-sequence test](docs/engineering-decisions.md#1-withdraw-a-comparison-after-discovering-a-broken-baseline), both the learned tracker and a stronger classical baseline finished with zero lock losses. They started with different information.

The reviewers had caught the problem. [My copy-and-paste process had lost the correction](orchestrator/tvw/audits/dispatch-2a-rebaseline-2026-07-01.md).

After three more truncated messages on July 9, I moved reviews into files with SHA-256 checksums and explicit acknowledgments. [I kept delivery manual and visible](orchestrator/tvw/scripts/dispatch.sh#L7-L11). The receiving agent could check whether the file had changed in transit. If the sender started with an incomplete review, the checksum would still match.

## What reached hardware

On July 2 the kit’s RISC-V processor ran **95,681,736 iterations over 8.01 hours** at **3,319 Hz**. A separate FPGA counter recorded **287,045,208 accepted writes**. That is exactly three per iteration across every recorded interval.

The kit replayed synthetic spectra. Its output could not affect the next input. This establishes sustained execution on the board. Live sensing, noise suppression and navigation remain unproven.

[Board log and counter check](docs/reproduce-evidence.md#check-the-july-2-run) · [Watchdog behavior](docs/engineering-decisions.md#2-test-actual-fallback-rather-than-count-watchdog-trips) · [Results and limits](docs/results-index.md)

## Explore the repository

| Topic | Start here |
|---|---|
| Agent systems | [Orchestrator](orchestrator/) · [Session memory](docs/method.md#how-the-agents-kept-context) · [Handoff tests](orchestrator/tvw/scripts/tests/test_dispatch.sh) |
| Engineering | [Simulator](workers/nv-sensor-sim/) · [Edge models](workers/odmr-edge-ml/) · [Controller](workers/polarfire-hybrid-control/) · [Vector tracker](workers/odmr-vector-tracking/) |
| Experiments | [Eight decisions](docs/engineering-decisions.md) · [Case study](docs/case-study.md) · [CPU benchmark](bench/README.md) · [Quick start](docs/technical-overview.md#try-it) |

This lab is the latest in [four years of work with LLMs](https://jasonphillip.com/blog/road-map-from-blue-collar-to-space-programs/), including [a Python data pipeline](https://github.com/jasonphillip/poi-chatgpt-categorizer) and a starfield simulator.

[Releases](https://github.com/jasonphillip/agent-run-hardware-lab/releases) · [Zenodo archive](https://doi.org/10.5281/zenodo.23323384) · [Ask DeepWiki](https://deepwiki.com/jasonphillip/agent-run-hardware-lab)

**Jason Phillip** · [Website](https://jasonphillip.com) · [GitHub](https://github.com/jasonphillip) · [LinkedIn](https://www.linkedin.com/in/jasonphillip/) · [License](LICENSE) · [Notices](NOTICE) · [Citation](CITATION.cff)
