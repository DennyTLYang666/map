"""實登圖層：<lvr-core> 的解碼、行情、標籤。"""
import json
import unittest

from page import ECO, NODE, run_js


@unittest.skipUnless(NODE, "沒有 node")
class Core(unittest.TestCase):
    def js(self, expr):
        return run_js("lvr-core", expr, G=ECO["grid"])

    DOC = {"k": "83_84", "roads": [["桃園區", "測試路一段"]], "r": [
        [100, 200, 0, "10", 0, 12, 10001, 0, [[11512, 3, 900, 30, 30, 3, 0], [11401, 3, 960, 30, 32, 3, 2], [11302, 5, 990, 30, 33, 3, 4], [11301, 5, 930, 30, 31, 3, 0], [11501, 5, 2000, 30, 66, 3, 1]]],
        [100, 300, 0, "12", 3, 4, 8001, 0, [[11001, 0, 1200, 50, 24, 4, 0, 25]]]]}

    def test_decode_summary(self):
        x = self.js("const d=LvrCore.decode(%s,G);return {a:d[0],s3:LvrCore.summary(d,LvrCore.back(11512,3)),s1:LvrCore.summary(d,LvrCore.back(11512,1)),p:LvrCore.pick(d[1],11212)}" % json.dumps(self.DOC))
        self.assertAlmostEqual(x["a"]["lat"], 21.6 + 84 * .04 + .001, 6)
        self.assertAlmostEqual(x["a"]["lon"], 117.95 + 83 * .04 + .002, 6)
        self.assertEqual((x["s3"][0]["n"], x["s3"][0]["unit"], x["s3"][0]["total"]), (4, 31.5, 945))      # 預售時買的 66 萬不算
        self.assertEqual((x["s1"][0]["n"], x["s1"][0]["unit"]), (1, None))                                 # 少於 4 筆不算中位數
        self.assertIsNone(x["p"])                                                                          # 期間外不畫

    def test_labels(self):
        self.assertEqual(self.js("return [LvrCore.label(0,{unit:28.34,total:900}),LvrCore.label(3,{unit:28,total:1280}),LvrCore.label(0,{unit:null,total:900}),"
                                 "LvrCore.ymOf('2026-12-10'),LvrCore.ymText(11502),LvrCore.floorText(0),LvrCore.floorText(-1),LvrCore.floorText(null)]"),
                         ["28.3", "1280萬", "900萬", 11512, "115/02", "整棟", "地下1樓", "樓層未載明"])


if __name__ == "__main__":
    unittest.main()
