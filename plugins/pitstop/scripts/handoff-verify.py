#!/usr/bin/env python3
"""handoff-verify - check that a handoff's identifiers exist and its drafts are on disk.

A handoff is relayed by the next session as though everything in it were
located. This refuses to let an invented path, an unknown SHA, or a draft that
was described but never saved pass as fact.

Checks, over backticked tokens in the handoff:
  path      `dir/file.ext`, `dir/file.ext:LINE` or `dir/file.ext:FROM-TO` must
            exist in the project, a git worktree, or the history of any ref;
            the line or range must lie inside the file.
  sha       7-40 hex chars containing a letter      must be a commit here.
  draft     a line saying drafted, unposted, unsent, not posted, not sent, or
            awaiting approval must name a file inside <handoff dir>/drafts/ on
            that line or the two after it. That file must be on disk there now
            and non-empty; a copy elsewhere or in git history does not count.
            The bare word "draft" is not a trigger, so draft PRs pass, and
            "none unsent" or "no unposted ..." reports an absence, not a claim.
  unlisted  every file directly in <handoff dir>/drafts/ (not hidden, not in
            done/) must be named in the handoff. Reported as line 0.
  done      a draft claim must not name a file in drafts/done/.

A failing path or SHA on a line containing "(unverified)" is reported as
ACKNOWLEDGED and does not fail: that is how an identifier from another repo is
carried honestly. The marker covers the whole line, and a missing or empty
draft file is never acknowledgeable.

Usage:  handoff-verify.py [--root DIR] [--session ID] [HANDOFF]   (default: .remember/remember.md)
                --root sets the project root outside git; pass the root: --where printed
                --session ID also requires the file to carry "Session: ID" and a "Folder:" line, so
                a handoff that lost either stamp fails here instead of becoming invisible to --list
                and --prune
        handoff-verify.py --where [--config FILE]
                prints root, config, handoff, drafts and journal, one
                "key: value" line each, resolved from the working directory
        handoff-verify.py --claim [--session ID] [--config FILE]
                reserves this session's handoff file and prints session, folder, existing, earlier,
                drift and write. folder is the git top level of the working directory (the main
                checkout or the worktree root), or the working directory itself outside git.
                earlier is this session's own newest handoff, at the handoff path or a sibling
                beside it, with its age. It is "none" when there is none, and drift is then "none"
                because nothing was measured.
                drift is "none", or the commits, ref moves and changed files (other than the
                handoff, journal and drafts) since this session's own earlier handoff was written;
                park re-derives its claims from git when it is not "none". "refs moved" means git
                rewrote its ref storage after the handoff: a ref created, moved or deleted by a
                merge, switch, reset, push, fetch, pull, branch, tag or stash command, even onto
                commits older than the handoff, in any worktree of the repo (a handoff can say
                what each one has checked out), or a linked worktree added or moved, or removed
                while another remains. A new commit prints it too: "1 commit, refs moved".
                Limits: a commit made in the handoff's own second is not counted as a commit,
                though one made after the handoff still shows as refs moved. Some writes print
                "refs moved" with no ref moved: git gc (on the reftable backend, when the stack
                holds reflog records, even if core.logAllRefUpdates is now off, or more than one
                table), git pack-refs and the pack-refs task of git maintenance (on reftable, when
                the stack holds more than one table), git reflog expire, a switch or checkout of
                the branch already checked out, git reset with no target, an update-ref to the
                value the ref has, git bisect start then reset, git remote set-head --auto that
                changes nothing, a fetch that creates refs/remotes/<name>/HEAD, a fetch when
                remote.<name>.followRemoteHEAD is "always", git worktree repair when
                worktree.useRelativePaths is true (seen through git 2.55; the 2.56 runner in CI
                shows none), a maintenance prefetch that writes
                refs/prefetch (the first in a repo, and on the reftable backend a later one that
                adds a ref there), and, on reftable, an up-to-date pull or merge whenever
                ORIG_HEAD is absent or differs from HEAD. Not seen: removing the last linked
                worktree; on the files backend with core.logAllRefUpdates off, a loose
                remote-tracking ref that is deleted, as by fetch --prune; and a ref changed
                through a symlinked ref directory when no reflog records it. An unreadable ref
                directory is neither searched nor dated. Not seen either, inside a
                submodule or an untracked nested repository: an edit to a file that already exists,
                a new file in one of its subdirectories, and a commit. Git reports each repository
                as one entry, dated by its top directory; it is a project of its own. For the same
                reason a submodule pointer staged in the parent is not seen, and nor is a rename
                that changes only letter case on a case-insensitive disk, because the old name
                still finds the file.
                Park's own writes are skipped, whoever makes them: edits to journal.md and to files
                in drafts/ beside the handoff, any session's stamped handoff there, and one that
                --prune moved away, until that move is staged. So with handoff_path:
                docs/remember.md, edits to a tracked docs/journal.md are not counted, and nor is a
                stamped handoff deleted by hand.
                Deleting a tracked journal, or a tracked drafts/ directory whole, still counts;
                deleting one git does not track is not seen.
                A deletion, or the path a rename left, is dated by the mtime of its closest
                surviving directory, so any later entry added, removed or replaced there counts an
                earlier deletion or rename again: a git-ignored .DS_Store or __pycache__, a later
                real deletion, another session's handoff, --prune, or park creating its journal or
                saving it with a tool that writes a new file and renames it over the old one, as
                Claude Code's Write and Edit do. Saving the handoff that way does not count, because
                in its own directory a deletion must be more than a second newer than the handoff;
                one made within that second is missed.
                park writes the handoff to "write:", which already holds a "Session: <id>" and
                "Folder: <folder>" stub. "write:" is the handoff path unless another session (or
                an unstamped file) owns it, then a sibling named for this session. The reservation
                is created exclusively, so two sessions cannot be given the same path.
                --session passes back the "session:" value an earlier claim printed, for a
                session that has no id in its environment
        handoff-verify.py --list [--scope session|project|everything] [--session ID] [--config FILE]
                one line per handoff: "path | session <id or none> | <N> min", and lines starting
                "note: " that say what was or was not found.
                session (the default): this session's own newest handoff; else the newest one whose
                "Folder:" is this folder, after a note saying so; else a note naming --scope project.
                A handoff with no Folder line matches only by its own session id.
                project: every handoff in the handoff directory.
                everything: every handoff under each root in the config's "## Project roots" section,
                each line ending "| root <root>". In a handoff directory several roots share, a
                file is listed once, under the listed root its Folder line names, and left out
                when it names none. Without that section, a note, then project.
        handoff-verify.py --prune [--days N] [--config FILE]
                moves handoffs older than N days (default 30) into pruned/ beside them and
                prints "pruned: <path> -> <new path>" for each. Nothing is deleted, and pruned/
                is never read or cleaned. Only the handoff file and its stamped remember-*.md
                siblings move; never drafts, the journal, a symlink, or a remember-*.md file
                with no Session line
Exit:   0 = clean, 1 = findings, 2 = cannot read the handoff or could not verify
Used by /pitstop:park (after writing the handoff) and /pitstop:sitrep (before
repeating it).
"""
import glob, os, re, subprocess, sys, time

