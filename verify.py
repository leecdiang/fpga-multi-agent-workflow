"""Check the seven-edge teaching example. Use --rtl to regenerate it with Icarus."""
import argparse
import csv
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
EXPECTED = [41, 42, 43, 44]
REPEATED = [41, 42, 42, 44]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_rows(text):
    rows = csv.DictReader(text.strip().splitlines())
    fields = "run cycle in_valid in_ready in_tag out_valid out_ready out_tag".split()
    check(rows.fieldnames == fields, "Unexpected trace header")
    return [(r["run"], *[int(r[k]) for k in fields[1:]]) for r in rows]


def simulate():
    with tempfile.TemporaryDirectory() as tmp:
        image = str(Path(tmp) / "capture.vvp")
        subprocess.run(["iverilog", "-g2012", "-Wall", "-s", "tb", "-o", image,
                        "example/stage.sv", "example/tb.sv"], cwd=ROOT, check=True)
        return subprocess.check_output(["vvp", image], text=True, cwd=ROOT)


def accepted(samples, name):
    transfers = []
    waiting = None
    for cycle, (valid, ready, tag) in enumerate(samples, 1):
        check(valid in (0, 1) and ready in (0, 1), f"{name} invalid flags at {cycle}")
        if waiting is not None:
            check(valid and tag == waiting, f"{name} changed under backpressure at {cycle}")
        waiting = tag if valid and not ready else None
        if valid and ready:
            transfers.append((cycle, tag))
    check(waiting is None, f"{name} incomplete hold")
    return transfers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rtl", action="store_true", help="compare against a fresh simulation")
    args = parser.parse_args()
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    raw = html.split('<script id="captures" type="text/plain">', 1)[1].split("</script>", 1)[0]
    rows = read_rows(raw)
    if args.rtl:
        check(rows == read_rows(simulate()), "Simulation differs from the lab capture")
        print("Icarus replay matches all samples in the lab.")
    check([(r[0], r[1]) for r in rows] == [(n, i) for n in "ABC" for i in range(1, 8)],
          "Expected exactly seven ordered samples per run")
    outputs = {}
    for run in "ABC":
        trace = [r for r in rows if r[0] == run]
        inputs = accepted([r[2:5] for r in trace], run + " input")
        outputs[run] = [r[5:] for r in trace]
        out = accepted(outputs[run], run + " output")
        check(inputs == list(zip([1, 2, 5, 6], REPEATED if run == "C" else EXPECTED)),
              f"{run} unexpected input")
        check(out == list(zip([2, 5, 6, 7], EXPECTED if run == "A" else REPEATED)),
              f"{run} unexpected output")
        print(f"{run}   accepted (edge, tag)   in {inputs}   out {out}")
    check(outputs["B"] == outputs["C"], "B and C must be indistinguishable at the output")
    print("PASS   All three runs match the teaching example.")


if __name__ == "__main__":
    main()
