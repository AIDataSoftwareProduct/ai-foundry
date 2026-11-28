"""OBS-002: every run ends in a terminal status and failures get written.

Offline: model calls are stubbed and each test uses its own temp DB.
Run from local-llm-harness/:  uv run python -m unittest discover tests -v
"""
import sqlite3
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from core import db, pipeline, tool_loop
from pipelines import build_code


class TempDB(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "t.sqlite"
        self._p = mock.patch.object(db, "DB_PATH", self.path)
        self._p.start()

    def tearDown(self):
        self._p.stop()
        self.tmp.cleanup()

    def q(self, sql):
        con = sqlite3.connect(self.path)
        try:
            return con.execute(sql).fetchall()
        finally:
            con.close()

    def statuses(self):
        return [r[0] for r in self.q("SELECT status FROM runs")]

    def patterns(self):
        cols = [r[1] for r in self.q("PRAGMA table_info(failures)")]
        return [r[0] for r in self.q("SELECT pattern FROM failures")], ("run_id" in cols)


class T1BuildCodeException(TempDB):
    def test_llm_raises_sets_error_and_logs_failure(self):
        with mock.patch("pipelines.build_code.llm.call", side_effect=RuntimeError("model down")):
            with self.assertRaises(RuntimeError):
                build_code.run("t", verbose=False)
        self.assertEqual(self.statuses(), ["error"])
        pats, has_run_id = self.patterns()
        self.assertIn("exception:RuntimeError", pats)
        self.assertTrue(has_run_id)


class T2BuildCodeGivesUp(TempDB):
    def test_failing_code_sets_failed_and_logs_attempts(self):
        with mock.patch("pipelines.build_code.llm.call", return_value=("raise SystemExit(1)", 1)):
            _, passed, n = build_code.run("t", max_attempts=2, verbose=False)
        self.assertFalse(passed)
        self.assertEqual(self.statuses(), ["failed"])
        pats, _ = self.patterns()
        self.assertEqual(pats.count("exec_error"), 2)
        self.assertEqual(pats.count("max_attempts"), 1)


class T3ToolLoopNetworkError(TempDB):
    def test_post_raises_sets_error(self):
        with mock.patch("core.tool_loop._post", side_effect=urllib.error.URLError("refused")):
            with self.assertRaises(urllib.error.URLError):
                tool_loop.run("g", verbose=False)
        self.assertEqual(self.statuses(), ["error"])
        self.assertIn("exception:URLError", self.patterns()[0])


class T4ToolLoopMaxSteps(TempDB):
    def test_max_steps_is_failed_not_ok(self):
        resp = {"choices": [{"message": {"tool_calls": [
            {"id": "1", "function": {"name": "list_dir", "arguments": "{}"}}]}}]}
        with mock.patch("core.tool_loop._post", return_value=resp), \
             mock.patch("core.tool_loop.tools.execute", return_value="x"):
            tool_loop.run("g", max_steps=2, verbose=False)
        self.assertEqual(self.statuses(), ["failed"])
        self.assertIn("max_steps", self.patterns()[0])


class T5PipelineInterrupted(TempDB):
    def test_keyboard_interrupt_sets_interrupted_and_reraises(self):
        def boom(ctx):
            raise KeyboardInterrupt
        p = {"name": "t", "steps": [{"py": boom, "out": "x"}]}
        with self.assertRaises(KeyboardInterrupt):
            pipeline.run(p, {"goal": "g"}, verbose=False)
        self.assertEqual(self.statuses(), ["interrupted"])


class T6BuildCodeHappyPath(TempDB):
    def test_ok_and_no_failures(self):
        with mock.patch("pipelines.build_code.llm.call", return_value=("print('ok')", 1)):
            _, passed, _ = build_code.run("t", verbose=False)
        self.assertTrue(passed)
        self.assertEqual(self.statuses(), ["ok"])
        self.assertEqual(self.patterns()[0], [])


if __name__ == "__main__":
    unittest.main()