TOKEN = re.compile(r"`([^`\n]+)`")
# ponytail: a path must contain "/" and end in an extension with a letter.
# Bare filenames, directories and branch names are not checked; widen this
# only with a test proving domains and versions still pass.
PATH = re.compile(r"^(~?/?[\w.@+-]+(?:/[\w.@+-]+)+\.[A-Za-z][A-Za-z0-9]{0,7})(?::(\d+)(?:-(\d+))?)?$")
SHA = re.compile(r"^[0-9a-f]{7,40}$")
DRAFT = re.compile(r"\b(drafted|unposted|unsent|not (?:yet )?(?:posted|sent)|awaiting\b.{0,20}\bapproval)\b", re.I)
# "none unsent" or "no unposted replies" reports an absence; it is not a claim that a draft exists.
ANCHOR = re.compile(r":\d+(?:-\d+)?$")
NO_DRAFTS = re.compile(r"\b(?:none|no)\s+(?:\w+\s+)?(?:drafted|unposted|unsent)\b", re.I)
ACK = "(unverified)"
DEFAULT_HANDOFF = ".remember/remember.md"
STAMP = re.compile(r"^Session:[ \t]*(\S+)[ \t]*$", re.M)
FOLDER = re.compile(r"^Folder:[ \t]*(\S.*?)[ \t]*$", re.M)
ROOTS_SECTION = "Project roots"
SCOPES = ("session", "project", "everything")
# The desktop app and the CLI both set the first; only the desktop app sets the second.
SESSION_VARS = ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_HOST_SESSION_ID")
PRUNE_DAYS = 30
# Seconds a save by rename may take to update the handoff's directory after the handoff itself.
SAVE_GAP = 1
MODES = {"--where": {"--config"}, "--list": {"--config", "--scope", "--session"},
         "--claim": {"--config", "--session"}, "--prune": {"--config", "--days"}}
