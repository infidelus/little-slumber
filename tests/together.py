"""
Run all the tests, several at a time.

    python3 -m tests

This does the same as `python3 -m unittest`, but it shares them out between the
processors, one class at a time, so it finishes sooner. It fails if any of them
fails, or if any of them never gave an answer.

This isn't in __main__.py because the other processes couldn't find it there.
"""
import io
import multiprocessing
import os
import sys
import time
import unittest
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def every_test(suite):
    for one in suite:
        if isinstance(one, unittest.TestSuite):
            yield from every_test(one)
        else:
            yield one


def by_class():
    """Which tests there are, as {(module, class): [names]}."""
    found = {}
    for test in every_test(unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))):
        name = test.id()
        if type(test).__module__.startswith("unittest"):         # a file that wouldn't even load turns up as a test of its own
            raise SystemExit(f"{name} could not be loaded.\n{getattr(test, '_exception', '')}")
        module, kind, method = name.rsplit(".", 2)
        found.setdefault((module, kind), []).append(method)
    return found


def run(module, kind, methods):
    """Run one class, in whichever process this is. Gives back what happened to it."""
    began, said = time.monotonic(), io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromNames([f"{module}.{kind}.{method}" for method in methods])
    ready = suite.countTestCases()
    result = unittest.TextTestRunner(stream=said, verbosity=0).run(suite)
    return dict(well=result.wasSuccessful() and ready == len(methods), said=said.getvalue(), took=time.monotonic() - began, skipped=len(result.skipped))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")             # a window that can't print a curly quote shouldn't stop the tests
    began, classes, failed, took, skipped = time.monotonic(), by_class(), [], {}, 0
    total, many = sum(map(len, classes.values())), os.cpu_count() or 1
    print(f"{total} tests in {len(classes)} classes, {many} at a time", flush=True)
    # Windows can only start a new process from nothing, so it is done that way everywhere. If it goes wrong, it goes wrong here too.
    with ProcessPoolExecutor(many, mp_context=multiprocessing.get_context("spawn")) as pool:
        # The big ones go first, so that nobody is left waiting for one of them at the end.
        jobs = {pool.submit(run, *key, methods): key for key, methods in sorted(classes.items(), key=lambda item: -len(item[1]))}
        for job in as_completed(jobs):
            key = jobs[job]
            try:
                got = job.result()
            except Exception as problem:                         # the process itself fell over
                got = dict(well=False, said=f"{type(problem).__name__}: {problem}\n", took=0, skipped=0)
            took[key], skipped = got["took"], skipped + got["skipped"]
            if not got["well"]:
                failed.append(key[1])
                print(f"\n{'=' * 70}\n{key[1]}\n{got['said']}", flush=True)
    print("The slowest were " + ", ".join(f"{kind} ({seconds:.0f}s)" for (_, kind), seconds in sorted(took.items(), key=lambda item: -item[1])[:8]))
    print(f"{total} tests in {time.monotonic() - began:.0f} seconds{f', and {skipped} skipped' if skipped else ''}")
    print(f"FAILED: {', '.join(sorted(failed))}" if failed else "OK")
    return bool(failed)
