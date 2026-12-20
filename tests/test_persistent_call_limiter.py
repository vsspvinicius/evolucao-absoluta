"""Persistence and concurrency tests for runtime call quotas."""
import tempfile
import threading
import unittest
from pathlib import Path

from scripts.persistent_call_limiter import PersistentCallLimiter


class PersistentCallLimiterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "runtime.sqlite3"

    def tearDown(self):
        self.temp.cleanup()

    def test_committed_quota_survives_reconstruction(self):
        first = PersistentCallLimiter(self.path)
        token = first.reserve("adapter:send", 1)
        self.assertIsNotNone(token)
        self.assertTrue(first.commit(token))
        restarted = PersistentCallLimiter(self.path)
        self.assertIsNone(restarted.reserve("adapter:send", 1))
        self.assertEqual(restarted.snapshot("adapter:send"), {"committed": 1, "reserved": 0})

    def test_unresolved_reservation_remains_charged_after_restart(self):
        first = PersistentCallLimiter(self.path)
        token = first.reserve("adapter:send", 1)
        self.assertIsNotNone(token)
        restarted = PersistentCallLimiter(self.path)
        self.assertIsNone(restarted.reserve("adapter:send", 1))
        self.assertEqual(restarted.snapshot("adapter:send"), {"committed": 0, "reserved": 1})

    def test_safe_release_restores_capacity(self):
        limiter = PersistentCallLimiter(self.path)
        token = limiter.reserve("adapter:read", 1)
        self.assertTrue(limiter.release(token))
        self.assertIsNotNone(limiter.reserve("adapter:read", 1))

    def test_concurrent_reservations_never_exceed_limit(self):
        limiter = PersistentCallLimiter(self.path)
        barrier = threading.Barrier(8)
        tokens = []
        lock = threading.Lock()

        def worker():
            local = PersistentCallLimiter(self.path)
            barrier.wait()
            token = local.reserve("adapter:write", 3)
            with lock:
                tokens.append(token)

        threads = [threading.Thread(target=worker) for _ in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sum(token is not None for token in tokens), 3)
        self.assertEqual(limiter.snapshot("adapter:write")["reserved"], 3)

    def test_concurrent_processes_never_exceed_quota(self):
        import subprocess
        import sys
        code = (
            "import sys; from scripts.persistent_call_limiter import PersistentCallLimiter; "
            "t=PersistentCallLimiter(sys.argv[1]).reserve('adapter:multi', 2); "
            "print('YES' if t else 'NO')"
        )
        processes = [
            subprocess.Popen(
                [sys.executable, "-c", code, str(self.path)],
                cwd=str(Path(__file__).resolve().parents[1]),
                stdout=subprocess.PIPE, text=True,
            )
            for _ in range(6)
        ]
        outcomes = [process.communicate(timeout=20)[0].strip() for process in processes]
        self.assertEqual(outcomes.count("YES"), 2)
        self.assertEqual(outcomes.count("NO"), 4)
        self.assertEqual(PersistentCallLimiter(self.path).snapshot("adapter:multi")["reserved"], 2)

    def test_abrupt_process_exit_keeps_reservation_charged(self):
        import os
        import subprocess
        import sys
        code = (
            "import os, sys; "
            "from scripts.persistent_call_limiter import PersistentCallLimiter; "
            "limiter=PersistentCallLimiter(sys.argv[1]); "
            "assert limiter.reserve('adapter:crash', 1); "
            "os._exit(23)"
        )
        completed = subprocess.run(
            [sys.executable, "-c", code, str(self.path)],
            cwd=str(Path(__file__).resolve().parents[1]),
            check=False,
        )
        self.assertEqual(completed.returncode, 23)
        restarted = PersistentCallLimiter(self.path)
        self.assertIsNone(restarted.reserve("adapter:crash", 1))
        self.assertEqual(restarted.snapshot("adapter:crash")["reserved"], 1)

    def test_invalid_limits_are_rejected(self):
        limiter = PersistentCallLimiter(self.path)
        for value in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                limiter.reserve("adapter:read", value)


if __name__ == "__main__":
    unittest.main()
