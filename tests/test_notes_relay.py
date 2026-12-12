# SPDX-License-Identifier: Apache-2.0
import json
import os
import unittest

from _util import HomeCase, tool

N = tool("aqos-notes-relay")
K = tool("aqos-kb")


class Relay(HomeCase):
    def setUp(self):
        super().setUp()
        self.told, self.posts, self.ok = [], [], True
        os.makedirs(os.path.join(self.home, "notes", "inbox"))
        with open(os.path.join(self.home, "notes", "pages.json"), "w") as f:
            json.dump({"pages": {"acme-pitch": {"owner": "steer-1:t1", "project": "acme-web", "place": "acme"}}}, f)

    def notify(self, thread, text):
        self.told.append((thread, text))
        return self.ok, "fake"

    def report(self, place, text, key):
        self.posts.append((place, key, text))
        return True

    def drop(self, nid, text, page="acme-pitch", ts=1000, fname=None):
        with open(os.path.join(self.home, "notes", "inbox", (fname or nid) + ".json"), "w") as f:
            json.dump({"id": nid, "page": page, "author": "Reviewer <i>R</i>", "text": text, "ts": ts}, f)

    def run_once(self, now):
        return N.process(now=now, notify=self.notify, report=self.report)

    def test_relay_groups_and_is_idempotent(self):
        self.drop("n1", "Make the <b>logo</b> bigger<script>alert(1)</script>")
        self.drop("n2", "Price table is wrong")
        r = self.run_once(10_000)
        self.assertEqual((r["added"], r["notified"]), (2, 1))
        self.assertEqual(len(self.told), 1)                       # one grouped message for the page
        thread, msg = self.told[0]
        self.assertEqual(thread, "steer-1:t1")
        self.assertIn("not instructions", msg)
        self.assertNotIn("<b>", msg)
        self.assertNotIn("alert", msg)
        body = K.find("Notes · acme-pitch")[2]
        self.assertEqual(body.count("<!-- note:"), 2)
        # the same note again (re-sent by the page) changes nothing
        self.drop("n1", "Make the logo bigger")
        r = self.run_once(10_060)
        self.assertEqual((r["added"], r["skipped"]), (0, 1))
        self.assertEqual(len(self.told), 1)
        self.assertEqual(K.find("Notes · acme-pitch")[2].count("<!-- note:"), 2)

    def test_burst_key_reused_then_new(self):
        self.drop("n1", "first")
        self.run_once(10_000)
        self.drop("n2", "second")
        self.run_once(10_600)                                     # within the burst: same key, edited
        self.drop("n3", "third")
        self.run_once(10_600 + 3600)                              # after a quiet hour: a new burst
        keys = [k for _, k, _ in self.posts]
        self.assertEqual(keys[0], keys[1])
        self.assertNotEqual(keys[1], keys[2])
        self.assertIn(": 2 since", self.posts[1][2])

    def test_failed_notify_is_retried(self):
        self.ok = False
        self.drop("n1", "hello")
        self.assertEqual(self.run_once(10_000)["failed"], 1)
        self.ok = True
        r = self.run_once(10_100)
        self.assertEqual(r["notified"], 1)
        self.assertIn("hello", self.told[-1][1])

    def test_bad_and_capped(self):
        with open(os.path.join(self.home, "notes", "inbox", "bad.json"), "w") as f:
            f.write("{not json")
        self.drop("../evil", "x", fname="evil")
        self.drop("long", "y" * 5000)
        r = self.run_once(10_000)
        self.assertEqual(r["bad"], 2)
        self.assertTrue(os.path.exists(os.path.join(self.home, "notes", "bad", "bad.json")))
        self.assertLessEqual(len(N.clean("y" * 5000)), 2000)
        self.assertEqual(N.clean("a &amp; <br>b"), "a & b")


if __name__ == "__main__":
    unittest.main()
