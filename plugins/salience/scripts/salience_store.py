"""The analytics store: content-log.json and experiments.json.

Shared by every script that reads or writes these files, so there is one
definition of a valid record. Standard library only: the plugin installs on
machines where nothing else can be assumed.
"""
import contextlib, datetime, json, math, os, tempfile

try:
    import fcntl
except ImportError:  # Windows has no fcntl; writes there are atomic but not locked.
    fcntl = None

SCHEMA_VERSION = 1
POSTS, EXPERIMENTS = "content-log.json", "experiments.json"
LEGACY = ("content-log.yaml", "experiments.yaml")

# Age in days at which a reading counts as the 7-day or 30-day outcome. People
# do not come back on the exact day, so each window has some room.
WINDOWS = {"d7": (5, 10), "d30": (26, 37)}
METRICS = ("impressions", "members_reached", "engagements", "reactions", "comments",
           "reposts", "saves", "sends")
LABELS = ("pillar", "format", "hook_type")
TEXT_TIERS = ("tier1", "tier2", "tier3")

POST_KEYS = {"id", "date", "url", *LABELS, "labelled_on", "claim", "goal", "note", "outcomes"}
READING_KEYS = {"observed", "sources", *TEXT_TIERS, "tier4"}
EXPERIMENT_KEYS = {"id", "hypothesis", "changed", "started", "window_days", "baseline", "result",
                   "conclusion", "note", "observations"}
OBSERVATION_KEYS = {"date", "group", "metric", "value"}


class StoreError(Exception):
    """A problem to show the user as one plain line."""


def home():
    return os.path.expanduser(os.environ.get("SALIENCE_HOME") or "~/.claude/salience")


def parse_date(text, what="date"):
    try:
        day = datetime.date.fromisoformat(text)
        if text == day.isoformat():
            return day
    except (TypeError, ValueError):
        pass
    raise StoreError(f"{what} must be a real date written YYYY-MM-DD, not {text!r}")


def today():
    return datetime.date.today()


def past_date(text, what="date"):
    """A date that has already come."""
    day = parse_date(text, what)
    if day > today():
        raise StoreError(f"{what} {text} is in the future (today is {today()})")
    return day


def window_for(age):
    for name, (first, last) in WINDOWS.items():
        if first <= age <= last:
            return name
    return "other"


def is_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _keys(record, expected, where, optional=frozenset()):
    if not isinstance(record, dict):
        raise StoreError(f"{where} is not an object")
    unknown = set(record) - expected - optional
    if unknown:
        raise StoreError(f"{where} has unknown fields: {', '.join(sorted(unknown))}")
    if expected - set(record):
        raise StoreError(f"{where} is missing fields: {', '.join(sorted(expected - set(record)))}")


def _text(record, names, where):
    for name in names:
        if record[name] is not None and not isinstance(record[name], str):
            raise StoreError(f"{where}: {name} must be text or null")


def day_of(reading, metric):
    """The day this number was true. `observed_on` holds the ones that differ from the rest."""
    return reading.get("observed_on", {}).get(metric, reading["observed"])


def _check_reading(reading, published, window, where):
    _keys({k: v for k, v in reading.items() if k != "observed_on"} if isinstance(reading, dict) else reading,
          READING_KEYS, where)
    age = (parse_date(reading["observed"], f"{where} observed date") - published).days
    if age < 0:
        raise StoreError(f"{where} was observed before the post was published")
    if window_for(age) != window:
        raise StoreError(f"{where} was observed at {age} days, which is not in that window")
    if not reading["sources"] or not all(isinstance(s, str) for s in reading["sources"]):
        raise StoreError(f"{where} has no source")
    for tier in TEXT_TIERS:
        items = reading[tier]
        if items is not None and not (isinstance(items, list) and all(isinstance(i, str) for i in items)):
            raise StoreError(f"{where}: {tier} must be a list of text, or null when it was not asked")
    if not isinstance(reading["tier4"], dict):
        raise StoreError(f"{where}: tier4 must be an object")
    for metric, value in reading["tier4"].items():
        if metric not in METRICS:
            raise StoreError(f"{where} has an unknown metric: {metric}")
        if not is_count(value):
            raise StoreError(f"{where}: {metric} must be a whole number, zero or more")
    own_days = reading.get("observed_on", {})
    if not isinstance(own_days, dict):
        raise StoreError(f"{where}: observed_on must be an object")
    for metric, date in own_days.items():
        if metric not in reading["tier4"]:
            raise StoreError(f"{where} has a date for {metric} and no number")
        if window_for((parse_date(date, f"{where} {metric} date") - published).days) != window:
            raise StoreError(f"{where}: {metric} was observed on {date}, which is not in that window")


