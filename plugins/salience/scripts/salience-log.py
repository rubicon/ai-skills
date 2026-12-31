#!/usr/bin/env python3
"""salience-log.py — record what was published and what came of it.

  add         record a published post
  label       set pillar, format or hook on a post already recorded
  outcome     record what a post produced, as seen on a given day
  import      load LinkedIn's analytics export (.xlsx, or the post table .csv)
  due         list posts whose 7-day or 30-day outcome should be recorded now, and count the missed ones
  experiment  add an experiment, its result, or one measurement
  status      say what is recorded, or that nothing is
  show        print the records
  remove      delete one record
  init        create the store files
  converted   rename an old YAML log once its records are in the store

The store is content-log.json and experiments.json under $SALIENCE_HOME
(default ~/.claude/salience). Output is JSON. Run a command with -h for options.
"""
import sys

sys.dont_write_bytecode = True  # keep the installed plugin directory clean

import argparse, datetime, json, os

import salience_store as store
from salience_store import LABELS, METRICS, POSTS, EXPERIMENTS, TEXT_TIERS, WINDOWS, StoreError
from salience_export import post_key, range_from_name, read_posts

SOURCES = ("paste", "linkedin-export", "api", "reported")


def new_post(ident, date, url=None):
    return {"id": ident, "date": date, "url": url, "pillar": None, "format": None, "hook_type": None,
            "labelled_on": None, "claim": None, "goal": None, "note": None,
            "outcomes": {"d7": None, "d30": None, "other": []}}


def free_id(doc, date):
    taken = {r["id"] for r in doc["records"]}
    base = ident = f"post-{date}"
    n = 1
    while ident in taken:
        n += 1
        ident = f"{base}-{n}"
    return ident


def by_url(doc):
    return {post_key(r["url"]): r for r in doc["records"] if r["url"]}


def reading_for(post, observed):
    """The reading that `observed` belongs to, created when there is none."""
    age = (store.past_date(observed, "observed date") - store.parse_date(post["date"])).days
    if age < 0:
        raise StoreError(f"{observed} is before {post['id']} was published ({post['date']})")
    window, outcomes = store.window_for(age), post["outcomes"]
    fresh = {"observed": observed, "sources": [], "tier1": None, "tier2": None, "tier3": None, "tier4": {}}
    if window == "other":
        for reading in outcomes["other"]:
            if reading["observed"] == observed:
                return window, reading
        outcomes["other"].append(fresh)
        return window, fresh
    if outcomes[window] is None:
        outcomes[window] = fresh
    return window, outcomes[window]


def merge_numbers(reading, observed, numbers, source, replace=False):
    """Add numbers to a reading. Returns the ones it did not take: conflicts, and growth with the day kept.

    A different number for the same day is a conflict. From another day both are true, and the first stays.
    """
    clashes = {} if replace else {k: v for k, v in numbers.items() if reading["tier4"].get(k, v) != v}
    kept = {k: store.day_of(reading, k) for k in clashes if store.day_of(reading, k) != observed}
    numbers = {k: v for k, v in numbers.items() if k not in clashes}
    days = {k: store.day_of(reading, k) for k in reading["tier4"]}
    days.update({k: observed for k in numbers if replace or k not in days})
    reading["tier4"].update(numbers)
    reading.pop("observed_on", None)
    if days and reading["observed"] not in days.values():
        reading["observed"] = min(days.values())
    own = {k: d for k, d in days.items() if d != reading["observed"]}
    if own:
        reading["observed_on"] = own
    if numbers and source not in reading["sources"]:
        reading["sources"].append(source)
    return {k: v for k, v in clashes.items() if k not in kept}, kept


def cmd_init(a):
    for name in (POSTS, EXPERIMENTS):
        with store.editing(name):
            pass
    return {"store": store.home()}


def cmd_add(a):
    store.past_date(a.date)
    with store.editing(POSTS) as doc:
        if a.url and post_key(a.url) in by_url(doc):
            raise StoreError(f"that post is already recorded as {by_url(doc)[post_key(a.url)]['id']}")
        post = new_post(a.id or free_id(doc, a.date), a.date, a.url)
        post.update(claim=a.claim, goal=a.goal, note=a.note)
        set_labels(post, a)
        doc["records"].append(post)
    return {"id": post["id"], "follow_up": {w: str(store.parse_date(a.date) + datetime.timedelta(days=n))
                                            for w, n in (("d7", 7), ("d30", 30))}}


def set_labels(post, a):
    given = {name: getattr(a, name) for name in LABELS if getattr(a, name) is not None}
    if given:
        post.update(given, labelled_on=str(store.today()))


def cmd_label(a):
    with store.editing(POSTS) as doc:
        post = store.find(doc, a.id)
        set_labels(post, a)
    return {"id": a.id, **{name: post[name] for name in LABELS}}


