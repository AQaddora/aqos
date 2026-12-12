# SPDX-License-Identifier: Apache-2.0
import unittest

from _util import HomeCase, tool

H = tool("aqos-hygiene")
NOW = 1_800_000_000


class Threads(HomeCase):
    def test_classify(self):
        threads = [
            {"id": "t1", "box": "steer-1", "state": "completed", "updated": NOW - 3 * 3600, "last_text": "Done, PR #4 open."},
            {"id": "t2", "box": "steer-1", "state": "completed", "updated": NOW - 600, "last_text": "Done."},
            {"id": "t3", "box": "steer-2", "state": "idle", "updated": NOW - 600, "last_text": "You've hit your weekly limit."},
            {"id": "t4", "box": "steer-2", "state": "running", "updated": NOW, "last_text": "error 429, retrying"},
            {"id": "t5", "box": "steer-2", "state": "idle", "updated": NOW - 9000, "last_text": "Waiting on a decision."},
            {"id": "t6", "box": "steer-1", "state": "completed", "updated": "2020-01-01T00:00:00Z", "last_text": "5-hour limit reached"},
        ]
        c = H.classify_threads(threads, NOW, 2)
        self.assertEqual([t["id"] for t in c["settle"]], ["t1"])
        self.assertEqual([t["id"] for t in c["revive"]], ["t3", "t6"])
        self.assertEqual([t["id"] for t in c["waiting"]], ["t2", "t4", "t5"])


class Prs(HomeCase):
    def test_superseded_and_stale(self):
        open_prs = [
            {"repo": "acme/web", "number": 10, "title": "WIP: Add login page", "headRefName": "login", "updatedAt": NOW - 3600},
            {"repo": "acme/web", "number": 11, "title": "Fix footer", "headRefName": "footer-fix", "updatedAt": NOW - 3600},
            {"repo": "acme/web", "number": 12, "title": "Big refactor", "headRefName": "refactor", "updatedAt": NOW - 30 * 86400},
            {"repo": "acme/api", "number": 13, "title": "Old branch", "headRefName": "shared", "updatedAt": NOW - 3600},
        ]
        merged = [
            {"repo": "acme/web", "number": 20, "title": "feat: add login page v2", "headRefName": "login-2"},
            {"repo": "acme/web", "number": 21, "title": "Something", "headRefName": "shared"},
        ]
        got = {p["number"]: why for p, why in H.classify_prs(open_prs, merged, NOW, 14)}
        self.assertEqual(got[10], "superseded by merged #20")
        self.assertIn("no activity", got[12])
        self.assertNotIn(11, got)
        self.assertNotIn(13, got)     # same branch name, but another repo

    def test_norm_title(self):
        self.assertEqual(H.norm_title("[WIP] fix(api): Retry the sync v3"), "the sync")
        self.assertEqual(H.report_line("acme", 1, 2, 3, 4), "HYGIENE acme: settled 1, close-candidates 2, revive 3, waiting 4")


class Cli(HomeCase):
    def test_apply_runs_settle_hook(self):
        import os
        import sys
        log = os.path.join(self.home, "settled.txt")
        line = '{"id": "t1", "box": "steer-1", "state": "completed", "updated": 0, "last_text": "done"}'
        os.environ["AQOS_THREADS_CMD"] = "printf '%s\\n' '" + line + "'"
        os.environ["AQOS_SETTLE_CMD"] = "%s -c \"import sys; open(%r, 'a').write(' '.join(sys.argv[1:]))\"" % (sys.executable, log)
        self.assertEqual(H.main(["--no-prs", "--org", "acme"]), 0)
        self.assertFalse(os.path.exists(log))
        self.assertEqual(H.main(["--no-prs", "--apply", "--org", "acme"]), 0)
        self.assertEqual(open(log).read(), "steer-1 t1")


if __name__ == "__main__":
    unittest.main()
