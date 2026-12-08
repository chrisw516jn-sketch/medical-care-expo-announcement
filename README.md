# 醫療照護展覽公告平台（完整自動化版）

專注輔具、長照、遠距醫療、智慧醫療相關展覽（國內外）。  
資料來源：南港展覽館 (TaiNEX) + 台北世貿中心 (TWTC)。

## 功能
- 篩選：類別、國內/國外、關鍵字搜尋、日期排序
- **完全自動化更新**：每天自動爬蟲更新 `data.json`，無需手動

## 快速部署到 GitHub Pages（推薦）

1. **建立 GitHub 儲存庫**
   - 到 https://github.com/new 建立公開 repo（例如 `medical-expo-announcement`）

2. **上傳檔案**
   - 將本資料夾所有檔案（包含 `.github` 資料夾）上傳到 repo 根目錄
   - 或用 Git：
     ```bash
     git init
     git add .
     git commit -m "Initial commit"
     git remote add origin https://github.com/你的帳號/repo名稱.git
     git push -u origin main
     ```

3. **啟用 GitHub Pages**
   - 進入 repo → Settings → Pages
   - Source 選 `Deploy from a branch`
   - Branch 選 `main` / `/ (root)`
   - Save 後約 1-2 分鐘即可上線（網址會顯示在 Settings 頁）

4. **確認自動化**
   - Actions 分頁會每天自動執行爬蟲
   - 若有新展覽，會自動 commit 更新 `data.json`
   - 網站會即時反映（GitHub Pages 自動重新部署）

## 本地測試
```bash
pip install -r requirements.txt
python scraper.py          # 產生最新 data.json
# 然後用瀏覽器開啟 index.html
```

## 注意事項
- 爬蟲依官方網站結構調整，若網站改版可能需微調 `scraper.py` 中的選擇器
- 國際展覽目前為固定補充（可自行擴充）
- 建議定期檢查 Actions 執行紀錄

## 檔案說明
- `index.html` / `styles.css` / `script.js`：前端網站
- `data.json`：展覽資料（由爬蟲自動更新）
- `scraper.py`：自動化爬蟲
- `.github/workflows/update-exhibitions.yml`：每日自動更新腳本
- `requirements.txt`：Python 依賴

部署完成後，網站會持續自動更新，無需手動維護！
