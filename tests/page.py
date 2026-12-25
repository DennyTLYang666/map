"""抽出 index.html 裡的純函式區塊（/* <名稱> … */ 到 /* </名稱> */）用 node 跑。
eco.json 是 eco-data（repo economic）產生的固定資料：品牌、分享目的、學區範例；
由 economic 的 `python -m tests.test_map_contract --write` 更新，不要手改。"""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").read_text(encoding="utf-8")
ECO = json.loads((ROOT / "tests" / "fixtures" / "eco.json").read_text(encoding="utf-8"))
NODE = shutil.which("node")


def core(name):
    return PAGE[PAGE.index("/* <%s>" % name):PAGE.index("/* </%s> */" % name)]


def run_js(name, body, **consts):
    js = core(name) + "".join("\nconst %s=%s;" % (k, json.dumps(v, ensure_ascii=False)) for k, v in consts.items())
    js += "\nprocess.stdout.write(JSON.stringify((()=>{" + body + "})()));"
    out = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True, encoding="utf-8", timeout=30)
    if out.returncode:
        raise AssertionError(out.stderr)
    return json.loads(out.stdout)
