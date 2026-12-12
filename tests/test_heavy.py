# SPDX-License-Identifier: Apache-2.0
import fcntl
import os
import subprocess
import unittest

from _util import BIN, HomeCase

HEAVY = os.path.join(BIN, "aqos-heavy")


class Heavy(HomeCase):
    def env(self, **kw):
        e = dict(os.environ, AQOS_HEAVY_SLOTS="1", AQOS_HEAVY_MAX_LOAD="100000", AQOS_HEAVY_MIN_MB="0",
                 AQOS_HEAVY_MIN_DISK_GB="0", AQOS_HEAVY_SYSTEMD="0", AQOS_HEAVY_POLL_SEC="1")
        e.pop("AQOS_BUILD_HOST", None)
        e.update(kw)
        return e

    def run_heavy(self, *args, **kw):
        return subprocess.run(["bash", HEAVY] + list(args), env=self.env(**kw), cwd=self.home,
                              capture_output=True, text=True, timeout=60)

    def test_runs_and_returns_job_exit_code(self):
        self.assertEqual(self.run_heavy("true").returncode, 0)
        r = self.run_heavy("echo hi && exit 7")
        self.assertEqual(r.returncode, 7)
        self.assertEqual(r.stdout.strip(), "hi")

    def test_status_and_help(self):
        r = self.run_heavy("--status")
        self.assertEqual(r.returncode, 0)
        self.assertIn("slot 1: free", r.stdout)
        self.assertIn("queue: empty", r.stdout)
        self.assertIn("Exit codes", self.run_heavy("--help").stdout)
        self.assertEqual(self.run_heavy().returncode, 2)

    def test_busy_slot_gives_up_with_75(self):
        state = os.path.join(self.home, "heavy")
        os.makedirs(state, exist_ok=True)
        with open(os.path.join(state, "slot.1"), "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            r = self.run_heavy("true", AQOS_HEAVY_WAIT_SEC="2")
        self.assertEqual(r.returncode, 75)
        self.assertIn("slots busy", r.stderr)
        self.assertEqual(os.listdir(os.path.join(state, "queue")), [])   # ticket cleaned up

    def test_gate_blocks_on_memory(self):
        r = self.run_heavy("true", AQOS_HEAVY_MIN_MB="999999999", AQOS_HEAVY_WAIT_SEC="1")
        self.assertEqual(r.returncode, 75)
        self.assertIn("MB free", r.stderr)


if __name__ == "__main__":
    unittest.main()
