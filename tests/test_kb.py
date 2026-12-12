# SPDX-License-Identifier: Apache-2.0
import os
import unittest

from _util import HomeCase, tool

K = tool("aqos-kb")


class KB(HomeCase):
    def test_put_get_update_keeps_fields(self):
        st, path = K.put("Never build on a steering box", "Use aqos-heavy.", category="DOCTRINE", severity="STANDING")
        self.assertEqual(st, "created")
        self.assertTrue(path.endswith(os.path.join("doctrine", "never-build-on-a-steering-box.md")))
        st, path2 = K.put("Never build on a steering box", "Use aqos-heavy, always.")
        self.assertEqual((st, path2), ("updated", path))
        p, meta, body = K.find("Never build on a steering box")
        self.assertEqual((meta["category"], meta["severity"]), ("DOCTRINE", "STANDING"))
        self.assertEqual(body.strip(), "Use aqos-heavy, always.")

    def test_category_move_and_append(self):
        K.put("Deploy runbook", "step 1")
        st, path = K.put("Deploy runbook", "step 2", category="RUNBOOK", append=True)
        self.assertIn(os.sep + "runbook" + os.sep, path)
        self.assertEqual(len(K.entries()), 1)
        self.assertIn("step 1", K.find("Deploy runbook")[2])
        self.assertIn("step 2", K.find("Deploy runbook")[2])

    def test_search_ranks_title_first(self):
        K.put("Docker cache trap", "Docker builds get slow when the layer cache is cold.", category="TRAP")
        K.put("Release notes", "We mention docker once.")
        K.put("Unrelated", "Nothing here.")
        hits = [m["title"] for m, _ in K.search("docker")]
        self.assertEqual(hits, ["Docker cache trap", "Release notes"])
        self.assertEqual(K.search("zebra"), [])

    def test_now_lists_standing_and_newest(self):
        K.put("Rule one", "Always report.", severity="STANDING", now=1)
        K.put("Fresh note", "Something new.", now=100)
        text = K.now_text(limit=1)
        standing, recent = text.split("## Recently updated")
        self.assertIn("Rule one", standing)
        self.assertIn("Fresh note", recent)
        self.assertNotIn("Rule one", recent)

    def test_front_matter_round_trip_and_bad_values(self):
        meta, body = K.parse(K.dump({"title": "T: with colon", "category": "REFERENCE"}, "body\n---\nmore"))
        self.assertEqual(meta["title"], "T: with colon")
        self.assertIn("more", body)
        with self.assertRaises(ValueError):
            K.put("x", "y", category="NOPE")
        self.assertTrue(K.slugify("مرحبا").startswith("entry-"))


if __name__ == "__main__":
    unittest.main()
