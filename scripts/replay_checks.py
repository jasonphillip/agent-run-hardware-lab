"""Replay four hardware-lab checks from a checkout. Run python3 -B -m scripts.replay_checks."""

import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from orchestrator.tvw.scripts import claim_eval

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "workers/polarfire-hybrid-control/libero/reports"
TVW = ROOT / "orchestrator/tvw"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_hierarchy():
    counts = []
    for build in ("recovered", "pid-real"):
        folder = REPORTS / f"2026-04-29-{build}"
        report = folder / "MPFS_ICICLE_KIT_BASE_DESIGN_compile_netlist_hier_resources.csv"
        with report.open(encoding="utf-8") as rows:
            count = sum(row.startswith("nv_pid_top_0/") for row in rows)
        counts.append(count)
    require(counts == [0, 45], f"unexpected controller hierarchy counts {counts}")
    print(f"Build     Controller hierarchy rows before / after repair: {counts[0]} / {counts[1]}")


def check_counters(log):
    samples = []
    for line in log.read_text(encoding="utf-8").splitlines()[1:]:
        utc, _, alive, running, row, axi, _, ns, _ = line.split()
        require((alive, running) == ("1", "true"), f"{utc}: software stopped")
        sample = int(row), int(axi, 16), int(ns)
        if samples:
            r, w, t = samples[-1]
            require(sample[0] > r and sample[2] > t, f"{utc}: no progress")
            require(sample[1] - w == 3 * (sample[0] - r), f"{utc}: write count mismatch")
        samples.append(sample)

    require(len(samples) == 958, f"expected 958 samples, found {len(samples)}")
    r0, w0, t0 = samples[0]
    # The published report ends one heartbeat before the saved daemon summary.
    for n, iterations in ((957, 95_681_736), (958, 95_781_702)):
        r, w, t = samples[n - 1]
        rate = (r - r0) * 1e9 / (t - t0)
        require(r - r0 == iterations and round(rate, 1) == 3318.9, f"unexpected window at {n}")
        print(f"Board     {n} samples: {r-r0:,} iterations, {w-w0:,} writes, {rate:,.1f} Hz")


def check_dispatch():
    review = TVW / "audits/dispatch-2a-rebaseline-2026-07-01.md"
    body = review.read_bytes()
    first = body.index(b"## Item 1 ")
    fourth = body.index(b"## Item 4 ")
    require(first < fourth, "unexpected review layout")
    shortened = body[:first] + body[fourth:]

    with TemporaryDirectory(prefix="lab-replay-") as directory:
        root = Path(directory).resolve()
        lane = root / "worker"
        lane.mkdir()
        # Keep test envelopes away from any real queue or Git working tree.
        env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
                   DISPATCH_ROOT=str(root))

        def dispatch(*args, expected=0):
            result = subprocess.run(
                ["bash", str(TVW / "scripts/dispatch.sh"), *args],
                cwd=root, env=env, capture_output=True, text=True, timeout=15,
            )
            require(result.returncode == expected,
                    f"dispatch {args[0]} exited {result.returncode}: {result.stderr.strip()}")
            return result.stdout

        def send(title, payload):
            source = root / "source.md"
            source.write_bytes(payload)
            receipt = dispatch("send", "worker", title, "--from", "reviewer", "--file", str(source))
            queued, = (s for s in receipt.splitlines() if s.startswith("queued: "))
            return queued.removeprefix("queued: ")

        item = send("Full review", body)
        envelope = lane / ".dispatch/inbox" / f"{item}.md"
        saved = envelope.read_bytes()
        require(saved.endswith(body), "dispatch changed the original review")
        require("integrity: OK" in dispatch("show", item), "intact review failed")
        envelope.write_bytes(saved[:-len(body)] + shortened)
        require("integrity: MISMATCH" in dispatch("show", item, expected=1),
                "missing findings were not detected")
        envelope.write_bytes(saved)
        require("integrity: OK" in dispatch("show", item), "restored review failed")
        dispatch("ack", item, "--by", "worker")
        # A checksum computed on an incomplete source still matches that source.
        early = send("Already incomplete", shortened)
        require("integrity: OK" in dispatch("show", early), "unexpected source check")
        print("Handoff   Loss of items 1-3 detected after sending. Loss before sending went undetected.")


def check_critics():
    folder = TVW / "audits/claim-eval"
    verdicts = folder / "verdicts-n2.csv"
    labels = [folder / f"labels_{name}.csv" for name in ("constructed", "codex", "fable", "opus")]
    names = ["qwen3-coder-30b", "nemotron-mini", "deepseek-v4-flash"]
    rows = claim_eval.read_csv(verdicts, "claim_id", ("claim_id",))
    for n, expected in ((2, (36, 27, 24)), (3, (16, 10, 35))):
        score = claim_eval.evaluate(verdicts, *labels, critics=names[:n])
        columns = score["critic_columns"]
        outcomes = {key: claim_eval.decision([row[col].strip().upper() for col in columns])
                    for key, row in rows.items()}
        accepted = [key for key, decision in outcomes.items() if decision == "accept"]
        false = sum(score["final_labels"][key] != "supported" for key in accepted)
        abstained = list(outcomes.values()).count("abstain")
        actual = len(accepted), false, abstained
        require(len(rows) == 60 and actual == expected, f"unexpected {n}-critic counts {actual}")
        print(f"Critics   {n} judges: {len(accepted)}/60 accepted, {false} unsupported by key, "
              f"{abstained} abstentions")


def main():
    check_hierarchy()
    check_counters(REPORTS / "2026-07-02-mss-paced/heartbeat_8h.log")
    check_dispatch()
    check_critics()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        raise SystemExit(f"Replay failed: {error}") from error
