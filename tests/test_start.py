"""開頁位置與定位誤差：隔久了從桃園開始（不停在上次看的臺南），誤差太大的定位不採用。"""
import unittest

from page import run_js

NOW = 1_800_000_000_000
SHANHUA = [23.13, 120.30, 16]


class StartTest(unittest.TestCase):
    def pick(self, saved):
        return run_js("start-core", "return StartCore.pick(saved, now);", saved=saved, now=NOW)

    def test_old_view_starts_in_taoyuan(self):
        for saved in ({"view": SHANHUA}, {"view": SHANHUA, "at": NOW - 31 * 60000}, {"view": SHANHUA, "at": NOW + 60000}):
            r = self.pick(saved)
            self.assertEqual((r["view"][:2], r["fresh"], r["last"]), ([24.9892, 121.3134], False, SHANHUA))

    def test_recent_view_is_kept(self):
        r = self.pick({"view": SHANHUA, "at": NOW - 5 * 60000})
        self.assertEqual((r["view"], r["fresh"], r["last"]), (SHANHUA, True, None))

    def test_first_visit_bad_data_and_nearby(self):
        for saved in ({}, None, {"view": "x", "at": NOW}, {"view": [None, 1], "at": NOW}, {"view": [24.99, 121.31, 15]}):
            r = self.pick(saved)
            self.assertEqual((r["fresh"], r["last"]), (False, None))

    def test_accuracy(self):
        self.assertEqual(run_js("start-core", "return [20, 1000, 1001, 45000, 0, NaN].map(StartCore.locOk);"), [True, True, False, False, False, False])


if __name__ == "__main__":
    unittest.main()
