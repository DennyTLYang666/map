"""店名搜尋：<search-core> 的排序、連鎖別名、索引解碼。"""
import json
import unittest

from page import ECO, NODE, run_js as _run


def run_js(body):
    return _run("search-core", "const dist=(a,b)=>{const R=6371000,t=Math.PI/180,x=(b[1]-a[1])*t*Math.cos((a[0]+b[0])/2*t),y=(b[0]-a[0])*t;return Math.sqrt(x*x+y*y)*R;};\n" + body, BRANDS=ECO["brands"])


TAOYUAN_STN = [24.9890, 121.3135]   # 桃園車站附近（畫面中心）
DOC = {
    "grid": {"origin_lat": 21.6, "origin_lon": 117.95, "tile": 0.04}, "scale": 1e4, "cls": ["coffee", "conv", "office"],
    "districts": [["桃園區", 24.9937, 121.3010], ["中壢區", 24.9654, 121.2249]],
    "tiles": {},
}


def put(name, lat, lon, cls):
    g = DOC["grid"]
    ix, iy = int((lon - g["origin_lon"]) // g["tile"]), int((lat - g["origin_lat"]) // g["tile"])
    la0, lo0 = g["origin_lat"] + iy * g["tile"], g["origin_lon"] + ix * g["tile"]
    DOC["tiles"].setdefault("%d_%d" % (ix, iy), []).append([name, round((lat - la0) * 1e4), round((lon - lo0) * 1e4), DOC["cls"].index(cls)])


put("星巴克 台北車站門市", 25.0478, 121.5170, "coffee")
put("Starbucks 中壢中正門市", 24.9570, 121.2250, "coffee")
put("星巴克 桃園中正門市", 24.9930, 121.3070, "coffee")
put("星巴克桃園站前門市", 24.9895, 121.3140, "coffee")
put("全家便利商店 桃園復興店", 24.9900, 121.3100, "conv")
put("全家福餐廳", 24.9901, 121.3101, "conv")
put("全家", 25.0100, 121.3300, "conv")                     # 店名剛好叫「全家」、但比較遠


@unittest.skipUnless(NODE, "沒有 node")
class SearchCore(unittest.TestCase):
    def search(self, q, c=TAOYUAN_STN):
        return run_js("const doc=%s, C=%s, m=SearchCore.matcher(%s, BRANDS), hits=[];"
                      "SearchCore.decode(doc, x=>{ if(m.test(x.name)){ x.d=dist(C,[x.lat,x.lon]); hits.push(x);} });"
                      "const ds=SearchCore.districts(doc);"
                      "return {brand: m.brand&&m.brand.id, hits: SearchCore.rank(hits,m).map(x=>[x.name, Math.round(x.d), SearchCore.nearestDistrict(x.lat,x.lon,ds,dist)])};"
                      % (json.dumps(DOC, ensure_ascii=False), json.dumps(c), json.dumps(q, ensure_ascii=False)))

    def test_starbucks_nearest_first_not_taipei(self):
        r = self.search("星巴克")
        self.assertEqual(r["brand"], "starbucks")
        names = [h[0] for h in r["hits"]]
        self.assertEqual(names[0], "星巴克桃園站前門市")
        self.assertEqual(names[-1], "星巴克 台北車站門市")
        self.assertIn("Starbucks 中壢中正門市", names)        # 英文店名也算同一個連鎖
        self.assertEqual(r["hits"][0][2], "桃園區")
        self.assertEqual(r["hits"][-1][2], "")                  # 台北離各區中心都超過 6 km：不亂標區
        ds = [h[1] for h in r["hits"]]
        self.assertEqual(ds, sorted(ds))

    def test_english_alias_and_center_moves_ranking(self):
        r = self.search("starbucks", c=[24.9600, 121.2240])   # 中壢
        self.assertEqual(r["brand"], "starbucks")
        self.assertEqual(r["hits"][0][0], "Starbucks 中壢中正門市")
        self.assertEqual(r["hits"][0][2], "中壢區")

    def test_brand_needs_whole_query(self):
        r = self.search("全家")
        self.assertEqual(r["brand"], "family")
        self.assertEqual([h[0] for h in r["hits"]], ["全家便利商店 桃園復興店", "全家"])   # 「全家福餐廳」不是全家；連鎖只看距離
        r = self.search("全家福")
        self.assertIsNone(r["brand"])
        self.assertEqual([h[0] for h in r["hits"]], ["全家福餐廳"])

    def test_exact_name_first_then_distance(self):
        r = self.search("星巴克 台北車站門市")
        self.assertEqual(r["hits"][0][0], "星巴克 台北車站門市")

    def test_map_shaped_brands(self):   # 地圖裡的品牌是 {re: RegExp}，不是 rx 字串：不可變成全部符合
        r = run_js("const B=BRANDS.map(b=>({id:b.id,name:b.name,short:b.short,re:new RegExp(b.rx,'i')})), m=SearchCore.matcher('星巴克',B);"
                   "return [m.brand.id, m.test('星巴克 中壢店'), m.test('Starbucks Taoyuan'), m.test('全家便利商店')];")
        self.assertEqual(r, ["starbucks", True, True, False])
        r = run_js("const m=SearchCore.matcher('星巴克',[{id:'x',name:'星巴克'}]); return [m.brand, m.test('全家')];")
        self.assertEqual(r, [None, False])

    def test_norm(self):
        r = run_js("return [SearchCore.norm('臺北 Ｓtarbucks・中正'), SearchCore.norm('7-ELEVEN')];")
        self.assertEqual(r, ["台北starbucks中正", "7eleven"])


if __name__ == "__main__":
    unittest.main()