def cmd_outcome(a):
    numbers = {m: getattr(a, m) for m in METRICS if getattr(a, m) is not None}
    texts = {t: getattr(a, t) for t in TEXT_TIERS if getattr(a, t)}
    if not (numbers or texts or a.none):
        raise StoreError("nothing to record: give a number, a --tier1/2/3 outcome, or --none TIER")
    for metric, value in numbers.items():
        if value < 0:
            raise StoreError(f"{metric} cannot be negative")
    with store.editing(POSTS) as doc:
        window, reading = reading_for(store.find(doc, a.id), a.observed)
        clashes, kept = merge_numbers(reading, a.observed, numbers, a.source, a.replace)
        if clashes:
            raise StoreError("already recorded with a different value: " + ", ".join(
                f"{k} is {reading['tier4'][k]}, not {v}" for k, v in clashes.items())
                + ". Add --replace to correct it")
        if a.replace:
            reading.update({tier: None for tier in [*texts, *(f"tier{n}" for n in a.none or ())]})
        for tier in a.none or ():
            if reading[f"tier{tier}"] or f"tier{tier}" in texts:
                raise StoreError(f"tier {tier} already has an outcome, so it cannot be recorded as none")
            reading[f"tier{tier}"] = []
        for tier, items in texts.items():
            reading[tier] = (reading[tier] or []) + [i for i in items if i not in (reading[tier] or [])]
        if a.source not in reading["sources"]:
            reading["sources"].append(a.source)
    out = {"id": a.id, "window": window, "recorded": reading}
    if kept:
        out["kept"] = kept
    return out


def cmd_import(a):
    workbook = a.file.lower().endswith((".xlsx", ".xlsm"))
    named_from, named_to = range_from_name(a.file) if workbook else (None, None)
    start, as_of = a.from_ or named_from, a.as_of or named_to
    if workbook and not (start and as_of):
        raise StoreError("the workbook's numbers cover only the dates it was exported for, and its name "
                         "does not give them. Add --from and --as-of (the first and last day)")
    if not as_of:
        raise StoreError("add --as-of with the day the table was exported")
    end = store.past_date(as_of, "--as-of")
    first = store.parse_date(start, "--from") if start else None
    out = {"created": 0, "updated": 0, "unlabelled": [], "skipped": [], "conflicts": [], "kept": []}
    found = read_posts(a.file, a.day_first)
    with store.editing(POSTS) as doc:
        known = by_url(doc)
        for key, item in sorted(found.items(), key=lambda kv: (kv[1]["date"], kv[0])):
            if item["date"] > end:
                raise StoreError(f"{item['url']} is dated {item['date']}, after the export ends. "
                                 "Check --as-of, or add --day-first")
            if first and item["date"] < first:
                out["skipped"].append({"url": item["url"], "reason":
                                       "published before the export's first day, so its numbers are partial"})
                continue
            if not item["metrics"]:
                out["skipped"].append({"url": item["url"], "reason": "no numbers in the export"})
                continue
            post = known.get(key)
            if post is None:
                post = new_post(free_id(doc, item["date"]), str(item["date"]), item["url"])
                doc["records"].append(post)
                out["created"] += 1
                before = None
            else:
                before = json.dumps(post)
            window, reading = reading_for(post, as_of)
            clashes, kept = merge_numbers(reading, as_of, item["metrics"], "linkedin-export")
            if kept:
                out["kept"].append({"id": post["id"], "window": window, "numbers": kept})
            for metric, value in clashes.items():
                out["conflicts"].append({"id": post["id"], "window": window, "metric": metric,
                                         "recorded": reading["tier4"][metric], "export": value})
            if before is not None and json.dumps(post) != before:
                out["updated"] += 1
            if not all(post[name] for name in LABELS):
                out["unlabelled"].append(post["id"])
    return out


def cmd_due(a):
    today = store.today()
    due, missed = [], 0
    for post in store.load(POSTS)["records"]:
        published = store.parse_date(post["date"])
        for window, (opens, closes) in WINDOWS.items():
            age = (today - published).days
            if post["outcomes"][window] is not None or age < opens:
                continue
            if age <= closes:
                due.append({"id": post["id"], "window": window,
                            "closes": str(published + datetime.timedelta(days=closes))})
            else:
                missed += 1
    return {"due": due, "missed": missed}


def numbers_from(pairs):
    out = {}
    for pair in pairs or ():
        name, _, text = pair.partition("=")
        out[name] = number(text)
    return out


def number(text):
    try:
        value = float(text)
    except ValueError:
        value = None
    if not store.is_number(value):
        raise StoreError(f"{text!r} is not a number")
    return int(value) if value.is_integer() and "." not in text else value


def cmd_experiment(a):
    with store.editing(EXPERIMENTS) as doc:
        if a.step == "add":
            if any(r["id"] == a.id for r in doc["records"]):
                raise StoreError(f"{a.id} already exists")
            record = {"id": a.id, "hypothesis": a.hypothesis, "changed": a.changed, "started": a.started,
                      "window_days": a.window_days, "baseline": numbers_from(a.baseline), "result": {},
                      "conclusion": None, "note": a.note, "observations": []}
            doc["records"].append(record)
        else:
            record = store.find(doc, a.id)
            if a.step == "result":
                record["result"].update(numbers_from(a.result))
                record["conclusion"] = a.conclusion or record["conclusion"]
                record["note"] = a.note or record["note"]
            else:
                store.past_date(a.date, "observation date")
                record["observations"].append({"date": a.date, "group": a.group, "metric": a.metric,
                                               "value": number(a.value)})
    return record


