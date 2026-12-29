"""Evals: 40 real regulator articles this widget published in 2026, labelled by hand.
20 decide (gate), 20 were kept aside and never used to write the prompt (held_out).

    python evals/run.py               3 trials per article, needs MODEL and a server or a key
    python evals/run.py --keywords    the old keyword filter on the same articles, no model

Exit code 1 when the gate fails: 1 look-alike published, or fewer than 9 of 10 real actions found.
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import enforcement_watch as ew  # noqa: E402

OLD_KEYWORDS = ["fine", "fines", "fined", "penalty", "penalties", "sanction", "sanctions", "enforcement", "breach", "breaches", "violation",
                "violations", "non-compliance", "misconduct", "infringement", "disciplinary", "supervisory measure", "administrative penalty"]


def main():
    with open(os.path.join(ROOT, "evals", "cases.json"), encoding="utf-8") as f:
        cases = json.load(f)
    keywords = "--keywords" in sys.argv
    trials = 1 if keywords else int(os.environ.get("TRIALS", 3))
    model = "old keyword filter" if keywords else os.environ["MODEL"]
    client = None if keywords else ew.make_client()
    rows, times, errors, replaced, tokens = [], [], 0, 0, [0, 0]
    for c in cases:
        got = []
        for _ in range(trials):
            t = time.time()
            if keywords:
                kept, why = any(k in f"{c['title']} {c['text']}".lower() for k in OLD_KEYWORDS), ""
            else:
                try:
                    form, ti, to = ew.read_article(client, model, c)
                    tokens = [tokens[0] + ti, tokens[1] + to]
                    kept, summary, why = ew.decide(c, form)
                    replaced += kept and why != "kept"
                    print(json.dumps({"id": c["id"], "kept": kept, "why": why, "form": form}, ensure_ascii=False), flush=True)
                except Exception as e:
                    kept, why, errors = None, f"error {type(e).__name__}", errors + 1
                    print(c["id"], why, str(e)[:200], flush=True)
            got.append(kept)
            times.append(time.time() - t)
        rows.append({**c, "got": got, "ok": sum(g is c["enforcement"] for g in got)})

    n = len(cases) * trials
    times.sort()
    out = [f"# Eval report · {model}", "", f"{time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} · {len(cases)} real articles · {trials} trial{'s' if trials > 1 else ''} each", "",
           "| Suite | Real actions found | Look-alikes published | Readings correct |", "|---|---|---|---|"]
    passed = True
    for suite in ("gate", "held_out"):
        r = [x for x in rows if x["suite"] == suite]
        yes, no = [x for x in r if x["enforcement"]], [x for x in r if not x["enforcement"]]
        found, wrong = sum(x["ok"] == trials for x in yes), sum(any(g is True for g in x["got"]) for x in no)
        out.append(f"| {suite} | {found} of {len(yes)} | {wrong} of {len(no)} | {sum(x['ok'] for x in r)} of {len(r) * trials} |")
        if suite == "gate":
            passed = wrong == 0 and found >= 9
    out += ["", f"Gate: 0 look-alikes published & 9 of 10 real actions found, in every trial → **{'PASSED' if passed else 'FAILED'}**", "",
            f"Errors: {errors} of {n} · summaries replaced by the regulator's text: {replaced} · tokens: {tokens[0]} in, {tokens[1]} out · median {times[n // 2]:.1f} s per article", "",
            "| Case | Suite | Expected | Correct | Title |", "|---|---|---|---|---|"]
    out += [f"| {x['id']} | {x['suite']} | {'action' if x['enforcement'] else 'look-alike'} | {x['ok']}/{trials} | {x['title'][:90]} |" for x in rows]
    report = "\n".join(out) + "\n"
    name = "keywords" if keywords else "open"
    ew.write(os.path.join(ROOT, "evals", "reports", f"{name}.md"), report)
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report)
    return 0 if passed or keywords else 1


if __name__ == "__main__":
    sys.exit(main())
