# Review the hardware lab

[Five minutes on agent reliability](#five-minute-review) · [Twenty minutes on hardware and models](#twenty-minute-review) · [Glossary](glossary.md)

## Five-minute review

One result went wrong twice. Two agents caught a broken comparison. The correction then disappeared on the way to the session that needed it. Start there to see how the review process changed.

| Time | What to inspect | Question to ask |
|---|---|---|
| 0–1 min | [Original correction](../orchestrator/tvw/audits/dispatch-2a-rebaseline-2026-07-01.md) and [withdrawn result](engineering-decisions.md#1-withdraw-a-comparison-after-discovering-a-broken-baseline) | What did the agent miss when its message began halfway through item four? |
| 1–2 min | [Handoff design](engineering-decisions.md#8-verify-what-arrives-in-another-session) and [script](../orchestrator/tvw/scripts/dispatch.sh#L1-L11) | Which parts did Jason choose to automate? What does a checksum miss? |
| 2–3 min | [Missing controller](engineering-decisions.md#4-check-that-the-controller-survived-synthesis) | How could both builds pass timing? Why did the stricter audit also need correcting? |
| 3–4 min | [Claim checker](engineering-decisions.md#5-test-the-claim-checker) | What happens to accepted errors and abstentions when a third critic joins? |
| 4–5 min | [June operating rules](engineering-decisions.md#6-set-limits-on-autonomous-debugging) and [board counters](reproduce-evidence.md#check-the-july-2-run) | What could an agent do independently, and which claims could the hardware settle? |

With a checkout, [replay the checks](reproduce-evidence.md#replay-four-checks) from the repository root on macOS or Linux. Python 3.11 and Bash are sufficient.

```bash
python3 -B -m scripts.replay_checks
```

The [human steering record](../planning/excerpts/human-steering.md) separates Jason’s decisions from the models’ findings and implementation work. The [workflow retrospective](workflow-retrospective.md) explains which effects on cost and supervision remain unmeasured.

## Twenty-minute review

This path starts with measured kit results and follows their source reports. Allow 20 minutes for reading. Installation and benchmark runtime are additional. Keep the [glossary](glossary.md) open for unfamiliar terms.

### Minutes 0–2: inspect the kit results

Start with the [project overview](../README.md), then open [Representative results](technical-overview.md#representative-results) and [How it was built](technical-overview.md#how-it-was-built). The PolarFire SoC development kit ran a processor-paced loop at 3,319 Hz over an eight-hour soak with replayed input. Open the [soak report](../workers/polarfire-hybrid-control/docs/mss_paced_loop_measured_2026-07-02.md) for the counters and conditions. Jason built the repository using LLMs, and local critics checked written claims against its evidence.

### Minutes 2–5: reproduce the CPU benchmark, or inspect its records

Read the [benchmark instructions](../bench/README.md).
From the repository root, run:

```sh
make bench
```

The [Makefile](../Makefile) requires `python3.11` and network access to PyPI and the PyTorch CPU wheel index.
The [benchmark workflow](../.github/workflows/bench.yml) runs this command on Ubuntu with Python 3.11.
Use that environment for the documented route; this guide does not establish macOS compatibility.

The command trains a model and writes `bench/results.json`.
That generated file is untracked and absent from a clean checkout.
Its errors concern synthetic spectra and FP32 CPU inference.
They do not measure the deployed INT8 model or a live sensor.

If you cannot run it:

1. Read the recorded reference in [bench/README.md](../bench/README.md).
2. Inspect reference values and acceptance thresholds in [bench/expected.json](../bench/expected.json).
3. Open [CPU synthetic benchmark workflow runs](https://github.com/jasonphillip/agent-run-hardware-lab/actions/workflows/bench.yml).
4. Select a run for the commit under review and open its `bench` job.
5. Inspect **Install in venv, run benchmark, enforce expected metrics**, including its output and conclusion.

The workflow does not upload `bench/results.json` as an artifact.
Reference values and thresholds are recorded evidence, not a new measurement.
A successful run for another commit does not establish the result for your checkout.

The [citation file](../CITATION.cff) identifies the release. The [project DOI](https://doi.org/10.5281/zenodo.23323384) leads to the latest archived version. Cite the specific version you inspected. The [October 28 archive](https://doi.org/10.5281/zenodo.23732019) preserves v1.2.0 under the earlier repository name.

### Minutes 5–8: read the project account

Read the [case study](case-study.md), especially [Results and limits](case-study.md#results-and-limits).
Use its workstream descriptions to locate the relevant implementation.
Keep each result beside its stated dataset, execution target and limitation.

### Minutes 8–12: follow one failure investigation

Read [engineering decision 2: watchdog fallback](engineering-decisions.md#2-test-actual-fallback-rather-than-count-watchdog-trips).
Follow its links to the test plan and before/after raw summaries.
Compare a counted watchdog trip with an observed PID-only controller update.
The decision record describes the software correction and remaining processor-freeze and recovery-step limitations.
This is a recorded kit investigation with replayed input.

### Minutes 12–14: read the pre-registered comparison study

The vector comparison study was registered before scoring and scored once on each of two sealed synthetic test sets. Read the [protocol](../workers/odmr-vector-tracking/docs/comparison_study_protocol_2026-10.md) (rule, margins and the dated addenda (a) to (l)), then the [first decision](../workers/odmr-vector-tracking/docs/comparison_study_decision_2026-10.md) and the [second decision](../workers/odmr-vector-tracking/docs/comparison_study_decision_2026-10_v2.md). The [case study's reference-estimator section](case-study.md#reference-estimator-for-vector-tracking) has the summary table.

The registered verdict: under the study's realistic synthetic conditions the classical per-frame fit plus exact Hamiltonian inversion beats the learned tracker by the registered margins on both sets, and on eleven of the twelve stress cells of each set. The learned tracker as trained loses 96 to 100 % of sequences in every cell. Its limits stay part of the result: everything is synthetic; the classical estimator still loses 44 to 69 % of sequences; on clean spectra the two estimators split, and the classical estimator's clean-cell angular error changed from 31° to 71° between the two sets.

For an earlier comparison correction, read
[engineering decision 1: a broken tracking baseline](engineering-decisions.md#1-withdraw-a-comparison-after-discovering-a-broken-baseline).

### Minutes 14–17: inspect the deployed scalar model evidence

Read [the deployed model on the kit](../workers/odmr-edge-ml/docs/deployed_model_on_kit_2026-10.md).
The report dates its run 2026-10-14.
Follow its recipe, model contract, pass criteria and results in that order.

The report records float, INT8 CPU, VectorBlox simulator and kit outputs against synthetic test labels.
It reports bit equality between the INT8 CPU, simulator and kit outputs for the tested rows.
This supports the reported arithmetic checks on replayed synthetic inputs, not live-sensor performance.
The residual model adds a bounded correction to PID; it differs from the CPU benchmark model.

Use the report's artifact hashes and file list to trace the chain.
The [raw kit evidence](https://github.com/jasonphillip/polarfire-agent-skills/tree/53acad6/evidence/2026-10-14-deployed-fcnn) is in `polarfire-agent-skills`, a separate repository.
Do not treat that external evidence listing as raw files included in this checkout.
The saved label and prediction arrays of that run are in this checkout ([`docs/kit-run-2026-10-14/`](../workers/odmr-edge-ml/docs/kit-run-2026-10-14/)); the report's "Recompute from saved arrays" section recomputes its metrics offline against the pinned external records.

### Minutes 17–19: check the scalar repair stop decision

Read the [scalar repair decision record](../workers/odmr-edge-ml/docs/scalar_repair_cycle_2026-10.md). A bounded repair of the scalar estimators was frozen before a single read of a fresh sealed validation set. The registered rule required a repaired method to pass its prediction gate (lower error than both training constants by at least 0.5 µT at 95 % confidence, and a 90th-percentile error of at most 25 µT) under both primary synthetic conditions; none did, so the cycle stopped and the final set was never generated. This is a recorded negative result: the repair removes the realistic-condition failure of the unchanged direct models, but no repaired method beats the training constant there.
To check it yourself, run the record's offline checker on the published predictions; it recomputes the metrics, the intervals and the stop decision without inference or network access.

Optional follow-on: the [known-axis bias comparison](../workers/odmr-edge-ml/docs/scalar_bias_design_2026-10.md) is a separate, changed task (field along one known axis, classical fit only). Its record gives two NumPy-only commands that recompute the development and sealed-evaluation metrics from the saved arrays; set `CHECKOUT` to the `workers/odmr-edge-ml` folder of this checkout.

### Minutes 19–20: resolve terms and record open questions

The kit controller used replayed synthetic spectra. The scalar controller, vector tracker and CPU benchmark have different evidence and limits. [Results and limits](case-study.md#results-and-limits) keeps the full account.

Use the [glossary](glossary.md) for ODMR, FP32, INT8, PID, VectorBlox and V250.
Record the commit, workflow run and report date you inspected.
Keep missing evidence and pending work separate from measured failures.
