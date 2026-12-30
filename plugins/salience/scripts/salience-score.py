#!/usr/bin/env python3
"""salience-score.py — work out how much the recorded numbers can support.

  rank      order posts by a metric. A ranking is a count, so it has no confidence
  patterns  count which labels the user's best and worst tenth of posts carry
  compare   compare two groups now. The result is exploratory
  declare   write down a comparison before its results exist
  score     score a declared comparison once its results are in

What can be compared, after `compare` or `declare ID --hypothesis TEXT`:
  posts        two values of pillar, format or hook_type
  periods      posts published in two separate periods
  experiment   two groups of measurements in one experiment

Reads the store, never the conversation. Output is JSON. Bands, lowest first:
no-read, unconfirmed, directional, supported; not-yet before a declared
comparison is due. Run a command with -h for options.
"""
import sys

sys.dont_write_bytecode = True  # keep the installed plugin directory clean

import argparse, collections, datetime, json, os, statistics

import salience_store as store
from salience_stats import permutation_test
from salience_store import EXPERIMENTS, LABELS, METRICS, POSTS, WINDOWS, StoreError

CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "calibration.json")
DATA_TIERS = {"paste": "T0", "reported": "T0", "linkedin-export": "T1", "api": "T2"}
RANK_NOTE = ("A ranking only orders what was recorded. The top posts were picked by their result, so nothing "
             "about why they did well can be concluded from it.")


PATTERN_NOTE = ("These posts were picked by their result, so a pattern here is an idea to test and not a finding. "
                "To confirm one, declare it and score it on posts published later.")


def ready():
    old = store.needs_conversion()
    if old:
        raise StoreError(f"{' and '.join(old)} holds records that are not in the store, so a score would leave "
                         "them out. Convert them first (salience-log.py status)")


def readings(metric, window):
    """(posts with a value, how many had none)."""
    posts = store.load(POSTS)["records"]
    if not posts:
        raise StoreError("no posts are recorded. Run salience-log.py status for what to do")
    found, missing = [], 0
    for post in posts:
        reading = post["outcomes"][window]
        if reading is None or metric not in reading["tier4"]:
            missing += 1
            continue
        age = (store.parse_date(reading["observed"]) - store.parse_date(post["date"])).days
        found.append({"post": post, "value": reading["tier4"][metric], "age": age, "reading": reading})
    return found, missing


def cmd_rank(a):
    ready()
    found, missing = readings(a.metric, a.window)
    found.sort(key=lambda f: (-f["value"], f["post"]["date"], f["post"]["id"]))
    values = [f["value"] for f in found]
    return {"metric": a.metric, "window": a.window,
            "ranking": [{"rank": values.index(f["value"]) + 1, "id": f["post"]["id"], "date": f["post"]["date"],
                         **{n: f["post"][n] for n in LABELS}, "value": f["value"]} for f in found],
            "left_out": {"no_outcome_in_window": missing}, "note": RANK_NOTE}


def cmd_patterns(a):
    ready()
    with open(CONFIG, encoding="utf-8") as fh:
        needed = json.load(fh)["patterns"]
    reactions, _ = readings("reactions", a.window)
    comments = {f["post"]["id"]: f["value"] for f in readings("comments", a.window)[0]}
    dated = sum(p["outcomes"][a.window] is not None for p in store.load(POSTS)["records"])
    both = [(f["value"] + needed["comment_weight"] * comments[f["post"]["id"]], f["post"][a.by])
            for f in reactions if f["post"]["id"] in comments]
    scored = sorted(((score, label) for score, label in both if label is not None), reverse=True)
    out = {"window": a.window, "by": a.by, "posts": len(scored),
           "score": f"reactions + {needed['comment_weight']} x comments",
           "left_out": {"no_reactions_or_comments": dated - len(both), "no_label": len(both) - len(scored)}}
    if len(scored) < needed["min_posts"]:
        return {**out, "needed": needed["min_posts"],
                "note": f"A tenth of {len(scored)} posts is too few to show a pattern. Use rank to see what did well"}
    size = len(scored) // 10
    # Posts tied with the last one in are kept, so chance does not decide which count.
    top = [s for s in scored if s[0] >= scored[size - 1][0]]
    bottom = [s for s in scored if s[0] <= scored[-size][0]]
    counts = [collections.Counter(label for _, label in group) for group in (top, bottom, scored)]
    rows = []
    for value, total in counts[2].most_common():
        high, low = counts[0][value], counts[1][value]
        rows.append({"value": value, "top": high, "bottom": low, "all": total, "pattern":
                     high >= needed["min_top_posts"] and high * len(scored) > total * len(top)
                     and low * len(scored) <= total * len(bottom)})
    for name, group in (("top", top), ("bottom", bottom)):
        out[name] = {"n": len(group), "scores": [group[-1][0], group[0][0]]}
    return {**out, "labels": rows, "note": PATTERN_NOTE}