def cmd_status(a):
    posts, experiments = store.load(POSTS)["records"], store.load(EXPERIMENTS)["records"]
    legacy = store.needs_conversion()
    out = {"store": store.home(), "empty": not (posts or experiments or legacy), "posts": len(posts),
           "experiments": len(experiments),
           "unlabelled": sum(not all(p[n] for n in LABELS) for p in posts),
           "with_d7": sum(p["outcomes"]["d7"] is not None for p in posts),
           "with_d30": sum(p["outcomes"]["d30"] is not None for p in posts),
           "first": min((p["date"] for p in posts), default=None),
           "last": max((p["date"] for p in posts), default=None),
           "needs_conversion": legacy, "next": None}
    if legacy:
        out["next"] = (f"{' and '.join(legacy)} holds records this store does not have. Enter each one with "
                       "add, outcome or experiment, check the counts with the user, then run converted")
    elif not posts:
        out["next"] = "no posts recorded: import a LinkedIn analytics export, or add a post and paste its numbers"
    return out


def cmd_show(a):
    return store.load(EXPERIMENTS if a.experiments else POSTS)["records"]


def cmd_remove(a):
    for name in (POSTS, EXPERIMENTS):
        if any(r["id"] == a.id for r in store.load(name)["records"]):
            with store.editing(name) as doc:
                doc["records"].remove(store.find(doc, a.id))
            return {"removed": a.id}
    raise StoreError(f"no record with id {a.id}")


def cmd_converted(a):
    old = os.path.join(store.home(), a.file)
    new = old + ".converted"
    if os.path.exists(new):
        raise StoreError(f"{new} already exists")
    try:
        os.rename(old, new)
    except OSError as e:
        raise StoreError(f"cannot rename {old}: {e}")
    return {"renamed": new}


def parser():
    p = argparse.ArgumentParser(prog="salience-log.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)

    def command(name, run, **kw):
        c = sub.add_parser(name, **kw)
        c.set_defaults(run=run)
        return c

    def labels(c):
        c.add_argument("--pillar")
        c.add_argument("--format")
        c.add_argument("--hook", dest="hook_type")

    command("init", cmd_init)
    c = command("add", cmd_add)
    c.add_argument("--date", required=True, help="the day it was published")
    for name in ("url", "id", "claim", "goal", "note"):
        c.add_argument("--" + name)
    labels(c)
    c = command("label", cmd_label)
    c.add_argument("id")
    labels(c)
    c = command("outcome", cmd_outcome)
    c.add_argument("id")
    c.add_argument("--observed", required=True, metavar="DATE", help="the day these numbers were true")
    c.add_argument("--source", choices=SOURCES, default="reported")
    for tier in TEXT_TIERS:
        c.add_argument("--" + tier, action="append", metavar="TEXT", help="repeat for each outcome")
    c.add_argument("--none", action="append", choices=("1", "2", "3"), metavar="TIER",
                   help="asked, and there was nothing in this tier")
    for metric in METRICS:
        c.add_argument("--" + metric.replace("_", "-"), type=int)
    c.add_argument("--replace", action="store_true", help="replace what is recorded for the numbers and tiers given")
    c = command("import", cmd_import)
    c.add_argument("file")
    c.add_argument("--from", dest="from_", metavar="DATE", help="first day the export covers")
    c.add_argument("--as-of", metavar="DATE", help="last day the export covers, or the day it was made")
    c.add_argument("--day-first", action="store_true", help="read 3/2/2026 as 3 February")
    command("due", cmd_due)

    steps = command("experiment", cmd_experiment).add_subparsers(dest="step", required=True)
    c = steps.add_parser("add")
    c.add_argument("--id", required=True)
    c.add_argument("--hypothesis", required=True)
    c.add_argument("--changed")
    c.add_argument("--started", required=True, metavar="DATE")
    c.add_argument("--window-days", type=int)
    c.add_argument("--baseline", action="append", metavar="NAME=NUMBER")
    c.add_argument("--note")
    c = steps.add_parser("result")
    c.add_argument("id")
    c.add_argument("--result", action="append", metavar="NAME=NUMBER")
    c.add_argument("--conclusion")
    c.add_argument("--note")
    c = steps.add_parser("observe")
    c.add_argument("id")
    for name in ("date", "group", "metric", "value"):
        c.add_argument("--" + name, required=True)

    command("status", cmd_status)
    command("show", cmd_show).add_argument("--experiments", action="store_true")
    command("remove", cmd_remove).add_argument("id")
    command("converted", cmd_converted).add_argument("file", choices=store.LEGACY)
    return p


def main():
    args = parser().parse_args()
    try:
        print(json.dumps(args.run(args), indent=2, ensure_ascii=False))
    except StoreError as e:
        print(f"salience-log: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
