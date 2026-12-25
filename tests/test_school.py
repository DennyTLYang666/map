"""學區：<school-core> 找最近門牌的里鄰、對學區表；距離與里鄰要和 eco-data 的 pipeline/lin.py 算的一樣。"""
import unittest

from page import ECO, NODE, run_js


@unittest.skipUnless(NODE, "沒有 node")
class School(unittest.TestCase):
    def test_same_as_pipeline(self):
        k = ECO["school"]
        out = run_js("school-core", """return pts.map(p=>{const c=SchoolCore.near(doc,g,p[0],p[1],3),r=SchoolCore.decide(c,{taoyuan:sch});
          return {c:c.map(x=>[x.c,x.d,x.v,x.nb]),m:r&&r.main.list.map(x=>[x.name,x.common]),o:r&&r.others.map(x=>x.list.map(y=>y.name))};});""",
                     doc=k["doc"], g=ECO["grid"], sch=k["sch"], pts=k["pts"])
        self.assertEqual([o["c"] for o in out], k["near"])
        self.assertEqual(out[0]["m"], [["甲國小", False], ["丙國中", False]])
        self.assertEqual(out[0]["o"], [["乙國小", "丙國中"]])     # 隔壁鄰學校不同＝標學區交界
        self.assertEqual(out[2]["m"], [["乙國小", True], ["丙國中", False]])
        self.assertIsNone(out[3]["m"])

    def test_same_name(self):
        r = run_js("school-core", """const s=SchoolCore.same;return [s('桃園市立中正國民小學','中正國小'),s('桃園市桃園區中正國民小學','中正國小'),
          s('中正國小','中山國小'),s('大中正國小','中正國小'),s('臺北市立大安國民中學','大安國中')]""")
        self.assertEqual(r, [True, True, False, False, True])


if __name__ == "__main__":
    unittest.main()