def spec_from(a):
    """The comparison as it is stored: everything that must be fixed before the results are seen."""
    if a.what != "periods" and a.groups[0] == a.groups[1]:
        raise StoreError("name two different groups")
    spec = {"what": a.what, "metric": a.metric}
    if a.what == "experiment":
        return {**spec, "surface": a.surface, "groups": a.groups, "to": getattr(a, "to", None)}
    spec["window"] = a.window
    if a.what == "posts":
        spec.update(by=a.by, groups=a.groups, ranges=[[a.from_, a.to]] * 2)
    else:
        spec.update(groups=["first", "second"], ranges=[a.first, a.second])
    for start, end in spec["ranges"]:
        if store.parse_date(start) > store.parse_date(end):
            raise StoreError(f"{start} is after {end}")
    if a.what == "periods" and max(a.first[0], a.second[0]) <= min(a.first[1], a.second[1]):
        raise StoreError("the two periods overlap")
    return spec


def groups_of_posts(spec):
    names, groups = spec["groups"], {g: [] for g in spec["groups"]}
    lost = {"no_outcome_in_window": 0, "no_label": 0, "other_groups": 0}
    found, _ = readings(spec["metric"], spec["window"])
    have = {f["post"]["id"]: f for f in found}
    for post in store.load(POSTS)["records"]:
        inside = [n for n, (start, end) in zip(names, spec["ranges"]) if start <= post["date"] <= end]
        if not inside:
            continue
        name = post[spec["by"]] if spec["what"] == "posts" else inside[0]
        if name is None:
            lost["no_label"] += 1
        elif name not in groups:
            lost["other_groups"] += 1
        elif post["id"] not in have:
            lost["no_outcome_in_window"] += 1
        else:
            groups[name].append(have[post["id"]])
    return groups, lost


def groups_of_measurements(ident, spec):
    record = store.find(store.load(EXPERIMENTS), ident)
    groups, others = {g: [] for g in spec["groups"]}, 0
    for item in record["observations"]:
        if item["metric"] == spec["metric"] and (spec["to"] is None or item["date"] <= spec["to"]):
            if item["group"] in groups:
                groups[item["group"]].append({"value": item["value"], "date": item["date"]})
            else:
                others += 1
    if spec["surface"] == "outreach" and any(i["value"] not in (0, 1) for g in groups.values() for i in g):
        raise StoreError("an outreach measurement is one message: record 1 for a reply and 0 for none, "
                         "so every value must be 0 or 1")
    return groups, {"other_groups": others}


def doubts(spec, groups, declared):
    """Why a result cannot confirm anything, in the user's words."""
    if declared is None:
        return ["the comparison was not declared before the results were seen"]
    out = []
    items = [i for g in groups.values() for i in g]
    if any((i["post"]["date"] if "post" in i else i["date"]) < declared for i in items):
        out.append(f"some results are from before it was declared on {declared}")
    if spec["what"] == "posts" and any(i["post"]["labelled_on"] > i["reading"]["observed"] for i in items):
        out.append(f"some {spec['by']} labels were added after the numbers were in")
    return out


