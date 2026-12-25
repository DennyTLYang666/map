"""從哪裡讀機能資料：BASE 那一行固定；map 站從自己的網址推出 eco-data 站；網址不寫在檔案裡。"""
import re
import unittest

from page import NODE, PAGE, run_js


class Base(unittest.TestCase):
    def test_base_line(self):
        self.assertEqual(PAGE.count("const BASE = 'data/site/poi/';"), 1)      # economic 的 GitHub Pages 備援站靠這個相對路徑
        self.assertIsNone(re.search(r"https://[\w.-]+\.workers\.dev", PAGE))   # 網址不寫在檔案裡

    @unittest.skipUnless(NODE, "沒有 node")
    def test_site_base(self):
        cases = [["map.abc.workers.dev", "data/site/poi/"], ["", "data/site/poi/"], ["x.github.io", "data/site/poi/"],
                 ["map.abc.workers.dev", "https://e.example/poi/"], ["map.abc.workers.dev.evil.com", "data/site/poi/"], ["map.a.b.workers.dev", "data/site/poi/"]]
        self.assertEqual(run_js("eco-site", "return C.map(c=>siteBase(c[0],c[1]))", C=cases),
                         ["https://eco-data.abc.workers.dev/poi/", "data/site/poi/", "data/site/poi/", "https://e.example/poi/", "data/site/poi/", "data/site/poi/"])

    @unittest.skipUnless(NODE, "沒有 node")
    def test_map_site(self):   # 本機開檔產生分享連結：從資料來源推出 map 站
        cases = ["https://eco-data.abc.workers.dev/poi/", "https://e.example/poi/", "../economic/data/site/poi/", "", "https://eco-data.abc.workers.dev.evil.com/poi/"]
        self.assertEqual(run_js("eco-site", "return C.map(mapSite)", C=cases), ["https://map.abc.workers.dev/", "", "", "", ""])


if __name__ == "__main__":
    unittest.main()
