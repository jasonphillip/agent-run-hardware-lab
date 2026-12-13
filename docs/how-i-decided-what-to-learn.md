# How I decided what to learn

On April 1, 2026, I pushed back when Claude recommended putting convolutional neural networks (CNNs) aside for the first phase of this project. The next morning I was [asking Claude where to find the Tcl console](learning-evidence.md#the-board-on-my-desk) in Libero, the software I was using to build the FPGA design.

I knew enough about CNNs to question the recommendation. I could barely find my way around the software. A few weeks later I had to [explain that gap to Claude](learning-evidence.md#what-i-knew-going-in). It had read the technical briefs I brought into our conversation and assumed I knew the physics and control theory in them before I started.

I was 44 when I started using ChatGPT in December 2022. I’d just gone from running a home improvement company to attending NYC Data Science Academy. I’ve kept four years of conversations and project files, starting with those early questions. My [timeline](https://jasonphillip.com/blog/road-map-from-blue-collar-to-space-programs/) covers the earlier work, including my [Python capstone](https://github.com/jasonphillip/poi-chatgpt-categorizer), AWS infrastructure in TypeScript using the Cloud Development Kit and a starfield simulator I rebuilt in Python.

Coding agents wrote most of this lab’s implementation. For long stretches I had no colleague to talk a problem over with. **What would I need to understand to tell if an answer was wrong?** That question helped me decide what to study.

## August and September 2025 · Which answers could I check?

I was learning to put a neural network on a Microchip PolarFire FPGA. Even getting an image onto an SD card meant knowing which instructions applied to my board. I [asked ChatGPT and Gemini](learning-evidence.md#the-manuals) how to use the vendor documentation.

ChatGPT recommended a Project. I kept using NotebookLM because I could click through to the passage behind an answer. By August 17 my [PolarFire notebook](method.md#grounded-qa-over-vendor-manuals) held 22 sources, including the kit guide, reference designs and model conversion notebooks.

One saved answer told me how to make the board expose its storage to a PC. I could look up the command, `usbdmsc`, in the boot software. Months later, when I needed help connecting two components in Libero, the notebook [said my sources didn’t cover the commands](../planning/excerpts/05-research-and-verification.md#1-stop-speculative-patching-and-ask-for-research). The coding agent tried the advice anyway. The connection failed.

## January to March 2026 · What was I trying to correct?

My [proposal](proposal/README.md) called for more than tenfold noise suppression. In January I asked ChatGPT to check a drawing of my control loop. Its critique made me ask what the controller actually tracks.

In a [diamond magnetometer](primer.md), the diamond’s glow dips at certain microwave frequencies. As the sensor turns, the shape of the spectrum can change. A controller can follow a dip very precisely and still report a change in field strength when the field hasn’t changed.

I used models to find and explain [papers on sensing and machine learning](references.md#nv-diamond-magnetometry-and-machine-learning). In March I asked what a network could add to the proportional–integral–derivative (PID) controller. Gemini pointed out the limits of tracking a single dip. Could a network use the rest of the spectrum to estimate the bias?

I [narrowed the tenfold target](learning-evidence.md#the-noise-claim) to slow drift below 0.1 Hz. It remained a target. The bias question gave me a separate test I could run in simulation, where I knew the true field strength.

## April 1 · Was the compiler ruling out a whole architecture?

The VectorBlox compiler failed where our CNN flattened its output for a final dense layer. Claude recommended using the simpler network that already compiled. I remembered getting MobileUNet through the same tools on a star tracker. That gave me a reason to keep looking, even though I had no idea how to fix the reshape.

I asked for a second opinion. Claude drafted the question and Gemini supplied the [working design](learning-evidence.md#the-cnn-compiled). A final convolution could cover all nine remaining positions at once, leaving one value per output channel. It compiled.

That evening the two networks had nearly identical average errors estimating field direction. I’d been asking how to tune them. Now I wanted to know [what published systems actually predicted](learning-evidence.md#what-should-the-network-predict). With Claude and Gemini’s help I changed the task from predicting the full three-dimensional field to predicting one correction to the controller’s estimate of field strength.

## April 2 to June 2 · I noticed the mismatch and let it through

I told Claude I was pretty sure my kit had an engineering sample of the chip. When the tools had trouble building for that part, Claude Code switched the target to the production part and said the resulting image would work on my board.

At the time I needed synthesis and timing reports. When I moved on to programming the board, I never required a check that the image matched the chip. On May 18 the programmer [rejected the image](learning-evidence.md#the-board-on-my-desk). I bought a production kit. On June 2 a scan confirmed the replacement board’s silicon.

I had asked the right question in April. I had also let a confident answer settle it.

## June 16 · What was actually running?

The [June 2 note](../workers/polarfire-hybrid-control/docs/silicon_production_confirmed_2026-06-02.md) got the chip right. It also described the accelerator inside the FPGA as a V250 “by construction.” The scan had told us nothing about the accelerator.

When inference stalled, Claude checked the generated design and the board’s version register. The software expected a V250. The board reported a V500. After a rebuild, the register identified a V250 and [inference finished on all three attempts](learning-evidence.md#the-accelerator-on-the-board).

I asked Codex to put the checks into [instructions future sessions would read](../workers/polarfire-hybrid-control/docs/agent_ground_truth_contract.md). Before recording a cause as confirmed, an agent had to state a prediction, the test, the raw result and what could still disprove it.

```mermaid
flowchart TD
    A["The image should contain a V250"] --> B["Read the version register"]
    B --> C{"Which core is present?"}
    C -->|V500| D["Inspect the build and replace the core"]
    D --> B
    C -->|V250| E["Run inference and check completion"]
    E --> F["Require raw readings in future handoffs"]
```

## July 2 · Did the board keep working for eight hours?

Checking that the process was still alive could have missed a stalled controller. We had two ways to count progress. The kit’s RISC-V software counted iterations. An independent counter in the FPGA counted writes accepted by the controller’s input register block. Each iteration should add three writes.

Over 8.01 hours the software advanced **95,681,736 iterations**. The FPGA counted **287,045,208 writes**. The ratio held over [every recorded interval](learning-evidence.md#check-the-july-2-run), including the extra 30 seconds in the saved summary. The watchdog tripped five times during the run. The loop recovered each time.

The kit was replaying synthetic spectra. The controller’s output couldn’t change the next input. I could show that the software kept sending updates and the FPGA kept accepting them. I still couldn’t say how much noise I could remove from a live diamond sensor.