def summary(items):
    if not items:
        return {"n": 0}
    values = [i["value"] for i in items]
    out = {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values)}
    if "age" in items[0]:
        ages = [i["age"] for i in items]
        out["age_days"] = [min(ages), max(ages)]
    return out


def number(value):
    return f"{value:,.0f}" if abs(value) >= 100 or value == int(value) else f"{value:.3g}"


def judge(ident, spec, declared):
    ready()
    with open(CONFIG, encoding="utf-8") as fh:
        config = json.load(fh)
    surface = spec.get("surface", "post")
    cal = config["surfaces"][surface]
    if spec["what"] == "experiment":
        groups, lost = groups_of_measurements(ident, spec)
    else:
        groups, lost = groups_of_posts(spec)
    (a, first), (b, second) = groups.items()
    why = doubts(spec, groups, declared)
    out = {"comparison": spec, "kind": "exploratory" if why else "declared",
           "groups": {name: summary(items) for name, items in groups.items()}, "left_out": lost}
    if why:
        out["exploratory_because"] = why
    if spec["what"] != "experiment":
        used = collections.Counter(DATA_TIERS[s] for g in groups.values() for i in g for s in i["reading"]["sources"])
        out["data_tiers"] = dict(sorted(used.items()))
    sizes, statistic = (len(first), len(second)), ""
    values = [i["value"] for i in first + second]
    if min(sizes) < cal["directional_min"]:
        out["band"] = "no-read"
        out["reason"] = f"fewer than {cal['directional_min']} {cal['unit']} in a group"
    elif len(set(values)) == 1:
        out.update(band="no-read", reason="every result has the same value", all_equal=True)
    else:
        test = permutation_test([i["value"] for i in first], [i["value"] for i in second])
        out.update(difference=out["groups"][a]["mean"] - out["groups"][b]["mean"], **test)
        if test["p"] > config["alpha"]:
            out["band"] = "unconfirmed"
        elif why or cal["supported_min"] is None or min(sizes) < cal["supported_min"]:
            out["band"] = "directional"
        else:
            out["band"] = "supported"
        shown = "p < 0.001" if test["p"] < .001 else f"p = {test['p']:.3f}"
        statistic = f"mean {spec['metric']} {number(out['groups'][a]['mean'])} against " \
                    f"{number(out['groups'][b]['mean'])}, {shown}, "
    if out["band"] != "supported":
        out["to_settle"] = to_settle(out, cal, dict(zip(groups, sizes)), why)
    detail = statistic or out["reason"] + ", "
    out["line"] = (f"Confidence: {out['band']} ({a} against {b}: {detail}"
                   f"{sizes[0]} and {sizes[1]} {cal['unit']}, {out['kind']})")
    return out


def to_settle(out, cal, sizes, why):
    """What would change the answer, so a refusal is never the end of it."""
    target = cal["supported_min"]
    need = {"per_group_for_any_read": cal["directional_min"], "per_group_for_supported": target,
            "short_by": {name: max(0, (target or cal["directional_min"]) - n) for name, n in sizes.items()}}
    if target is None:
        need["how"] = ("Nothing here can settle it. One week's count depends on the week before, and there is no "
                       "comparison group, so this stays directional at best")
    elif out.get("all_equal") and min(sizes.values()) >= target:
        need["how"] = (f"More of the same will not settle it: both groups have {target} {cal['unit']} or more and "
                       "every result is identical. Test a bigger change, or measure something that varies")
        return need
    elif out["band"] == "unconfirmed" and min(sizes.values()) >= target:
        need["per_group_for_smaller_difference"] = cal["smaller_effect_min"]
        need["how"] = (f"A large difference would probably have shown by now. Finding a smaller one takes about "
                       f"{cal['smaller_effect_min']} {cal['unit']} in each group")
    else:
        need["how"] = f"{target} {cal['unit']} in each group"
    if target is not None and why:
        need["how"] += ", and declare the comparison first, then judge it only on results that come after"
    return need