# A hung git (stale lock, slow network filesystem) must end as exit 2 through run(),
# not block park or sitrep forever.
GIT_TIMEOUT = 60


def read_header(path):
    """The integrations file's header as a dict. {} if the file is absent; None if it does not parse."""
    try:
        with open(path, newline="", errors="replace") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {}
    except OSError:
        return None
    # newline="" keeps any \r; every comparison below strips it, so CRLF files parse too.
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return None
    header = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return header
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        if not sep or not key.strip():
            return None
        header[key.strip()] = value.strip()
    return None


def read_section(path, name):
    """The non-blank lines under the integrations file's "## <name>" heading, up to the next "## ".
    None if the file or the section is absent, which pitstop treats as skip."""
    try:
        with open(path, errors="replace") as fh:
            lines = fh.read().split("\n")
    except (OSError, TypeError):
        return None
    body = None
    for line in lines:
        line = line.rstrip("\r")
        if line.startswith("## "):
            if body is not None:
                break
            if line[3:].strip() == name:
                body = []
        elif body is not None and line.strip():
            body.append(line.strip())
    return body


def git(root, *args, raw=False):
    try:
        r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True,
                           timeout=GIT_TIMEOUT)
    except FileNotFoundError:
        return 127, ""  # git is optional; without it every repo check is skipped
    return r.returncode, r.stdout if raw else r.stdout.strip()


def find_path(rel, root, worktrees, is_git):
    """Return ("file", full path), ("history", commit that contains it), or None."""
    if rel.startswith(("~", "/")):
        full = os.path.expanduser(rel)
        return ("file", full) if os.path.exists(full) else None
    for base in [root] + worktrees:
        full = os.path.join(base, rel)
        if os.path.exists(full):
            return ("file", full)
    if is_git:
        # The newest commit that added, modified, or renamed-in the path still contains it,
        # unlike a plain rev-list, which can return the commit that deleted it.
        rc, out = git(root, "log", "--all", "-1", "--format=%H", "--diff-filter=AMR", "--", rel)
        if rc == 0 and out:
            return ("history", out)
    return None


def line_count(found, rel, root):
    """Lines in the file on disk, or in the blob at the commit that holds it. None if unknowable."""
    kind, value = found
    if kind == "file":
        try:
            with open(value, "rb") as fh:
                return len(fh.read().splitlines())
        except OSError:
            return None
    try:
        r = subprocess.run(["git", "-C", root, "show", f"{value}:{rel}"], capture_output=True,
                           timeout=GIT_TIMEOUT)
    except FileNotFoundError:
        return None
    return len(r.stdout.splitlines()) if r.returncode == 0 else None


def where(cwd, config):
    """The five locations every pitstop skill uses, as (key, value) pairs in fixed order."""
    rc, top = git(cwd, "rev-parse", "--show-toplevel")
    root = top if rc == 0 else os.path.abspath(cwd)
    header = read_header(config) if config else {}
    if header is None:
        shown, header = f"invalid {config}", {}
    elif not config or not os.path.exists(config):
        shown = "none"
    else:
        shown = config
    handoff = os.path.normpath(os.path.join(root, header.get("handoff_path") or DEFAULT_HANDOFF))
    hdir = os.path.dirname(handoff)
    return [("root", root), ("config", shown), ("handoff", handoff),
            ("drafts", os.path.join(hdir, "drafts")), ("journal", os.path.join(hdir, "journal.md"))]


def env_session():
    """This session's id from the environment, or None."""
    return next((os.environ[v] for v in SESSION_VARS if os.environ.get(v)), None)


def session_id():
    """This session's id from the environment. Without one, a fresh token: it never matches an
    existing stamp, so park writes a sibling rather than replacing anything."""
    return env_session() or "anon-" + os.urandom(4).hex()


def stamp(path, pattern):
    """The value of the file's first line matching pattern, or None if it has none or cannot be read."""
    try:
        with open(path, errors="replace") as fh:
            m = pattern.search(fh.read())
    except OSError:
        return None
    return m.group(1) if m else None


def handoff_owner(path):
    """The id in the file's Session line, or None if it has none or cannot be read."""
    return stamp(path, STAMP)


