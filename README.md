# Agent-run hardware lab

**On June 15, 2026, the day before Anthropic published [research](https://www.anthropic.com/research/claude-code-expertise) asking whether people without formal coding experience could direct AI agents through complex technical work, I successfully programmed a physical FPGA using coding agents.**

I had no training in FPGA engineering, and this was my first time successfully loading a bitstream onto an FPGA.

I accomplished this months before several major FPGA manufacturers, including AMD, Lattice, Altera and GOWIN, [announced or released their own AI-assisted development tools for their FPGA toolchains](https://github.com/jasonphillip/agent-run-hardware-lab/blob/main/docs/technical-overview.md#timeline-against-vendor-tooling).

Microchip, the manufacturer of the device I had just programmed, published its own [SmartHLS coding assistant example using Claude Code](https://github.com/MicrochipTech/fpga-hls-examples/releases/tag/2025.2.1) four days after my successful programming run.

I was building a quantum sensor controller originally proposed for a four-person engineering team, including three additional engineering specialists. When an anticipated three-month funding decision stretched to nine months, I decided to fund the work myself and see how much I could accomplish alone with AI agents.

I was using LLMs to learn enough about quantum sensing and FPGA engineering to determine what to instruct other LLMs to build.

That created a problem.

**If the models taught me something incorrectly, how would I recognize that mistake when reviewing an implementation based on my own instructions?**

I needed a source of evidence independent of both the models and my own understanding.

The original proposal called for FPGA implementation analysis, timing reports and power estimates. I decided to go further and test the design on physical hardware.

Anthropic’s study examined approximately 400,000 Claude Code sessions. Its researchers acknowledged that they could not directly observe users’ real-world outcomes.

**This repository documents one such outcome, including the original conversations, engineering decisions, mistaken assumptions, corrections and independent physical measurements.**

[Five-minute review](docs/start-here-reviewers.md#five-minute-review) · [Technical overview](docs/technical-overview.md) · [When I challenged the agents and when I should have](planning/excerpts/human-steering.md#three-decisions-during-the-hardware-build) · [Board recording](docs/board-demo-2026-10-22.md)

<p align="center">
  <a href="docs/lab.md"><img src="docs/media/icicle-kit-in-enclosure.jpg" width="420" alt="My PolarFire SoC Icicle Kit mounted in its enclosure"></a>
</p>
<p align="center"><em>My PolarFire SoC Icicle Kit completed <a href="#what-reached-hardware">95.7 million control iterations in 8.01 hours</a> using replayed synthetic inputs.<br><a href="docs/lab.md#how-a-change-reached-the-board">How a design change crossed four machines</a></em></p>

## Why I built it this way

In August 2025, I submitted my first [SBIR Phase I proposal](docs/proposal/README.md) to investigate whether a nitrogen-vacancy (NV) diamond magnetometer could improve satellite navigation. I expected a decision within approximately 90 days. If selected, I anticipated having about a week to begin a 90-day project with three additional engineering specialists. As the proposed principal investigator, I would also have to satisfy the SBIR requirement that my company be my primary employer at the time of award and throughout the project.

The federal shutdown and lapse in SBIR authorization [disrupted the timeline I had planned around](planning/excerpts/learning-and-waiting-2025-26.md#a3). What I expected to be a three-month wait became nine months. For much of that time, I operated on the assumption that a decision could arrive any day and that I might have only a week or two to begin. I didn’t know whether I would receive funding, when I would find out or when the work would have to start.

I kept myself available to begin on short notice. This limited the other commitments I could make. As a first-time applicant working on a defense proposal, I was uncertain about whom I could consult while it was under review and chose to keep the technical work private.

I saw two options. I could walk away from the opportunity or invest my own time and money in preparing for it.

I decided to start anyway.

### Preparing for a project that might never be funded

I initially developed a 90-day execution plan so I could begin immediately if selected. As the delay continued, I decided to see how much of that plan I could implement myself, without the three specialists the proposal had budgeted for.

I funded the work myself and [adapted the plan for one person working with AI agents](planning/docs/90-day-execution-playbook-v4.md).

My objective was to establish the entire development pipeline.

- Simulate the physics of an NV-diamond magnetometer and generate synthetic optically detected magnetic resonance (ODMR) spectra.
- Select, train and evaluate neural network architectures that could operate within the constraints of an embedded accelerator.
- Quantize and compile the selected model for Microchip’s VectorBlox accelerator.
- Integrate the model with a classical controller, generate an FPGA bitstream and ultimately measure execution on physical hardware.

Several of these disciplines were [outside my previous training](docs/method.md#how-i-came-up-to-speed). With an uncertain start date, I couldn’t afford to spend months becoming proficient in each one before moving to the next.

I adopted a **just-in-time learning** approach. I let the agents attempt each stage and focused my own study on the results I couldn’t independently verify.

On April 1, 2026, a compiler error led Claude to recommend setting aside a convolutional neural network. I’d used the same tools for a similar network in my star tracker project, so [I asked for a second investigation](planning/excerpts/human-steering.md#keep-the-cnn-under-consideration). The build agent changed the final layer and reported a successful compile.

On April 2, [I raised a concern about the chip on my board](planning/excerpts/human-steering.md#board-compatibility). I suspected it was an engineering sample. Claude assured me the production build would work on it. I accepted that answer without a test. On May 18, [programming failed on that exact mismatch](https://github.com/jasonphillip/agent-run-hardware-lab/blob/0c367c5c7c4829b08ed69120a21e097be052b947/workers/polarfire-hybrid-control/libero/reports/2026-05-18-program-failure/fpexpress.log#L22-L31).

### Building an agent workflow for unfamiliar hardware

A single design change crossed [four machines](docs/lab.md#how-a-change-reached-the-board). From my MacBook Air, I directed Claude Code and Codex sessions on an NVIDIA DGX Spark. The agents connected over SSH to a Windows workstation to run Microchip’s proprietary tools, including Libero SoC, SmartHLS and the VectorBlox SDK. The workstation programmed the PolarFire SoC Icicle Kit through FlashPro6.

I couldn’t find an established playbook for taking a project like this from simulation to a programmed PolarFire FPGA using coding agents. I was especially concerned about advice that worked for a different chip, tool release or board configuration.

By August 2025, I had assembled [a notebook containing 22 sources](docs/method.md#grounded-qa-over-vendor-manuals), including Microchip’s documentation, reference designs and deployment examples, to ground the models in the hardware I was actually using.

I began using Claude Code with Microchip’s tools [in March 2026](docs/technical-overview.md#timeline-against-vendor-tooling). In [one April exchange](planning/excerpts/05-research-and-verification.md#1-stop-speculative-patching-and-ask-for-research), a model explicitly acknowledged that its sources did not contain the information I needed. The receiving coding agent treated its subsequent recommendations as actionable guidance anyway.

I progressively built my own [agent harness](orchestrator/README.md) around the work. It grew to include persistent project memory, separate implementation and review sessions, shared data contracts, automated verification, controlled access to hardware and mechanisms for detecting incomplete handoffs.

Much of this infrastructure emerged from failures I encountered along the way.

### Why physical hardware mattered

Working alone introduced a problem I couldn’t resolve by asking more models to review the work. If a model introduced an incorrect assumption while teaching me a subject, I could carry that same assumption into my evaluation of its work. Another model could reinforce it.

I needed evidence that could expose mistakes shared by the agents and me.

On May 3, 2026, I had a [complete technical report](docs/proposal/README.md#origin-team-and-report-chronology). Nine days later, I learned that my proposal had not been selected.

I kept building.

The original FPGA deliverable called for implementation analysis, timing reports and power estimates. I wanted to establish whether the design could actually be programmed onto a device, execute the trained model and sustain operation independently of my workstation.

On June 15, I [successfully programmed the production PolarFire SoC](workers/polarfire-hybrid-control/libero/reports/2026-06-15-program/program.log) on the [replacement board](workers/polarfire-hybrid-control/libero/reports/2026-06-02-scan/scan.log). The [commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/55df5d32bf72c7503e5093f776449b3e627bd7c8) said the programming result confirmed that the intended V250 neural accelerator was on the chip.

That conclusion was wrong.

[Inference stalled](https://github.com/jasonphillip/agent-run-hardware-lab/blob/a3a02df8e5462720429769135cba66c194768455/workers/polarfire-hybrid-control/firmware/linux/reports/2026-06-15-bringup/rung_cdef_results_2026-06-15.md?plain=1#L80-L95). On June 16, Claude checked [the generated design and the accelerator’s version register on the board](https://github.com/jasonphillip/agent-run-hardware-lab/blob/c4d9aa67e68329b1300f590116c814d597c1b57e/workers/polarfire-hybrid-control/docs/rung_f_decerr_handoff_2026-06-16.md?plain=1#L226-L238). Both identified a **V500**. We had successfully programmed the wrong design.

[I asked Codex](workers/polarfire-hybrid-control/docs/codex_compaction_handoff_2026-06-16.md#user-intent) to review Claude’s investigation and turn what we learned into [instructions for future agents](workers/polarfire-hybrid-control/docs/agent_ground_truth_contract.md#source-priority). After a rebuild, [the V250 completed inference on all three attempts](https://github.com/jasonphillip/agent-run-hardware-lab/blob/c4d9aa67e68329b1300f590116c814d597c1b57e/workers/polarfire-hybrid-control/docs/rung_f_v250_on_silicon_results_2026-06-16.md?plain=1#L17-L45).

On June 19, four days after I first programmed the production chip, Microchip published its own [SmartHLS coding assistant example using Claude Code](https://github.com/MicrochipTech/fpga-hls-examples/releases/tag/2025.2.1).

On July 2, the controller completed [95.7 million iterations over eight hours](#what-reached-hardware) using replayed synthetic inputs. A separate hardware counter recorded exactly three accepted writes per iteration across [every measured interval](docs/reproduce-evidence.md#check-the-july-2-run).

That established sustained execution on physical hardware. Live sensing and navigation performance remain open questions.

Anthropic used session transcripts to study how people direct Claude Code. [What can we learn when we can also check the result on hardware?](docs/method.md#research-relevance-and-limitations)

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

The [lab setup](docs/lab.md) shows how the agents drove the machines over SSH. The [decision log](planning/docs/decision-log.md) records alternatives we rejected.

## What happened when I used AI to verify AI

In May I built a [verification workbench](orchestrator/README.md) to check my technical report. Local models searched project documents, source code and build records for evidence behind each claim.

One critic disputed the **+0.728 ns** timing result above. Its source was genuine. It came from an older build.

I archived the older run, added the final reports and reran the audit. [Five of 97 verdicts changed](orchestrator/tvw/audits/audit-002-vs-003-diff.md). The critic accepted the timing result and introduced a new error elsewhere. A citation needed to identify which experiment produced the number.

In an [October follow-up](docs/engineering-decisions.md#5-test-the-claim-checker), I tested the critics on 30 report claims and 30 deliberately altered claims. Acceptance required unanimous support.

| Reviewers | Claims accepted | Unsupported by answer key | Deliberately altered claims accepted | No verdict |
|---|---:|---:|---:|---:|
| Two | 36 | 27 | **16 of 30** | 24 |
| Three | 16 | 10 | **4 of 30** | 35 |

With three reviewers, 12 fewer altered claims passed and 11 more claims received no verdict. The unsupported totals include the [deliberately altered claims](orchestrator/tvw/audits/claim-eval/labels_constructed.csv) that each panel accepted. For the original claims, the three models that supplied the answer key agreed on only 14 of 30.

I use the critics to flag things to investigate. For numerical results, I want a calculation someone else can run.

![Build, index, verify. Agents produce code, reports and measurements. Two local critics check claims against retrieved project records. A failed check sends the claim back for up to two repair attempts.](docs/media/verification-system-2026-12-02.png)

*The two-critic workflow. [View the full diagram](docs/media/verification-system-2026-12-02.png) or [inspect the saved verdicts](orchestrator/tvw/audits/claim-eval/verdicts-n2.csv).*

## What agents could decide on their own

The [June 15 investigation](https://github.com/jasonphillip/agent-run-hardware-lab/blob/a3a02df8e5462720429769135cba66c194768455/workers/polarfire-hybrid-control/firmware/linux/reports/2026-06-15-bringup/rung_cdef_results_2026-06-15.md?plain=1#L80-L95) recorded 196,247 reads of the accelerator’s control register. Every read showed `START`. The report assumed the V250 was present and suggested that its clock had stopped or the core was stuck in reset.

The [matching bitstream digest](https://github.com/jasonphillip/agent-run-hardware-lab/blob/c4d9aa67e68329b1300f590116c814d597c1b57e/workers/polarfire-hybrid-control/docs/rung_f_decerr_handoff_2026-06-16.md?plain=1#L256-L258) told us the board had received the image we built. To identify the accelerator inside that image, Claude checked the version register. It read `0x10010100` (V500). After the rebuild, [both the boot monitor and Linux reported `0x20000000` (V250)](workers/polarfire-hybrid-control/docs/rung_f_v250_on_silicon_results_2026-06-16.md#1-v250-ip-swap-took-on-silicon--confirmed).

I wanted the next session to investigate a failure without waiting for me to relay every step. The [operating rules](workers/polarfire-hybrid-control/docs/agent_ground_truth_contract.md) let an agent inspect the board and run bounded tests on its own. Reprogramming the board required my approval. Before recording a cause as confirmed, an agent had to state a prediction, show the raw result and say what could still disprove it.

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