def cmd_compare(a):
    return judge(getattr(a, "experiment_id", None), spec_from(a), None)


def cmd_declare(a):
    spec = spec_from(a)
    today = str(store.today())
    end = spec["to"] if a.what == "experiment" else max(r[1] for r in spec["ranges"])
    store.parse_date(end, "--to")
    record = {"id": a.id, "hypothesis": a.hypothesis, "changed": None, "started": today, "window_days": None,
              "baseline": {}, "result": {}, "conclusion": None, "note": None, "observations": [],
              "declared": {"on": today, "comparison": spec}}
    with store.editing(EXPERIMENTS) as doc:
        if any(r["id"] == a.id for r in doc["records"]):
            raise StoreError(f"{a.id} already exists. A declared comparison is not changed; declare a new one")
        doc["records"].append(record)
    return {"id": a.id, "declared": record["declared"], "ready_on": ready_on(spec)}


def ready_on(spec):
    """The first day every result can be in."""
    if spec["what"] == "experiment":
        last, wait = spec["to"], 1
    else:
        last, wait = max(r[1] for r in spec["ranges"]), WINDOWS[spec["window"]][1] + 1
    return str(store.parse_date(last) + datetime.timedelta(days=wait))


def cmd_score(a):
    record = store.find(store.load(EXPERIMENTS), a.id)
    if not record.get("declared"):
        raise StoreError(f"{a.id} was not declared. Use compare for an exploratory look")
    spec = record["declared"]["comparison"]
    due = ready_on(spec)
    if str(store.today()) < due:
        return {"comparison": spec, "band": "not-yet", "ready_on": due,
                "line": f"Confidence: not-yet (results are complete on {due})"}
    return judge(a.id, spec, record["declared"]["on"])


def parser():
    p = argparse.ArgumentParser(prog="salience-score.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)

    def metric(c):
        c.add_argument("--metric", choices=METRICS, required=True)
        c.add_argument("--window", choices=tuple(WINDOWS), required=True)

    def comparisons(c, declaring):
        what = c.add_subparsers(dest="what", required=True)
        c = what.add_parser("posts")
        metric(c)
        c.add_argument("--by", choices=LABELS, required=True)
        c.add_argument("--groups", nargs=2, required=True, metavar=("A", "B"))
        c.add_argument("--from", dest="from_", required=True, metavar="DATE", help="first publication day")
        c.add_argument("--to", required=True, metavar="DATE", help="last publication day")
        c = what.add_parser("periods")
        metric(c)
        for name in ("--first", "--second"):
            c.add_argument(name, nargs=2, required=True, metavar=("FROM", "TO"))
        c = what.add_parser("experiment")
        if declaring:
            c.add_argument("--to", required=True, metavar="DATE", help="last day of measurement")
        else:
            c.add_argument("experiment_id")
        c.add_argument("--surface", choices=("outreach", "profile"), required=True,
                       help="outreach: one 0 or 1 per message. profile: one count per week")
        c.add_argument("--metric", required=True)
        c.add_argument("--groups", nargs=2, required=True, metavar=("A", "B"))

    c = sub.add_parser("rank")
    c.set_defaults(run=cmd_rank)
    metric(c)
    c = sub.add_parser("patterns")
    c.set_defaults(run=cmd_patterns)
    c.add_argument("--window", choices=tuple(WINDOWS), required=True)
    c.add_argument("--by", choices=LABELS, required=True)
    c = sub.add_parser("compare")
    c.set_defaults(run=cmd_compare)
    comparisons(c, False)
    c = sub.add_parser("declare")
    c.set_defaults(run=cmd_declare)
    c.add_argument("id")
    c.add_argument("--hypothesis", required=True)
    comparisons(c, True)
    c = sub.add_parser("score")
    c.set_defaults(run=cmd_score)
    c.add_argument("id")
    return p


def main():
    args = parser().parse_args()
    try:
        print(json.dumps(args.run(args), indent=2, ensure_ascii=False))
    except StoreError as e:
        print(f"salience-score: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
