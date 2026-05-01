#!/usr/bin/env python3
"""Tests for focus-timer."""

import sys
import os
import datetime
import tempfile
import importlib.util
from pathlib import Path
from unittest.mock import patch

# Load the focus script as a module (it has no .py extension)
import importlib.machinery
_here = os.path.dirname(os.path.abspath(__file__))
_focus_path = os.path.join(_here, "focus")
_loader = importlib.machinery.SourceFileLoader("focus", _focus_path)
_spec = importlib.util.spec_from_loader("focus", _loader)
f_module = importlib.util.module_from_spec(_spec)
_loader.exec_module(f_module)

TESTS_PASSED = 0
TESTS_FAILED = 0


def test(name, condition, detail=""):
    global TESTS_PASSED, TESTS_FAILED
    if condition:
        print(f"  ✓ {name}")
        TESTS_PASSED += 1
    else:
        print(f"  ✗ {name}" + (f": {detail}" if detail else ""))
        TESTS_FAILED += 1


def with_tmp_log_dir(fn):
    """Run fn with LOG_DIR redirected to a temp directory."""
    with tempfile.TemporaryDirectory() as tmp:
        orig = f_module.LOG_DIR
        f_module.LOG_DIR = Path(tmp)
        try:
            fn(Path(tmp))
        finally:
            f_module.LOG_DIR = orig


# --- parse_log_line ---

def test_parse():
    print("\nparse_log_line")

    line = "14:32 25m — 25m done"
    result = f_module.parse_log_line(line)
    test("basic done session", result is not None)
    test("planned=25", result and result["planned"] == 25)
    test("actual=25", result and result["actual"] == 25)
    test("status=done", result and result["status"] == "done")
    test("no label", result and result["label"] is None)

    line2 = "09:00 50m [deep work] — 23m interrupted"
    r2 = f_module.parse_log_line(line2)
    test("labeled interrupted session", r2 is not None)
    test("label extracted", r2 and r2["label"] == "deep work")
    test("actual=23", r2 and r2["actual"] == 23)
    test("status=interrupted", r2 and r2["status"] == "interrupted")

    test("empty line returns None", f_module.parse_log_line("") is None)
    test("garbage returns None", f_module.parse_log_line("not a log line at all xyz") is None)


# --- write_session ---

def test_write():
    print("\nwrite_session")

    def run(tmp):
        f_module.write_session(25, 25, None, interrupted=False)
        log = f_module.log_path()
        test("log file created", log.exists())

        content = log.read_text()
        test("contains '25m'", "25m" in content)
        test("contains 'done'", "done" in content)

        f_module.write_session(30, 12, "design", interrupted=True)
        content2 = log.read_text()
        test("labeled session written", "[design]" in content2)
        test("interrupted noted", "interrupted" in content2)

    with_tmp_log_dir(run)


# --- log_path ---

def test_log_path():
    print("\nlog_path")

    def run(tmp):
        today = datetime.date.today()
        p = f_module.log_path()
        test("today's path contains date", str(today) in str(p))
        test("ends in .log", str(p).endswith(".log"))

        custom = datetime.date(2026, 1, 15)
        p2 = f_module.log_path(custom)
        test("custom date path", "2026-01-15" in str(p2))

    with_tmp_log_dir(run)


# --- format_time ---

def test_format_time():
    print("\nformat_time")
    test("0 seconds", f_module.format_time(0) == "00:00")
    test("90 seconds", f_module.format_time(90) == "01:30")
    test("3661 seconds", f_module.format_time(3661) == "61:01")
    test("59 seconds", f_module.format_time(59) == "00:59")


# --- argument validation ---

def test_args():
    print("\nargument validation (via main)")
    import io

    # minutes=0 should exit 1
    with patch("sys.argv", ["focus", "0"]):
        try:
            f_module.main()
            test("0 minutes exits with error", False, "did not exit")
        except SystemExit as e:
            test("0 minutes exits with error", e.code == 1)

    # minutes=481 should exit 1
    with patch("sys.argv", ["focus", "481"]):
        try:
            f_module.main()
            test("481 minutes exits with error", False, "did not exit")
        except SystemExit as e:
            test("481 minutes exits with error", e.code == 1)


# --- show_log (no crash when no files) ---

def test_show_log():
    print("\nshow_log")

    def run(tmp):
        import io
        with patch("sys.stdout", new_callable=io.StringIO) as mock_out:
            f_module.show_log(days=1)
            output = mock_out.getvalue()
        test("no-session message", "No sessions today" in output or "focus 25" in output)

        # Write a session and re-read
        f_module.write_session(25, 25, "test", interrupted=False)
        with patch("sys.stdout", new_callable=io.StringIO) as mock_out:
            f_module.show_log(days=1)
            output = mock_out.getvalue()
        test("session appears in log", "25m" in output or "test" in output)
        test("shows total time", "25m" in output)

    with_tmp_log_dir(run)


if __name__ == "__main__":
    print("=== focus-timer tests ===")
    test_parse()
    test_write()
    test_log_path()
    test_format_time()
    test_args()
    test_show_log()

    print(f"\n{TESTS_PASSED} passed, {TESTS_FAILED} failed")
    sys.exit(0 if TESTS_FAILED == 0 else 1)