def _check_post(record, where):
    _keys(record, POST_KEYS, where)
    published = parse_date(record["date"], f"{where} date")
    _text(record, ("url", *LABELS, "claim", "goal", "note"), where)
    if record["labelled_on"] is None and any(record[name] is not None for name in LABELS):
        raise StoreError(f"{where} has labels but no labelled_on date")
    if record["labelled_on"] is not None:
        parse_date(record["labelled_on"], f"{where} labelled_on date")
    outcomes = record["outcomes"]
    _keys(outcomes, {"d7", "d30", "other"}, f"{where} outcomes")
    for window in WINDOWS:
        if outcomes[window] is not None:
            _check_reading(outcomes[window], published, window, f"{where} {window} outcome")
    if not isinstance(outcomes["other"], list):
        raise StoreError(f"{where}: other outcomes must be a list")
    for reading in outcomes["other"]:
        _check_reading(reading, published, "other", f"{where} other outcome")


def _check_experiment(record, where):
    # salience-score.py writes `declared` when a comparison is fixed before its results.
    _keys(record, EXPERIMENT_KEYS, where, optional={"declared"})
    if "declared" in record:
        _keys(record["declared"], {"on", "comparison"}, f"{where} declared")
        parse_date(record["declared"]["on"], f"{where} declared date")
    parse_date(record["started"], f"{where} started date")
    _text(record, ("hypothesis", "changed", "conclusion", "note"), where)
    if record["window_days"] is not None and not (is_count(record["window_days"]) and record["window_days"]):
        raise StoreError(f"{where}: window_days must be a whole number above zero")
    for name in ("baseline", "result"):
        if not isinstance(record[name], dict) or not all(is_number(v) for v in record[name].values()):
            raise StoreError(f"{where}: {name} must hold only numbers")
    if not isinstance(record["observations"], list):
        raise StoreError(f"{where}: observations must be a list")
    for item in record["observations"]:
        _keys(item, OBSERVATION_KEYS, f"{where} observation")
        parse_date(item["date"], f"{where} observation date")
        _text(item, ("group", "metric"), f"{where} observation")
        if not is_number(item["value"]):
            raise StoreError(f"{where} observation: value must be a number")


CHECKS = {POSTS: _check_post, EXPERIMENTS: _check_experiment}


def validate(name, doc):
    if not isinstance(doc, dict) or set(doc) != {"schema_version", "records"}:
        raise StoreError(f"{name} must hold schema_version and records")
    if doc["schema_version"] != SCHEMA_VERSION:
        raise StoreError(f"{name} has schema_version {doc['schema_version']!r}; this version reads {SCHEMA_VERSION}")
    if not isinstance(doc["records"], list):
        raise StoreError(f"{name}: records must be a list")
    seen = set()
    for number, record in enumerate(doc["records"], 1):
        ident = record.get("id") if isinstance(record, dict) else None
        if not isinstance(ident, str) or not ident:
            raise StoreError(f"{name}: record {number} is missing fields: id")
        if ident in seen:
            raise StoreError(f"{name}: duplicate id {ident}")
        seen.add(ident)
        CHECKS[name](record, f"{name}: {ident}")


def load(name):
    """The validated document, or an empty one when the file does not exist."""
    path = os.path.join(home(), name)
    if not os.path.exists(path):
        return {"schema_version": SCHEMA_VERSION, "records": []}
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError) as e:
        raise StoreError(f"cannot read {path}: {e}")
    validate(name, doc)
    return doc


def _write(name, doc):
    validate(name, doc)
    # mkstemp creates the file readable by its owner only, and it stays that way.
    fd, tmp = tempfile.mkstemp(dir=home(), prefix=name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, os.path.join(home(), name))
    except BaseException:
        os.unlink(tmp)
        raise


@contextlib.contextmanager
def editing(name):
    """Yield the document and save it on success. One writer at a time."""
    try:
        os.makedirs(home(), mode=0o700, exist_ok=True)
        with open(os.path.join(home(), ".analytics.lock"), "w") as lock:
            if fcntl:
                fcntl.flock(lock, fcntl.LOCK_EX)
            doc = load(name)
            yield doc
            _write(name, doc)
    except OSError as e:
        raise StoreError(f"cannot write {name}: {e}")


def find(doc, ident):
    for record in doc["records"]:
        if record["id"] == ident:
            return record
    raise StoreError(f"no record with id {ident}")


def needs_conversion():
    """Old YAML logs that hold records. Their contents are never guessed at."""
    found = []
    for name in LEGACY:
        try:
            with open(os.path.join(home(), name), encoding="utf-8") as fh:
                lines = [line.strip() for line in fh]
        except FileNotFoundError:
            continue
        except (OSError, ValueError) as e:
            raise StoreError(f"cannot read {name}: {e}")
        if any(line and not line.startswith("#") for line in lines):
            found.append(name)
    return found
