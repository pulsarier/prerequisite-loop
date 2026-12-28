"""Earliest availability for persistent resources with timed steps."""
import argparse
import json
from pathlib import Path


def minute(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected nonnegative integer minutes")
    return value


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty label")
    return value


def analyze(flow):
    if not isinstance(flow, dict) or set(flow) != {"goal", "initial", "steps"}:
        raise ValueError("Expected goal, initial and steps only")
    goal = label(flow["goal"])
    initial = flow["initial"]
    steps = flow["steps"]
    if not isinstance(initial, list) or not isinstance(steps, list):
        raise ValueError("Expected initial and steps arrays")
    times = {label(item): 0 for item in initial}
    producers = {}
    chosen = {}
    names = set()
    for step in steps:
        if not isinstance(step, dict) or set(step) - {"id", "needs", "gives", "opens", "until", "duration"}:
            raise ValueError("Unexpected step field")
        name = label(step["id"])
        if name in names or not isinstance(step["needs"], list):
            raise ValueError("Duplicate step or invalid needs")
        names.add(name)
        for item in step["needs"]:
            label(item)
        minute(step.get("duration", 0))
        minute(step.get("opens", 0))
        if "until" in step:
            minute(step["until"])
        producers.setdefault(label(step["gives"]), []).append(step)

    def start(step):
        return max([step.get("opens", 0)] + [times[item] for item in step["needs"]])

    changed = True
    while changed:
        changed = False
        for step in steps:
            if not all(item in times for item in step["needs"]):
                continue
            begin = start(step)
            end = begin + step.get("duration", 0)
            if "until" in step and (begin >= step["until"] or end > step["until"]):
                continue
            output = step["gives"]
            if output not in times or end < times[output]:
                times[output] = end
                chosen[output] = step
                changed = True

    plan = []
    seen = set()
    blockers = []

    def explain(item, path):
        if item in path:
            blockers.append(dict(reason="cycle", path=path[path.index(item):] + [item]))
            return
        if item in seen:
            return
        seen.add(item)
        if item in times:
            if item in chosen:
                step = chosen[item]
                for need in step["needs"]:
                    explain(need, path + [item])
                plan.append(dict(step=step["id"], start=start(step), finish=times[item], gives=item))
            return
        if item not in producers:
            blockers.append(dict(reason="missing", path=path + [item]))
        for step in producers.get(item, []):
            missing = [need for need in step["needs"] if need not in times]
            if not missing:
                blockers.append(dict(reason="window", step=step["id"], earliest=start(step),
                                     until=step["until"], duration=step.get("duration", 0)))
            for need in missing:
                explain(need, path + [item])

    explain(goal, [])
    plan.sort(key=lambda row: row["start"])
    return dict(goal=goal, reachable=goal in times, minute=times.get(goal), plan=plan, blockers=blockers)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("flow", type=Path)
    args = parser.parse_args()
    try:
        report = analyze(json.loads(args.flow.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    raise SystemExit(int(not report["reachable"]))

