"""Run a shipped script as if today were another date: run_on.py DATE SCRIPT ARGS...

The scripts take the date from the system clock and offer no way to change it,
because a date the caller can set is a declaration the caller can back-date.
"""
import datetime, os, runpy, sys

sys.dont_write_bytecode = True
day, script = datetime.date.fromisoformat(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.argv = sys.argv[2:]
sys.path.insert(0, os.path.dirname(script))
import salience_store

assert callable(salience_store.today)
salience_store.today = lambda: day
runpy.run_path(script, run_name="__main__")
