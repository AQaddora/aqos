# SPDX-License-Identifier: Apache-2.0
import os
import unittest

from _util import HomeCase, tool

R = tool("aqos-report")


class FakeBackend:
    def __init__(self):
        self.sent, self.edits, self.pins, self.n = [], [], {}, 0

    def send(self, place, text, reply_to=None, buttons=None):
        self.n += 1
        self.sent.append((place, text))
        return str(self.n)

    def edit(self, place, mid, text, buttons=None):
        self.edits.append((mid, text))

    def pin(self, place, mid, on=True):
        self.pins[mid] = on


class ReportLogic(HomeCase):
    def setUp(self):
        super().setUp()
        self.s, self.be, self.t = R.empty_state(), FakeBackend(), 1_000_000.0

    def post(self, *a, **kw):
        kw.setdefault("now", self.t)
        return R.post(self.s, self.be, *a, **kw)

    def test_dedupe_24h(self):
        self.assertEqual(self.post("fleet", "hello")[0], "sent")
        self.assertEqual(self.post("fleet", "hello")[0], "duplicate")
        self.assertEqual(self.post("other", "hello")[0], "sent")
        self.assertEqual(self.post("fleet", "hello", now=self.t + 86401)[0], "sent")

    def test_keyed_edit(self):
        st, mid = self.post("fleet", "step 1", key="job-1")
        self.assertEqual(st, "sent")
        self.assertEqual(self.post("fleet", "step 2", key="job-1"), ("edited", mid))
        self.assertEqual(self.post("fleet", "step 2", key="job-1"), ("unchanged", mid))
        self.assertEqual(len(self.be.sent), 1)
        self.assertEqual(self.be.edits, [(mid, "step 2")])

    def test_rate_cap_queue_and_flush(self):
        for i in range(6):
            self.assertEqual(self.post("fleet", "m%d" % i)[0], "sent")
        self.assertEqual(self.post("fleet", "m6")[0], "queued")
        self.assertEqual(self.post("fleet", "k1", key="k")[0], "queued")
        self.assertEqual(self.post("fleet", "k2", key="k")[0], "queued")      # replaces the queued keyed post
        self.assertEqual(len(self.s["queue"]), 2)
        self.assertEqual(self.post("fleet", "answer", reply_to="5")[0], "sent")  # replies skip the cap
        self.assertEqual(R.flush(self.s, self.be, now=self.t + 1), 0)
        self.assertEqual(R.flush(self.s, self.be, now=self.t + 601), 2)
        self.assertEqual(self.s["queue"], [])
        self.assertEqual(self.be.sent[-1], ("fleet", "k2"))

    def test_pin_and_ack(self):
        _, mid = self.post("fleet", "deliverable", pin=True)
        self.assertTrue(self.be.pins[mid])
        self.assertIn(mid, self.s["pins"])
        self.assertTrue(R.ack(self.s, self.be, mid))
        self.assertFalse(self.be.pins[mid])
        self.assertFalse(R.ack(self.s, self.be, mid))

    def test_index_is_one_edited_message(self):
        R.index_add(self.s, self.be, "fleet", "Report", "https://example.com/a", now=self.t)
        R.index_add(self.s, self.be, "fleet", "Preview", "https://example.com/b", now=self.t)
        R.index_add(self.s, self.be, "fleet", "Report v2", "https://example.com/a", now=self.t)
        self.assertEqual(len(self.be.sent), 1)
        text = R.index_text(self.s, "fleet")
        self.assertLess(text.index("Report v2"), text.index("Preview"))
        self.assertEqual(text.count("example.com/a"), 1)


class FileBackendCli(HomeCase):
    def test_file_backend_edit_in_place(self):
        self.assertEqual(R.main(["post", "fleet", "first", "--key", "k"]), 0)
        self.assertEqual(R.main(["post", "fleet", "second", "--key", "k"]), 0)
        self.assertEqual(R.main(["post", "fleet", "other"]), 0)
        with open(os.path.join(self.home, "reports", "fleet.md")) as f:
            body = f.read()
        self.assertNotIn("first", body)
        self.assertEqual(body.count("second"), 1)
        self.assertIn("other", body)

    def test_bad_place_is_usage_error(self):
        with self.assertRaises(SystemExit) as cm:
            R.main(["post", "../etc", "x"])
        self.assertEqual(cm.exception.code, 2)

    def test_telegram_without_config_fails_cleanly(self):
        os.environ["AQOS_REPORT_BACKEND"] = "telegram"
        self.assertEqual(R.main(["post", "fleet", "x"]), 1)


if __name__ == "__main__":
    unittest.main()
