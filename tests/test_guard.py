# SPDX-License-Identifier: Apache-2.0
import re
import unittest

from _util import HomeCase, tool

G = tool("aqos-guard")
UID = 1000


def proc(pid, comm, args, nice=0, uid=UID, thread="", cwd="/work/acme-web"):
    return {"pid": pid, "uid": uid, "nice": nice, "comm": comm, "args": args, "thread": thread, "cwd": cwd}


class Guard(HomeCase):
    def setUp(self):
        super().setUp()
        self.cfg = G.config()
        self.hot = {"load1": 9.0, "ncpu": 4, "mem_mb": 8000}
        self.calm = {"load1": 1.0, "ncpu": 4, "mem_mb": 8000}

    def test_calm_box_does_nothing(self):
        d = G.decide(self.calm, [proc(1, "tsc", "node tsc -b")], self.cfg, UID)
        self.assertEqual((d["hot"], d["renice"]), (False, []))

    def test_low_memory_is_hot(self):
        self.assertTrue(G.decide({"load1": 0, "ncpu": 4, "mem_mb": 100}, [], self.cfg, UID)["hot"])

    def test_picks_heavy_of_this_user_only(self):
        procs = [
            proc(10, "tsc", "tsc -b", thread="steer-1:t1"),
            proc(11, "node", "node /x/node_modules/.bin/next build", thread="steer-1:t1"),
            proc(12, "cargo", "cargo build", uid=0),                     # another user
            proc(13, "tsc", "tsc -b", nice=19),                           # already calm (e.g. under aqos-heavy)
            proc(14, "sshd", "sshd: user@pts/0"),                         # never
            proc(15, "vite", "vite --watch"),                             # dev server, never
            proc(16, "bash", "bash"),                                     # not heavy
            proc(17, "go", "go test ./...", cwd="/work/acme-api"),
        ]
        d = G.decide(self.hot, procs, self.cfg, UID, self_pid=99)
        self.assertEqual(sorted(d["renice"]), [10, 11, 17])
        self.assertEqual(sorted(d["jobs"]["steer-1:t1"]["pids"]), [10, 11])
        self.assertIn("/work/acme-api", d["jobs"])

    def test_env_names_override(self):
        import os
        os.environ["AQOS_GUARD_NAMES"] = "myc"
        os.environ["AQOS_GUARD_ARGS"] = r"\bmake all\b"
        cfg = G.config()
        self.assertTrue(G.is_heavy(proc(1, "myc", "myc x"), cfg))
        self.assertTrue(G.is_heavy(proc(2, "make", "make all"), cfg))
        self.assertFalse(G.is_heavy(proc(3, "tsc", "tsc"), cfg))

    def test_notices_once_then_quiet_then_calm(self):
        st = {}
        d = G.decide(self.hot, [proc(10, "tsc", "tsc -b", thread="steer-1:t1")], self.cfg, UID)
        text, tells = G.plan_notices(st, d, 1000, self.cfg, "steer-1", self.hot)
        self.assertIn("nothing killed", text)
        self.assertEqual([t for t, _ in tells], ["steer-1:t1"])
        text, tells = G.plan_notices(st, d, 1060, self.cfg, "steer-1", self.hot)
        self.assertEqual((text, tells), (None, []))                 # same jobs: no repost, no second tell
        text, tells = G.plan_notices(st, d, 1000 + 1800, self.cfg, "steer-1", self.hot)
        self.assertEqual(len(tells), 1)                             # told again after 30 min
        text, _ = G.plan_notices(st, G.decide(self.calm, [], self.cfg, UID), 4000, self.cfg, "steer-1", self.calm)
        self.assertTrue(re.search("calm again", text))
        self.assertEqual(G.plan_notices(st, G.decide(self.calm, [], self.cfg, UID), 4100, self.cfg, "steer-1", self.calm)[0], None)


if __name__ == "__main__":
    unittest.main()
