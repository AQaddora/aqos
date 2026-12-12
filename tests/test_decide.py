# SPDX-License-Identifier: Apache-2.0
import json
import os
import unittest

from _util import HomeCase, tool

D = tool("aqos-decide")


class Decide(HomeCase):
    def setUp(self):
        super().setUp()
        self.cards, self.told = [], []
        self.poster = lambda d, text, btns: (self.cards.append((d["id"], text, btns)) or (True, "ok"))
        self.notify = lambda thread, text: (self.told.append((thread, text)) or (True, "ok"))

    def pending(self):
        return json.load(open(os.path.join(self.home, "decisions", "pending.json")))

    def test_ask_is_idempotent_on_id(self):
        st, _ = D.ask("db-move", "Move the DB?", ["Yes", "No"], "a", owner="steer-1:t1", poster=self.poster, now=10)
        self.assertEqual(st, "asked")
        st, _ = D.ask("db-move", "Move the DB now?", ["Yes", "No", "Later"], "C", poster=self.poster, now=20)
        self.assertEqual(st, "edited")
        p = self.pending()
        self.assertEqual(list(p), ["db-move"])
        self.assertEqual(p["db-move"]["asked"], 10)
        self.assertEqual(p["db-move"]["owner"], "steer-1:t1")     # kept from the first ask
        self.assertEqual(p["db-move"]["rec"], "C")
        self.assertIn("decide:db-move:C", json.dumps(self.cards[-1][2]))

    def test_rule_records_and_relays(self):
        D.ask("x1", "Q?", ["A one", "B two"], "A", owner="steer-1:t9", poster=self.poster, now=1)
        ans = D.rule("x1", "b", note="fine", by="owner", poster=self.poster, notify=self.notify, now=2)
        self.assertEqual((ans["letter"], ans["label"]), ("B", "B two"))
        self.assertEqual(self.pending(), {})
        answers = json.load(open(os.path.join(self.home, "decisions", "answers.json")))
        self.assertEqual(answers[0]["id"], "x1")
        self.assertEqual(self.told, [("steer-1:t9", "RULING x1: B — B two (note: fine)")])
        self.assertIn("RULED B", self.cards[-1][1])
        with self.assertRaises(D.DecideError):
            D.ask("x1", "again", ["a", "b"], "A", poster=self.poster)
        with self.assertRaises(D.DecideError):
            D.rule("x1", "A", poster=self.poster, notify=self.notify)

    def test_validation(self):
        with self.assertRaises(ValueError):
            D.ask("bad id!", "Q", ["a", "b"], "A", poster=self.poster)
        with self.assertRaises(ValueError):
            D.ask("ok", "Q", ["a", "b"], "C", poster=self.poster)
        with self.assertRaises(ValueError):
            D.ask("ok", "Q", ["a"], "A", poster=self.poster)

    def test_cli_with_file_backend_and_render(self):
        self.assertEqual(D.main(["ask", "pick-1", "Which <b>one</b>?", "Left", "Right", "--rec", "B"]), 0)
        self.assertEqual(D.main(["ask", "pick-1", "Which one, really?", "Left", "Right", "--rec", "A"]), 0)
        with open(os.path.join(self.home, "reports", "decisions.md")) as f:
            body = f.read()
        self.assertEqual(body.count("DECISION pick-1"), 1)
        self.assertEqual(D.main(["rule", "pick-1", "A"]), 0)
        out = D.render()
        html = open(out).read()
        self.assertIn("Which one, really?", html)
        self.assertNotIn("<b>one</b>", html)
        self.assertEqual(D.main(["rule", "nope", "A"]), 1)


if __name__ == "__main__":
    unittest.main()
