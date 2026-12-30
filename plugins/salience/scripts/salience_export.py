"""Read LinkedIn's own analytics exports: the .xlsx and the post table .csv.

LinkedIn documents that the exports exist, not how they are laid out. So tables
are found by their header text, never by position, and a layout with no
recognisable header is an error rather than a guess.
"""
import csv, datetime, os, re, zipfile
from xml.etree import ElementTree

from salience_store import StoreError

HEADERS = {
    "impressions": "impressions", "members reached": "members_reached",
    "engagements": "engagements", "total engagements": "engagements",
    "reactions": "reactions", "comments": "comments", "reposts": "reposts",
    "saves": "saves", "sends": "sends", "sends on linkedin": "sends",
}
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def post_key(url):
    """The post's number when the link carries one, else the bare link."""
    match = re.search(r"(?:activity|ugcPost|share)[:-](\d+)", url)
    return match.group(1) if match else url.split("?")[0].split("#")[0].rstrip("/").lower()


def _column(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def _sheets(path):
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            strings = []
            if "xl/sharedStrings.xml" in names:
                for item in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).iter(MAIN + "si"):
                    strings.append("".join(t.text or "" for t in item.iter(MAIN + "t")))
            targets = {r.get("Id"): r.get("Target")
                       for r in ElementTree.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
            for sheet in ElementTree.fromstring(z.read("xl/workbook.xml")).iter(MAIN + "sheet"):
                target = targets[sheet.get(REL_ID)]
                part = target.lstrip("/") if target.startswith("/") else "xl/" + target
                yield [_row(row, strings) for row in ElementTree.fromstring(z.read(part)).iter(MAIN + "row")]
    except (zipfile.BadZipFile, KeyError, IndexError, ElementTree.ParseError) as e:
        raise StoreError(f"{os.path.basename(path)} is not a readable Excel workbook ({e})")


def _row(row, strings):
    cells = []
    for i, cell in enumerate(row.iter(MAIN + "c")):
        at = _column(cell.get("r")) if cell.get("r") else i
        value = cell.find(MAIN + "v")
        if cell.get("t") == "inlineStr":
            text = "".join(t.text or "" for t in cell.iter(MAIN + "t"))
        elif value is None:
            text = ""
        else:
            text = strings[int(value.text)] if cell.get("t") == "s" else value.text or ""
        cells += [""] * (at + 1 - len(cells))
        cells[at] = text.strip()
    return cells


def _csv_rows(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as fh:
            return [[c.strip() for c in row] for row in csv.reader(fh)]
    except (OSError, ValueError, csv.Error) as e:
        raise StoreError(f"cannot read {os.path.basename(path)}: {e}")


def _tables(header):
    """Tables in one header row. The workbook puts two side by side."""
    names = [" ".join(h.lower().split()) for h in header]
    links = [i for i, n in enumerate(names) if re.search(r"\b(url|link)\b", n)]
    for start, end in zip(links, links[1:] + [len(names)]):
        dates = [i for i in range(start, end) if re.search(r"\bdate\b", names[i])]
        metrics = {i: HEADERS[names[i]] for i in range(start, end) if names[i] in HEADERS}
        if dates and metrics:
            yield start, dates[0], metrics


def _date(text, day_first):
    if re.fullmatch(r"\d{5}(\.\d+)?", text):  # Excel stores a date as days since 1899-12-30
        return datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(text)))
    slashed = "%d/%m/%Y" if day_first else "%m/%d/%Y"
    for form in ("%Y-%m-%d", slashed, "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.datetime.strptime(text, form).date()
        except ValueError:
            pass
    raise StoreError(f"cannot read the date {text!r}; add --day-first if the export writes the day before the month")


def _count(text, name):
    clean = text.replace(",", "")
    if not re.fullmatch(r"\d+(\.0+)?", clean):
        raise StoreError(f"cannot read {name} value {text!r}")
    return int(float(clean))


def range_from_name(path):
    """The dates in a name such as Content_2026-03-01_2026-03-31_Name.xlsx."""
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", os.path.basename(path))
    return (dates[0], dates[1]) if len(dates) == 2 else (None, None)


def read_posts(path, day_first=False):
    """{key: {"url", "date", "metrics"}} for every post in the export."""
    if not os.path.isfile(path):
        raise StoreError(f"no file at {path}")
    grids = list(_sheets(path)) if path.lower().endswith((".xlsx", ".xlsm")) else [_csv_rows(path)]
    posts, seen = {}, []
    found = False
    for grid in grids:
        for at, row in enumerate(grid):
            tables = list(_tables(row))
            if tables:
                found = True
                for table in tables:
                    _collect(grid[at + 1:], table, day_first, posts)
                break
        seen += [c for row in grid[:3] for c in row if c][:8]
    if not found:
        raise StoreError("no table with a post link, a date and a known metric. First cells seen: "
                         + ", ".join(seen[:12]))
    return posts


# LinkedIn's page shows a dash for a number it does not have. Whether the CSV does the same is unconfirmed.
MISSING = ("", "-", "\u2013", "\u2014")


def _collect(rows, table, day_first, posts):
    link, date, metrics = table
    for row in rows:
        row = row + [""] * (max(date, *metrics) + 1 - len(row))
        if not row[link]:
            continue
        entry = posts.setdefault(post_key(row[link]), {
            "url": row[link], "date": _date(row[date], day_first), "metrics": {}})
        for at, name in metrics.items():
            if row[at] not in MISSING:
                entry["metrics"][name] = _count(row[at], name)
