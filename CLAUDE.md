# map（小楊機能地圖）

公開的純靜態網頁（只有 `index.html`），可分享給客戶；資料由 `eco-data`（repo `economic`）產生。功能與規則見 `README.md`。

- 部署：推上 `main` → `.github/workflows/deploy-map.yml`（測試過才部署）→ Cloudflare Worker `map`。需要 repo secrets `CLOUDFLARE_API_TOKEN`、`CLOUDFLARE_ACCOUNT_ID`。推之前先問 Denny。
- 不放客戶資料、不放底價、不放 token；分享連結只放案名、座標、目的。
- `const BASE = 'data/site/poi/';` 不要改；workers.dev 網址不寫進檔案（`tests/test_base.py` 會檢查）。
- 分類、情境、品牌、地點來源在 `economic` 改，不在這裡改。沒有資料要標「未收錄」，不可當成「附近沒有」。
- 畫面元素用 DOM 節點建立，不把資料寫進 innerHTML；手機 360／390 px 不可橫向捲動，點擊區 ≥ 44 px。
- 測試：`python -m unittest discover -s tests`（要有 node）。
