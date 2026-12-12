# SPDX-License-Identifier: Apache-2.0
import unittest

from _util import HomeCase, tool

P = tool("aqos-priority")
NOW = 1_800_000_000
CFG = dict(P.DEFAULTS, projects=[
    {"name": "fleet-control", "priority": 1},
    {"name": "acme-api", "priority": 2},
    {"name": "acme-web", "priority": 3},
    {"name": "orgb-portal", "priority": 3, "scope": "org-b"},
])


def acct(i, weekly, **kw):
    return dict({"id": i, "weekly_used": weekly, "five_hour_used": 0, "limited_until": None, "busy_on": []}, **kw)


class PriorityOf(HomeCase):
    def test_match_and_default(self):
        self.assertEqual(P.priority_of("/home/x/acme-web", CFG)[:2], (3, "acme-web"))
        self.assertEqual(P.priority_of("/srv/Fleet-Control", CFG)[0], 1)
        self.assertEqual(P.priority_of("/srv/unknown", CFG), (5, "default", None))
        self.assertEqual(P.priority_of("orgb-portal", CFG)[2], "org-b")


class PickAccount(HomeCase):
    def test_many_accounts_no_reserve(self):
        accts = [acct("a", 10), acct("b", 20), acct("c", 30)]
        self.assertEqual(P.pick_account(accts, 5, cfg=CFG, now=NOW)[0], "a")

    def test_reserve_best_for_high_priority(self):
        accts = [acct("a", 10), acct("b", 20)]
        self.assertEqual(P.pick_account(accts, 1, cfg=CFG, now=NOW)[0], "a")
        got, kept, _ = P.pick_account(accts, 4, cfg=CFG, now=NOW)
        self.assertEqual((got, kept), ("b", "a"))

    def test_queue_when_only_one_left(self):
        accts = [acct("a", 10), acct("b", 95), acct("c", 5, limited_until=NOW + 3600)]
        got, kept, why = P.pick_account(accts, 3, cfg=CFG, now=NOW)
        self.assertIsNone(got)
        self.assertEqual(kept, "a")
        self.assertTrue(why.startswith("queued: account reserved for higher priority"))
        self.assertEqual(P.pick_account(accts, 2, cfg=CFG, now=NOW)[0], "a")

    def test_expired_limit_and_five_hour(self):
        accts = [acct("a", 10, limited_until=NOW - 1), acct("b", 5, five_hour_used=99),
                 acct("c", 20), acct("d", 30)]
        self.assertEqual(P.pick_account(accts, 5, cfg=CFG, now=NOW)[0], "a")

    def test_none_with_room(self):
        got, kept, why = P.pick_account([acct("a", 99)], 1, cfg=CFG, now=NOW)
        self.assertEqual((got, kept), (None, None))
        self.assertIn("no account with room", why)

    def test_scope_separation(self):
        accts = [acct("a", 10), acct("b", 20), acct("c", 30), acct("x", 1, scope="org-b")]
        self.assertNotEqual(P.pick_account(accts, 5, None, cfg=CFG, now=NOW)[0], "x")
        self.assertEqual(P.pick_account(accts, 1, "org-b", cfg=CFG, now=NOW)[0], "x")
        self.assertIsNone(P.pick_account([acct("a", 10)], 1, "org-b", cfg=CFG, now=NOW)[0])

    def test_one_account_one_box(self):
        accts = [acct("a", 10, busy_on=["steer-2"]), acct("b", 20, busy_on=["steer-1"]), acct("c", 30), acct("d", 40)]
        self.assertEqual(P.pick_account(accts, 1, box="steer-1", cfg=CFG, now=NOW)[0], "b")
        self.assertEqual(P.pick_account(accts, 1, cfg=CFG, now=NOW)[0], "a")


class Place(HomeCase):
    BOXES = [
        {"name": "steer-1", "cores": 4, "load1": 0.8, "disk_used_pct": 50, "projects": ["acme-web"]},
        {"name": "steer-2", "cores": 4, "load1": 4.0, "disk_used_pct": 50, "projects": ["acme-web"]},
        {"name": "build-1", "cores": 8, "load1": 0.0, "disk_used_pct": 85, "projects": ["*"]},
    ]

    def test_low_priority_avoids_hot_boxes(self):
        self.assertEqual([r[0] for r in P.place(self.BOXES, "acme-web", 4, CFG)], ["steer-1", "build-1", "steer-2"])

    def test_high_priority_gets_least_loaded(self):
        self.assertEqual(P.place(self.BOXES, "acme-web", 1, CFG)[0][0], "build-1")

    def test_no_box(self):
        self.assertEqual(P.place(self.BOXES[:2], "acme-api", 3, CFG), [])


class Cli(HomeCase):
    def test_exit_3_when_queued(self):
        import json
        import os
        with open(os.path.join(self.home, "usage.json"), "w") as f:
            json.dump({"accounts": [acct("a", 10)]}, f)
        with open(os.path.join(self.home, "priority.json"), "w") as f:
            json.dump({"projects": [{"name": "acme-web", "priority": 4}]}, f)
        self.assertEqual(P.main(["pick-account", "--project", "acme-web"]), 3)
        self.assertTrue(os.path.exists(os.path.join(self.home, "queue.jsonl")))


if __name__ == "__main__":
    unittest.main()
