# Eight engineering decisions and their evidence

The first three cover the behavior of the controller and the models. The next five cover the checks we built around them. Each entry identifies the people or agents behind a decision where the record supports that attribution.

[Five-minute review](start-here-reviewers.md#five-minute-review) · [Replay four checks locally](reproduce-evidence.md#replay-four-checks) · [Original exchanges](../planning/excerpts/human-steering.md)

| Question | What the evidence showed |
|---|---|
| [1. Did the neural tracker win?](#1-withdraw-a-comparison-after-discovering-a-broken-baseline) | The classical detector found zero peaks. We withdrew the comparison. |
| [2. Did a timeout produce a fallback output?](#2-test-actual-fallback-rather-than-count-watchdog-trips) | One test went from 0/20 to 20/20 after a software fix. |
| [3. Did an extra training objective help?](#3-remove-an-objective-that-hurt-the-outcome-it-was-meant-to-support) | Field estimates improved in three paired runs when we removed it. |
| [4. Was the controller in the circuit?](#4-check-that-the-controller-survived-synthesis) | Timing passed both times. Its hierarchy went from 0 entries to 45. |
| [5. Could local models verify the report?](#5-test-the-claim-checker) | Even unanimous reviewers accepted four deliberately altered claims. |
| [6. Which accelerator was on the board?](#6-set-limits-on-autonomous-debugging) | A register read contradicted the runbook. |
| [7. Was the output limit too tight?](#7-test-whether-the-output-limit-explained-the-error) | A wider limit nearly eliminated clipping and barely changed error. |
| [8. Did the worker receive the review?](#8-verify-what-arrives-in-another-session) | The first three findings disappeared during a manual handoff. |

## 1. Withdraw a comparison after discovering a broken baseline

**Problem.** A learned tracker appeared to outperform a classical tracker through spectral-line crossings. A July 1, 2026 design review found that the classical detector's fixed threshold, 0.03, exceeded the data's approximately 0.0035–0.0076 line depths. It returned zero peaks, so the benchmark compared a frozen tracker with moving lines.

**Decision and correction.** The headline comparison was withdrawn. Detection thresholds were made data-dependent; pre-crossing lock became an explicit sanity check; undefined angular errors ceased to count as perfect estimates; and a constant-velocity Kalman tracker with Hungarian assignment was added. The corrected results no longer claim that the learned tracker beats competent classical tracking on this sanity set.

**Agent contribution.** The design-review record reports three audit agents, two independently reproducing the key defect. The correction was dispatched to the tracker repository's agent session, and the implementation commit contains the detector, baseline, metric and test changes. That commit carries Jason's git identity and no agent co-author trailer, so the code's authorship rests on the dispatch record, not on the commit metadata.

**Human contribution documented.** The project's case study records Jason commissioning the review and retracting the invalid headline. The public documents do not provide his complete original instruction or his firsthand reasoning for that choice.

**Measured outcome.** On the corrected 16-sequence sanity set, the Kalman baseline had 0/16 lock losses, 1.000 post-crossing association and 0.978 in-collision association. The corrected PID baseline lost lock on 11/16. The learned gated tracker also had 0/16 losses and 1.000 post-crossing association from cold acquisition, but its in-collision association was 0.781. The table states the classical ground-truth initialization versus learned cold acquisition.

**Scope.** Synthetic, easy-crossing benchmark; no demonstrated hardware benefit or dynamic-range extension follows from this comparison.

[Review](../orchestrator/tvw/audits/design-review-odmr-vector-2026-07-01.md), [correction dispatch](../orchestrator/tvw/audits/dispatch-2a-rebaseline-2026-07-01.md), [corrected results](../workers/odmr-vector-tracking/docs/increment2a_results.md), [human-role account](case-study.md#what-the-reviews-caught), [implementation commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/154f2c9b502f5a63d87377b51aa766d39b78fec0).

## 2. Test actual fallback rather than count watchdog trips

**Problem.** A measured watchdog trip did not establish that the controller produced a PID-only value. October 9, 2026 board tests distinguished a timeout visible at a controller start from a timeout that cleared before the next start. The short-timeout case fell back 0/20 times; the control-process pause case had 0/10 successful fallbacks after resume.

**Decision and correction.** The test report records Jason choosing a software correction. Before inference and during inference polling, the firmware checks the timeout; when armed and high, it writes the current inputs and forces one controller start before inference can clear the signal. It re-arms after a low reading.

**Agent contribution.** The firmware, test tooling and evidence-capture changes are in a commit co-authored by Claude. The shared trip-start helper and a host unit test are present. The board evidence includes commands, binary hashes, control logs and the corrected raw-check summaries.

**Human contribution documented.** The report explicitly attributes the software choice to Jason. The reviewed public conversation excerpts do not show his original comparison of software intervention with a sticky hardware trip bit.

**Measured outcome.** With the correction, the short-timeout case fell back 20/20 times, with 908–998 recorded PID-only updates. After a one-second process pause, 10/10 cases were PID-only after resume; nine had a forced start after resume and one was already PID-only before the pause.

**Scope.** This is register-level observation on one development kit. No physical actuator or live diamond sensor is demonstrated by these tests. A processor that remains frozen still receives no fallback output until it resumes. Recovery steps of 0.010–0.013 (medians; the raw check records maxima up to 0.065) remain above the 0.001 slew limit; 11 of 104 forced starts also showed discontinuities in limiting or repeated-trip conditions. The correction closes the observed short-timeout hole, not every safety obligation.

[Test plan and before/after results](../workers/polarfire-hybrid-control/docs/watchdog_fallback_test_plan.md), [before summary](../workers/polarfire-hybrid-control/libero/reports/2026-10-09-watchdog-fallback/rawcheck_summary.txt), [after summary](../workers/polarfire-hybrid-control/libero/reports/2026-10-09-trip-start-fix/rawcheck_summary.txt), [helper](../workers/polarfire-hybrid-control/firmware/linux/wd_trip_start.h), [implementation commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/b9e424aa1fafaea4cf3376dabafb2c4f8d9269e3).

## 3. Remove an objective that hurt the outcome it was meant to support

**Problem.** Association losses were intended to help a vector tracker preserve line identity. The first ablation found better field estimates when those losses were removed, but one run did not establish robustness across training seeds.

**Decision and correction.** Six matched runs compared association-loss weights of 1.0 and 0.0 across three seeds. The repository subsequently set `w_assoc: 0.0` in its training configuration. The association head remains in the architecture; this change removes its loss terms rather than removing the head or replacing deployed checkpoints.

**Agent contribution.** The records contain the experiment driver, training commands, per-run results and paired comparisons. Three new runs used 7.98 GPU-hours against a ten-hour cap. The later configuration-change commit is co-authored by Claude.

**Human contribution documented.** Adoption is visible in the configuration and commit. These reviewed public logs do not establish who first requested the ablation, chose its acceptance criteria or approved the final default change. Those decisions require the original instruction or Jason's firsthand account.

**Measured outcome.** In each within-seed comparison, field-cone RMSE fell: −0.456, −0.167 and −0.172 mT. Mean angular error fell by 10.4°, 3.7° and 8.6°. All six corresponding 95% sequence-bootstrap intervals were below zero. Dwell identity-switch rates also fell in all three seeds.

**Scope.** FP32 synthetic evaluation only. Field-cone lock remained about 0.10, with 108/120 sequences lost in every arm. The intervals describe sequence variation conditional on each trained run, not an exhaustive distribution over training seeds. Validation-based checkpoint selection and training lengths differ between arms. No INT8 export or on-target execution is shown for this tracker, and the default change does not retrain existing checkpoints.

[Initial ablation](../workers/odmr-vector-tracking/docs/full_vector_metric_and_association_ablation.md), [three-seed study](../workers/odmr-vector-tracking/docs/association_loss_multiseed.md), [result table](../workers/odmr-vector-tracking/docs/association_loss_multiseed_table.json), [training commands](../workers/odmr-vector-tracking/experiments/noassoc_multiseed.sh), [current configuration](../workers/odmr-vector-tracking/configs/train_increment2a.yaml), [adoption commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/755c49e09c47f1d92c47199d46302d5ee40bb11d).

## 4. Check that the controller survived synthesis

**April 29–30, 2026.** The timing report covered whatever circuitry survived synthesis. A controller with constant inputs and unused outputs could disappear while the remaining circuit still met its timing requirements.

An agent found the missing proportional–integral–derivative (PID) controller. A reviewer proposed checking for pruning. [Jason chose to make the check the first task](../planning/excerpts/05-research-and-verification.md#3-replace-apparent-synthesis-success-with-a-structural-verification-gate). The [audit commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/3abaf59845ab7f865ebeb110c50c31aec20eb949) preceded the [wiring repair](https://github.com/jasonphillip/agent-run-hardware-lab/commit/aab22e0f74a90858abcefa124c5d8241ed4463a2) by 13 minutes. The audit could stop the build on a removed-instance warning or a missing required instance in an available hierarchy report.

| Build | Worst slack | Rows under `nv_pid_top_0/` |
|---|---:|---:|
| [Recovered design](../workers/polarfire-hybrid-control/libero/reports/2026-04-29-recovered/) | +1.215 ns | 0 |
| [Rewired design](../workers/polarfire-hybrid-control/libero/reports/2026-04-29-pid-real/) | +0.728 ns | 45 |

To check just the hierarchy counts from the repository root, run

```bash
r=workers/polarfire-hybrid-control/libero/reports
grep -c '^nv_pid_top_0/' \
  "$r"/2026-04-29-recovered/*_hier_resources.csv \
  "$r"/2026-04-29-pid-real/*_hier_resources.csv
```

**How the check failed.** In a [comparison against the same repaired bundle](../workers/polarfire-hybrid-control/docs/frontier_comparison.md), the stricter Codex audit flagged four removals as critical. The Claude audit traced them to unused alternatives for generated multipliers. Treating those warnings as lost PID coefficients would have rejected a valid part of the design. The [calibration decision](https://github.com/jasonphillip/agent-run-hardware-lab/blob/9c0046638a03d8efb9b408c613a3ef741914abe6/planning/docs/decision-log.md?plain=1#L458-L471) narrowed the rule. Both audits still flagged a separate problem with the output signal.

Counting rows establishes structural presence. A [separate board test](#2-test-actual-fallback-rather-than-count-watchdog-trips) checked behavior. The review conditions differed across the two agents, so the comparison cannot isolate the effect of giving an agent a document collection.

## 5. Test the claim checker

**May 1, 2026.** [Jason reported finding new errors on every reread](../planning/excerpts/building-additional-selections-2026.md#b1). His [workbench](../orchestrator/README.md) split a report into claims, retrieved passages from local documents and code, and asked local models to grade each claim. The saved audits show what happened when the collection contained multiple builds.

A critic marked the April **+0.728 ns** timing result as contradicted after finding a different build. Jason archived the older run and added the closure reports. In the [97-claim comparison](../orchestrator/tvw/audits/audit-002-vs-003-diff.md), five verdicts changed. Claim `c0057` improved, claim `c0033` worsened and three changes were inconclusive. The important question was which build each passage described. Changing the evidence did not resolve every conflict.

**October 10 follow-up.** A [separate evaluation](../orchestrator/tvw/audits/claim-eval/results-n2-2026-10-10.md) tested 30 original claims and 30 deliberate edits. The critics needed unanimous support to accept a claim. The same saved run allows both panels to be scored against the same key.

| Critics | Accepted | Accepted without support in the key | Of those, deliberately altered | Abstained |
|---|---:|---:|---:|---:|
| [Two](../orchestrator/tvw/audits/claim-eval/results-n2-baseline.md) | 36 | 27 | 16 | 24 |
| [Three](../orchestrator/tvw/audits/claim-eval/results-n2-three-unanimous.md) | 16 | 10 | 4 | 35 |

The stricter panel let fewer false claims through and also missed more supported claims. Recall fell from 75% to 50%. Three models supplied the reference judgments for the original claims and agreed on only 14 of 30. The deliberately altered subset has an independent construction record. These results support using the critics for review, with separate checks before accepting a claim.

[Saved verdicts](../orchestrator/tvw/audits/claim-eval/verdicts-n2.csv) · [Constructed labels](../orchestrator/tvw/audits/claim-eval/labels_constructed.csv) · [Scoring code](../orchestrator/tvw/scripts/claim_eval.py) · [Offline replay](reproduce-evidence.md#replay-four-checks)

## 6. Set limits on autonomous debugging

**June 16, 2026.** An April [board compatibility question](../planning/excerpts/human-steering.md#board-compatibility) had already shown how a correct observation could disappear from the deployment process. In June the replacement chip was correct, but the software and the programmed accelerator disagreed.

[Jason asked Codex](../workers/polarfire-hybrid-control/docs/codex_compaction_handoff_2026-06-16.md#user-intent) to review the parallel Claude investigation and write instructions that would reduce manual coordination. Claude identified the accelerator mismatch from the generated design and live board. Codex recorded the evidence requirements and the limits on what an agent could do by itself.

| [Board reading](../workers/polarfire-hybrid-control/docs/rung_f_v250_on_silicon_results_2026-06-16.md) | Original image | Rebuilt image |
|---|---|---|
| Version register at `0x60030028` | `0x10010100` | `0x20000000` |
| Accelerator | V500, major version 1 | V250, major version 2 |
| Inference | Stalled at `CTRL=0x02` | Completed 3/3 attempts |

The [operating rules](../workers/polarfire-hybrid-control/docs/agent_ground_truth_contract.md) give live readings priority over old session notes. A root-cause claim needs a symptom, hypothesis, prediction, test, raw result, confidence and a way to falsify it. Agents can inspect the target and run bounded probes under an approved debug task. Programming requires explicit authorization.

The [commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/c4d9aa67e68329b1300f590116c814d597c1b57e) records both the rules and the repair. Three completed probes demonstrate that inference resumed. They do not measure how much supervision the rules saved.

## 7. Test whether the output limit explained the error

**June 21, 2026.** The controller limits the correction a neural network can apply. If that limit explained most of the residual error, widening it should substantially reduce mean absolute error (MAE). We varied the output limit on 5,000 test examples while keeping the trained INT8 model and inputs fixed.

| Limit | Raw outputs beyond limit | MAE in µT | MAE reduction versus PID |
|---|---:|---:|---:|
| Original, ±2.2500 µT | 7.38% | 22.3817 | 4.9033% |
| 10% wider | 1.64% | 22.3714 | 4.9471% |
| 25% wider | 0.20% | 22.3701 | 4.9526% |
| Unlimited | — | 22.3700 | 4.9529% |

Almost all clipping disappeared at 25% wider. The gain was **0.0493 percentage points**. Even removing the output limit entirely left essentially the same error. This rules out widening that limit alone as a useful fix on this split. Training with different targets would require another experiment.

The [report](../workers/odmr-edge-ml/experiments/fcnn_v2_clamp_sweep_2026-06-21.md) and [machine-readable results](../workers/odmr-edge-ml/experiments/fcnn_v2_clamp_sweep_2026-06-21.json) describe a software sweep. The [preservation commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/aea96b8bcfb7bba48764f793261a683d597ce50d) credits Claude as a co-author. These records establish the experiment and result, while leaving the original choice of sweep values unattributed.

## 8. Verify what arrives in another session

**July 1–10, 2026.** A [three-agent review](../orchestrator/tvw/audits/design-review-odmr-vector-2026-07-01.md) identified the [broken tracking comparison](#1-withdraw-a-comparison-after-discovering-a-broken-baseline). The worker received only the tail of the review, beginning partway through item four. The [replacement message](../orchestrator/tvw/audits/dispatch-2a-rebaseline-2026-07-01.md) identifies the missing findings and the work the agent had already done with incomplete information.

The [July 10 commit](https://github.com/jasonphillip/agent-run-hardware-lab/commit/5615049173e79094e46db34febe4fc053f08fa17) records three more silent truncations on July 9, one costing a training run. Jason required manual, visible delivery. Claude co-authored the queue implementation. A worker reads a file, checks its SHA-256 digest and explicitly acknowledges it. The acknowledged file stays available for inspection.

**What the checksum buys.** The [current replay](../scripts/replay_checks.py) uses the replacement message as a fixture. It simulates losing items 1–3. It does not reconstruct the exact bytes lost in the original paste.

| Test | Expected result |
|---|---|
| Deliver the complete file | Digest matches |
| Remove items 1–3 from the queued copy | Reader reports a mismatch and exits with an error |
| Restore the file | Digest matches and acknowledgment succeeds |
| Remove items 1–3 before computing the digest | Digest matches the incomplete source |

The final control shows why a delivery receipt alone cannot establish that a review covered the right issues.

[Delivery protocol](../orchestrator/docs/agent/dispatch.md) · [Current script](../orchestrator/tvw/scripts/dispatch.sh) · [Automated tests](../orchestrator/tvw/scripts/tests/test_dispatch.sh) · [Back to the project](../README.md)
