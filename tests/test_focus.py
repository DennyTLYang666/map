"""單一目的分享網址（?for=）：<focus-core> 的解析、跳脫、約略位置、產生連結。"""
import json
import unittest

from page import ECO, NODE, PAGE, run_js as _run

DEFS = ECO["focus"]


def run_js(body):
    return _run("focus-core", body, DEFS=DEFS)


def parse(qs):
    return run_js("const F=FocusCore.parse(new URLSearchParams(%s), DEFS); return F && {def: F.def && F.def.id, obj: F.obj, lat: F.lat, lon: F.lon, approx: F.approx, err: F.err};"
                  % json.dumps(qs, ensure_ascii=False))


@unittest.skipUnless(NODE, "沒有 node")
class FocusParams(unittest.TestCase):
    def test_basic_and_chinese_alias(self):
        r = parse("obj=中山路公寓&lat=24.993&lon=121.301&for=車位")
        self.assertEqual((r["def"], r["obj"], r["lat"], r["lon"], r["approx"], r["err"]), ("parking", "中山路公寓", 24.993, 121.301, True, ""))
        self.assertEqual(parse("lat=24.99312&lon=121.30145&for=parking")["approx"], False)       # 小數 5 位＝精確
        self.assertEqual(parse("lat=24.99312&lon=121.30145&for=parking&acc=approx")["approx"], True)
        self.assertEqual(parse("lat=24.993&lon=121.301&for=school")["def"], "school")
        self.assertEqual(parse("lat=24.993&lon=121.301&for=學校")["def"], "school")

    def test_no_for_means_full_map(self):
        self.assertIsNone(parse("obj=x&lat=24.9&lon=121.3"))

    def test_errors(self):
        self.assertIn("不認得", parse("lat=24.9&lon=121.3&for=casino")["err"])
        self.assertIn("座標", parse("for=parking&lat=35.6&lon=139.7")["err"])     # 不在台灣
        self.assertIn("座標", parse("for=parking&lat=abc&lon=121.3")["err"])
        self.assertIn("座標", parse("for=parking")["err"])

    def test_name_is_plain_text(self):
        r = parse("obj=" + "%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E中山路%0A公寓" + "&lat=24.993&lon=121.301&for=parking")
        self.assertNotIn("<", r["obj"])
        self.assertNotIn(">", r["obj"])
        self.assertNotIn("\n", r["obj"])
        self.assertEqual(parse("obj=%3Cb%3E中山路%0A公寓&lat=24.993&lon=121.301&for=parking")["obj"], "b中山路 公寓")
        self.assertLessEqual(len(parse("obj=" + "長" * 80 + "&lat=24.9&lon=121.3&for=parking")["obj"]), 30)
        r = parse("obj=%3Cscript%3E&lat=24.9&lon=121.3&for=%3Cb%3E")
        self.assertNotIn("<", r["err"])

    def test_make_rounds_unless_exact(self):
        u = run_js("return [FocusCore.make('https://x.io/map.html#c=1,2', {obj:'中山路公寓<b>', lat:24.993123, lon:121.301456, forId:'parking'}),"
                   "FocusCore.make('https://x.io/map.html?a=1', {obj:'', lat:24.993123, lon:121.301456, forId:'parking', exact:true})];")
        self.assertEqual(u[0], "https://x.io/map.html?obj=%E4%B8%AD%E5%B1%B1%E8%B7%AF%E5%85%AC%E5%AF%93b&lat=24.993&lon=121.301&for=parking")
        self.assertEqual(u[1], "https://x.io/map.html?lat=24.99312&lon=121.30146&for=parking&acc=exact")
        back = run_js("const u=new URL(FocusCore.make('https://x.io/map.html', {obj:'A', lat:24.99312, lon:121.30146, forId:'parking'})); const F=FocusCore.parse(u.searchParams, DEFS); return [F.approx, F.lat];")
        self.assertEqual(back, [True, 24.993])

    def test_multi_select(self):
        t = {"focus": DEFS, "scens": [{"id": "park_car", "name": "找停車位", "icon": "P", "cls": ["carpark", "roadside", "motopark"], "any": [], "none": []}],
             "cats": {"food": "餐飲", "culture": "文化"},
             "subs": [{"id": "meal", "name": "吃飯", "cat": "food"}, {"id": "fun", "name": "娛樂唱歌", "cat": "culture"}],
             "subCls": {"meal": ["geng", "mutton"], "fun": ["ktv", "fun_other"]},
             "cls": [{"id": "geng", "name": "羹品"}, {"id": "mutton", "name": "羊肉"}, {"id": "ktv", "name": "KTV"}, {"id": "fun_other", "name": "其他娛樂"}]}
        r = run_js("const L=FocusCore.buildDefs(%s); const F=FocusCore.parse(new URLSearchParams('obj=A&lat=24.993&lon=121.301&for=parking,sc.park_car,s.fun,c.ktv,k.food,parking'), L);"
                   "const bad=FocusCore.parse(new URLSearchParams('lat=24.993&lon=121.301&for=parking,nope'), L);"
                   "const u=FocusCore.make('https://x.io/map.html', {obj:'A', lat:24.99312, lon:121.30146, forIds:['parking','s.fun','c.ktv']});"
                   "const back=FocusCore.parse(new URL(u).searchParams, L);"
                   "return {ids: F.defs.map(d=>d.id), err: F.err, kfood: F.defs.find(d=>d.id==='k.food').cls, sfun: F.defs.find(d=>d.id==='s.fun').cls, scen: F.defs[1].kind, bad: bad.err, u, back: back.defs.map(d=>d.id), many: FocusCore.parse(new URLSearchParams('lat=24.9&lon=121.3&for='+Array(12).fill('parking').join(',')), L).defs.length};"
                   % json.dumps(t, ensure_ascii=False))
        self.assertEqual(r["ids"], ["parking", "sc.park_car", "s.fun", "c.ktv", "k.food"])   # 重複的只算一次
        self.assertEqual(r["err"], "")
        self.assertEqual(r["kfood"], ["geng", "mutton"])
        self.assertEqual(r["sfun"], ["ktv", "fun_other"])
        self.assertEqual(r["scen"], "scen")
        self.assertIn("不認得", r["bad"])
        self.assertEqual(r["u"], "https://x.io/map.html?obj=A&lat=24.993&lon=121.301&for=parking%2Cs.fun%2Cc.ktv")
        self.assertEqual(r["back"], ["parking", "s.fun", "c.ktv"])
        self.assertEqual(r["many"], 1)

    def test_risky_names_and_walk(self):
        r = run_js("return [FocusCore.risky('中山路12號5樓'), FocusCore.risky('0912-345-678'), FocusCore.risky('底價1200'), FocusCore.risky('中山路公寓'), FocusCore.walkMin(10), FocusCore.walkMin(800)];")
        self.assertEqual(r, [True, True, True, False, 1, 13])

    def test_lvr_default_off(self):   # 分享給客戶的連結預設不含實登
        self.assertRegex(PAGE, r'<input type="checkbox" id="fmkLvr">')           # 沒有 checked
        self.assertIn("copyShare(false)", PAGE)
        a, b = run_js("const o={lat:25,lon:121.3,forIds:['a']};return [FocusCore.make('https://x/',o),FocusCore.make('https://x/',{...o,lvr:true})]")
        self.assertNotIn("lvr", a)
        self.assertIn("lvr=1", b)


if __name__ == "__main__":
    unittest.main()