def age_minutes(path):
    return int((time.time() - os.path.getmtime(path)) // 60)


def reserve(path, me, folder):
    """Create path stamped for me unless it exists. Returns (owner state, True if created).
    Exclusive creation is what makes two simultaneous claims land on different files."""
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        owner = handoff_owner(path)
        age = f"{age_minutes(path)} min"
        if owner == me:
            return f"own ({age})", False
        return (f"other {owner} ({age})" if owner else f"unstamped ({age})"), False
    with os.fdopen(fd, "w") as fh:
        fh.write(f"# Handoff\nSession: {me}\nFolder: {folder}\n")
    return "none", True


def identity(path):
    """The file a path names, as (device, inode), or None if nothing is there. Two spellings of one
    file match: through a symlinked directory, or in another case on a case-insensitive disk."""
    try:
        st = os.lstat(path)
    except OSError:
        return None
    return st.st_dev, st.st_ino


def changed_after(path, handoff):
    """Whether path changed after the handoff was written, by its own mtime; for a symlink, the
    link's and not its target's. A deleted path has none, so it takes that of the closest directory
    still on disk, which the deletion updated: a file removed before the handoff is not drift after
    it. In the handoff's own directory, saving the handoff by rename updates that mtime too, so
    there it has to be later by more than SAVE_GAP. What else re-dates a directory is listed under
    the --claim limits at the top of this file."""
    written = os.path.getmtime(handoff)
    if os.path.lexists(path):
        return os.lstat(path).st_mtime > written
    while not os.path.lexists(path):
        path = os.path.dirname(path)
    beside = identity(path) == identity(os.path.dirname(handoff))
    return os.lstat(path).st_mtime > written + (SAVE_GAP if beside else 0)


REMOTE_REF_DIR = os.path.join("refs", "remotes")
PREFETCH_DIRS = (os.path.join("refs", "prefetch"), os.path.join("logs", "refs", "prefetch"))


def ref_storage(common):
    """What git writes when a ref is created, moved or deleted: every file under HEAD, packed-refs,
    refs/, logs/ and reftable/, for the main worktree and each linked one. On the files backend a
    deleted ref leaves no file behind, so the directories under refs/ and logs/ are included, and
    so is .git/worktrees/ itself, which a removed worktree changes, and each linked worktree's
    gitdir file, which a move rewrites. Directories below refs/remotes are not: under
    remote.<name>.followRemoteHEAD ("create" by default) a fetch can lock <name>/HEAD there,
    re-dating the directory without moving a ref; a remote-tracking ref deleted there is still
    dated by its reflog's directory. refs/remotes itself is dated, so a removed remote shows.
    refs/prefetch, which background maintenance fills, is skipped."""
    yield os.path.join(common, "worktrees")
    for gitdir in [common] + glob.glob(os.path.join(glob.escape(common), "worktrees", "*")):
        yield os.path.join(gitdir, "gitdir")
        for name in ("HEAD", "packed-refs", "refs", "logs", "reftable"):
            root = os.path.join(gitdir, name)
            if not os.path.isdir(root):
                yield root
                continue
            for d, dirs, files in os.walk(root):
                rel = os.path.relpath(d, common)
                dirs[:] = [n for n in dirs if os.path.join(rel, n) not in PREFETCH_DIRS]
                if name != "reftable" and not rel.startswith(REMOTE_REF_DIR + os.sep):
                    yield d
                yield from (os.path.join(d, n) for n in files)


def refs_moved_after(top, written):
    """Whether git wrote its ref storage after `written`, by the mtimes ref_storage() lists. That
    catches a ref moved onto a commit older than the handoff, which the commit count cannot see,
    whichever ref backend the repo uses and whether or not it keeps reflogs. It is not a proof that
    a ref points elsewhere: the --claim limits at the top of this file list writes that move none."""
    rc, common = git(top, "rev-parse", "--git-common-dir")
    if rc != 0:
        return False
    for path in ref_storage(os.path.join(top, common)):
        try:
            if os.lstat(path).st_mtime > written:
                return True
        except OSError:
            continue  # absent, or removed by git while this ran
    return False


def own_handoff(cwd, config, me):
    """This session's newest handoff, at the configured path or in a sibling beside it, or None."""
    own = [p for p in handoff_files(cwd, config) if handoff_owner(p) == me]
    return max(own, key=os.path.getmtime, default=None)


def drift(handoff, others, places):
    """How far the project has moved since this session's own handoff was written: commits on any
    branch, refs moved, and files whose mtime is newer. A park that restates its earlier claims
    from older context must re-derive them when this is not "none". Pass only an own handoff:
    a foreign one is never measured, so nothing is inherited from it. The handoff, the
    journal and drafts at `places` are skipped, because park writes them itself, and so are
    `others`, every session's stamped handoffs, and a stamped handoff that --prune moved away."""
    written = os.path.getmtime(handoff)
    hdir = os.path.dirname(handoff)
    rc, top = git(hdir, "rev-parse", "--show-toplevel")
    if rc != 0:
        return "unknown (not a git project, so nothing to compare the handoff with)"
    # Commit times are whole seconds, so a commit in the handoff's own second is taken to precede
    # it. --since includes the second it names, hence the next one.
    since = time.strftime("%Y-%m-%d %H:%M:%S %z", time.localtime(int(written) + 1))
    rc, out = git(top, "rev-list", "--all", "--count", f"--since={since}")
    commits = int(out) if rc == 0 and out.isdigit() else 0
    own, drafts_dir = {identity(p) for p in (places["journal"], *others)} - {None}, identity(places["drafts"])

    def pruned(rel):
        """Whether rel is a stamped handoff gone from the handoff's directory. The stamp is looked
        for in git's index, which --prune leaves alone when it moves the file."""
        full = os.path.join(top, rel)
        name = os.path.basename(rel)
        if name != os.path.basename(places["handoff"]) and not re.fullmatch(r"remember-.*\.md", name):
            return False
        if os.path.lexists(full) or identity(os.path.dirname(full)) != identity(hdir):
            return False
        return git(top, "grep", "--cached", "-q", "-E", "^Session:[[:blank:]]*[^[:space:]]+[[:space:]]*$",
                   "--", f":(literal){rel}")[0] == 0

    def written_by_park(rel):
        if identity(os.path.join(top, rel)) in own or pruned(rel):
            return True
        parents = rel.split("/")[:-1]
        return drafts_dir is not None and any(
            identity(os.path.join(top, *parents[:k])) == drafts_dir for k in range(1, len(parents) + 1))

    rc, out = git(top, "status", "--porcelain", "-z", "--untracked-files=all", raw=True)  # " M x" starts with a space
    files, entries, i = 0, out.split("\0"), 0
    while rc == 0 and i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        paths = [entry[3:]]
        if "R" in entry[:2] or "C" in entry[:2]:
            # The next field is the path it came from. A rename keeps the file's mtime, so the
            # directory it left is what dates the move. A copy's source has an entry of its own.
            if "R" in entry[:2]:
                paths.append(entries[i])
            i += 1
        if any(not written_by_park(p) and changed_after(os.path.join(top, p), handoff) for p in paths):
            files += 1
    moved = refs_moved_after(top, written)
    if not commits and not moved and not files:
        return "none"
    parts = []
    if commits:
        parts.append(f"{commits} commit{'s' if commits != 1 else ''}")
    if moved:
        parts.append("refs moved")
    if files:
        parts.append(f"{files} file{'s' if files != 1 else ''} changed")
    return f"{', '.join(parts)} since the handoff was written ({age_minutes(handoff)} min ago)"


def claim_handoff(cwd, config, session=None):
    """session, folder, existing, earlier, drift and write for a park that is about to write a
    handoff. `existing` is what the configured handoff path held before the claim; `earlier` is the
    own handoff drift is measured from; `write` is a file now reserved."""
    places = dict(where(cwd, config))
    handoff = places["handoff"]
    me = session or session_id()
    os.makedirs(os.path.dirname(handoff), exist_ok=True)
    # Both are read before reserve(), which can create a file of this session's own.
    mine = own_handoff(cwd, config, me)
    earlier = f"{mine} ({age_minutes(mine)} min)" if mine else "none"
    stamped = [p for p in handoff_files(cwd, config) if handoff_owner(p)]
    moved = drift(mine, stamped, places) if mine else "none"
    folder = places["root"]
    existing, created = reserve(handoff, me, folder)
    target = handoff
    if not created and not existing.startswith("own"):
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", me)
        n = 1
        while True:
            target = os.path.join(os.path.dirname(handoff), f"remember-{safe}" + (f"-{n}" if n > 1 else "") + ".md")
            state, created = reserve(target, me, folder)
            if created or state.startswith("own"):
                break
            n += 1
    return [("session", me), ("folder", folder), ("existing", existing), ("earlier", earlier),
            ("drift", moved), ("write", target)]


def handoff_files(cwd, config):
    """The configured handoff file, if present, and its remember-*.md siblings in the same
    directory. A sibling counts only if it carries a Session stamp, because park is what writes
    those; a file someone else named remember-notes.md is not a handoff and is never touched."""
    handoff = dict(where(cwd, config))["handoff"]
    found = [handoff] if os.path.isfile(handoff) else []
    siblings = glob.glob(os.path.join(glob.escape(os.path.dirname(handoff)), "remember-*.md"))
    return found + sorted(p for p in siblings if handoff_owner(p))


def handoffs_of(paths):
    return [(p, handoff_owner(p) or "none", age_minutes(p)) for p in paths]


def handoffs(cwd, config):
    return handoffs_of(handoff_files(cwd, config))


def row(path, owner, age):
    return f"{path} | session {owner} | {age} min"


def session_listing(cwd, config, me):
    """This session's newest handoff; else the newest one parked from this folder; else a note.
    A handoff with no Folder line is never taken for this folder's: only its own session finds it."""
    files = handoff_files(cwd, config)
    newest = lambda paths: max(paths, key=os.path.getmtime)
    own = [p for p in files if me and handoff_owner(p) == me]
    if own:
        return [row(*h) for h in handoffs_of([newest(own)])]
    folder = dict(where(cwd, config))["root"]
    here = os.path.realpath(folder)
    same = [p for p in files if stamp(p, FOLDER) and os.path.realpath(stamp(p, FOLDER)) == here]
    if same:
        return [f"note: no handoff from this session; showing the newest parked from {folder}"] + \
            [row(*h) for h in handoffs_of([newest(same)])]
    n = len(files)
    return [f"note: no handoff from this session or parked from {folder}; "
            f"--scope project lists {n} handoff{'s' if n != 1 else ''} in the project"]


def everything_listing(cwd, config):
    """Every handoff under each root the config lists, labelled by root. A missing or empty section
    is skipped, as every optional pitstop section is, so this falls back to project scope."""
    roots = read_section(config, ROOTS_SECTION) if config else None
    if not roots:
        return [f"note: no roots in a \"## {ROOTS_SECTION}\" section of the config; showing --scope project"] + \
            [row(*h) for h in handoffs(cwd, config)]
    out, valid = [], []
    for entry in roots:
        root = os.path.expanduser(entry[2:].strip() if entry.startswith("- ") else entry)
        if not os.path.isabs(root):
            out.append(f"note: {root}: not an absolute path, skipped")
        elif not os.path.isdir(root):
            out.append(f"note: {root}: not found, skipped")
        else:
            valid.append(root)
    # An absolute handoff_path gives every root the same directory. There a file's Folder line
    # names the root it belongs to: each file is listed once, under its own root, and files parked
    # from projects that are not listed are left out. A file in a directory only one root uses, or
    # with no Folder line, belongs to the root it was found under, even if its project has moved.
    places = {r: dict(where(r, config)) for r in valid}
    tops = {os.path.realpath(p["root"]): r for r, p in places.items()}
    dirs = [os.path.realpath(os.path.dirname(p["handoff"])) for p in places.values()]
    rows, seen, hit = [], set(), set()
    for root in valid:
        for h in handoffs(root, config):
            real = os.path.realpath(h[0])
            if real in seen:
                continue
            seen.add(real)
            folder = stamp(h[0], FOLDER)
            shared = dirs.count(os.path.dirname(real)) > 1
            owner = tops.get(os.path.realpath(folder)) if folder and shared else root
            if owner:
                hit.add(owner)
                rows.append(row(*h) + f" | root {owner}")
    out += [f"note: {r}: no handoffs" for r in valid if r not in hit]
    return out + rows


def prune(cwd, config, days):
    """Move handoff files not touched for `days` days into pruned/ beside them, never overwriting
    a name already there. Nothing is deleted, and pruned/ is never read or cleaned. Symlinks stay."""
    cutoff = time.time() - days * 86400
    moved = []
    for path in handoff_files(cwd, config):
        if os.path.islink(path) or not os.path.isfile(path) or os.path.getmtime(path) >= cutoff:
            continue
        old = int((time.time() - os.path.getmtime(path)) // 86400)
        pruned_dir = os.path.join(os.path.dirname(path), "pruned")
        os.makedirs(pruned_dir, exist_ok=True)
        stem, ext = os.path.splitext(os.path.basename(path))
        dest, n = os.path.join(pruned_dir, stem + ext), 1
        while os.path.lexists(dest):
            n += 1
            dest = os.path.join(pruned_dir, f"{stem}-{n}{ext}")
        os.rename(path, dest)
        moved.append((path, dest, old))
    return moved


def main(argv):
    args = argv[1:]
    if args[:1] and args[0] in MODES:
        flag, rest = args[0], args[1:]
        opts = {}
        ok = len(rest) % 2 == 0
        for i in range(0, len(rest) - 1, 2):
            if rest[i] not in MODES[flag] or rest[i] in opts:
                ok = False
            opts[rest[i]] = rest[i + 1]
        if ok and opts.get("--scope", "session") not in SCOPES:
            ok = False
        days = PRUNE_DAYS
        if ok and "--days" in opts:
            if opts["--days"].isdigit() and int(opts["--days"]) >= 1:
                days = int(opts["--days"])
            else:
                ok = False
        if not ok:
            shown = " ".join(f"[{o} {o[2:].upper()}]" for o in sorted(MODES[flag]))
            print(f"usage: handoff-verify.py {flag} {shown}", file=sys.stderr)
            return 2
        config = opts.get("--config")
        if flag == "--list":
            scope, cwd = opts.get("--scope", "session"), os.getcwd()
            if scope == "session":
                lines = session_listing(cwd, config, opts.get("--session") or env_session())
            elif scope == "everything":
                lines = everything_listing(cwd, config)
            else:
                lines = [row(*h) for h in handoffs(cwd, config)]
            for line in lines:
                print(line)
        elif flag == "--prune":
            for path, dest, old in prune(os.getcwd(), config, days):
                print(f"pruned: {path} -> {dest} ({old} days old)")
        elif flag == "--claim":
            for key, value in claim_handoff(os.getcwd(), config, opts.get("--session")):
                print(f"{key}: {value}")
        else:
            for key, value in where(os.getcwd(), config):
                print(f"{key}: {value}")
        return 0
    root_arg = session_arg = None
    while args[:1] in (["--root"], ["--session"]):
        if len(args) < 2:
            print("usage: handoff-verify.py [--root DIR] [--session ID] [HANDOFF]", file=sys.stderr)
            return 2
        if args[0] == "--root":
            root_arg = os.path.abspath(args[1])
        else:
            session_arg = args[1]
        args = args[2:]
    handoff = os.path.abspath(args[0] if args else DEFAULT_HANDOFF)
    try:
        with open(handoff, errors="replace") as fh:
            lines = fh.read().splitlines()
    except OSError as exc:
        print(f"handoff-verify: cannot read {handoff}: {exc.strerror}", file=sys.stderr)
        return 2

    hdir = os.path.dirname(handoff)
    drafts_dir = os.path.join(hdir, "drafts")
    rc, top = git(hdir, "rev-parse", "--show-toplevel")
    is_git = rc == 0
    # Outside git the caller passes the root --where printed; the old guess assumed a
    # handoff exactly one directory below the project root.
    root = top if is_git else (root_arg or os.path.dirname(hdir))
    if not is_git and not root_arg:
        print(f"note: no --root given, assuming project root {root}", file=sys.stderr)
    worktrees = []
    if is_git:
        _, out = git(root, "worktree", "list", "--porcelain")
        worktrees = [l[9:] for l in out.splitlines() if l.startswith("worktree ") and l[9:] != root]

    findings, acknowledged, checked = [], [], 0
    drafts_real = os.path.realpath(drafts_dir) + os.sep
    done_real = os.path.realpath(os.path.join(drafts_dir, "done")) + os.sep
    named_drafts = set()

    def draft_file(rel):
        """The on-disk location if rel names a file inside the handoff's drafts dir, else None."""
        full = os.path.realpath(os.path.expanduser(rel) if rel.startswith(("~", "/"))
                                else os.path.join(root, rel))
        return full if full.startswith(drafts_real) else None

    def draft_ref(tok):
        """The draft file a backticked token names, judged before the strict path pattern
        so that spaces, parentheses, or a line anchor in a draft path still count."""
        loose = ANCHOR.sub("", tok)
        if "/" not in loose or "://" in loose:
            return None, loose
        return draft_file(loose), loose

    def drafts_named(text):
        return [d for d in (draft_ref(t)[0] for t in TOKEN.findall(text)) if d]

    def is_claim(text):
        # Remove "none unsent" style absences first, so they neither count as a claim
        # nor hide a real claim later on the same line.
        return DRAFT.search(NO_DRAFTS.sub("", text))

    def report(n, kind, detail):
        if ACK in lines[n]:
            acknowledged.append(f"ACKNOWLEDGED line {n + 1}: {kind} {detail}")
        else:
            findings.append(f"{kind} line {n + 1}: {detail}")

    for n, line in enumerate(lines):
        for tok in TOKEN.findall(line):
            draft, loose = draft_ref(tok)
            if draft:
                checked += 1
                named_drafts.add(draft)
                # A draft must be on disk now, in the drafts dir. Another worktree or a
                # ref's history does not count, and neither finding is acknowledgeable:
                # a named draft that is not there is lost text.
                if not os.path.isfile(draft):
                    findings.append(f"MISSING-DRAFT line {n + 1}: {loose}")
                elif os.path.getsize(draft) == 0:
                    findings.append(f"EMPTY-DRAFT line {n + 1}: {loose}")
                continue
            m = PATH.match(tok)
            if m and "://" not in tok:
                checked += 1
                rel, start, end = m.group(1), m.group(2), m.group(3)
                found = find_path(rel, root, worktrees, is_git)
                if found is None:
                    report(n, "MISSING-PATH", rel)
                elif start:
                    count = line_count(found, rel, root)
                    first, last = int(start), int(end or start)
                    if count is not None and not 1 <= first <= last <= count:
                        anchor = start + (f"-{end}" if end else "")
                        report(n, "LINE-OUT-OF-RANGE", f"{rel}:{anchor} (file has {count} lines)")
            elif SHA.match(tok) and is_git:
                found = git(root, "cat-file", "-e", tok + "^{commit}")[0] == 0
                if re.search(r"[a-f]", tok):
                    checked += 1
                    if not found:
                        report(n, "MISSING-SHA", f"{tok} is not a commit in this repo")

        claim = is_claim(line)
        if claim:
            checked += 1
            # Prefer the claim's own line, so a done/ file mentioned on the next line does not
            # count against a live claim. Look ahead at most two lines, and stop at a line that
            # is a claim of its own, so one saved file cannot cover two drafts.
            window = [line]
            for nxt in lines[n + 1:n + 3]:
                if is_claim(nxt):
                    break
                window.append(nxt)
            named = drafts_named(line) or drafts_named(" ".join(window))
            said = claim.group(0)
            if not named:
                findings.append(f"DRAFT-WITHOUT-FILE line {n + 1}: says \"{said}\" "
                                f"but names no file under {os.path.relpath(drafts_dir, root)}/")
            elif any(d.startswith(done_real) for d in named):
                findings.append(f"DONE-DRAFT-CLAIMED line {n + 1}: says \"{said}\" "
                                f"but names a file in {os.path.relpath(drafts_dir, root)}/done/")

    if session_arg:
        owner = handoff_owner(handoff)
        if owner != session_arg:
            found = f"Session: {owner}" if owner else "no Session line"
            # Never acknowledgeable: an unstamped or mis-stamped handoff is invisible to --list.
            findings.append(f"STAMP-MISMATCH line 0: expected Session: {session_arg}, found {found}")
        if not stamp(handoff, FOLDER):
            # Never acknowledgeable: without it, a session back under a new id cannot find this handoff.
            findings.append("FOLDER-MISSING line 0: no Folder line; copy the folder: value --claim printed")

    on_disk = sorted(f for f in os.listdir(drafts_dir)
                     if not f.startswith(".") and os.path.isfile(os.path.join(drafts_dir, f))) \
        if os.path.isdir(drafts_dir) else []
    for f in on_disk:
        full = os.path.join(drafts_dir, f)
        if os.path.realpath(full) not in named_drafts:
            # Never acknowledgeable: an unnamed draft is text the next session will not see.
            findings.append(f"UNLISTED-DRAFT line 0: {os.path.relpath(full, root)}")

    for msg in findings + acknowledged:
        print(msg)
    if not is_git:
        print("note: not a git repo, SHAs and ref history were not checked")
    print(f"handoff age: {int((time.time() - os.path.getmtime(handoff)) // 60)} min")
    print(f"drafts on disk: {len(on_disk)}" + (" (" + ", ".join(on_disk[:10]) + ")" if on_disk else ""))
    print(f"handoff-verify: {checked} checked, {len(findings)} failed, {len(acknowledged)} acknowledged")
    return 1 if findings else 0


def run(argv):
    """Exit 2 on anything unexpected, so a crash is never mistaken for findings (exit 1)."""
    try:
        return main(argv)
    except Exception as exc:  # noqa: BLE001 - every failure must surface as "could not verify"
        print(f"handoff-verify: could not verify: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(run(sys.argv))
