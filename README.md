# 醫療照護展覽公告系統（完整版）

完整後端系統，包含使用者登入、權限管理、資料庫儲存、後台管理。

## 功能
- 使用者註冊 / 登入
- 管理員後台：新增 / 編輯 / 刪除展覽
- 資料庫儲存（SQLite）
- 前端搜尋、類別篩選、地點篩選、排序
- 可部署到 Render

## 本地執行
```bash
cd exhibition-system
pip install -r requirements.txt
python app.py
```
打開 http://localhost:5000

預設管理員：`admin` / `admin123`

## 部署到 Render
1. 把整個 `exhibition-system` 資料夾推到 GitHub 新儲存庫
2. 到 [Render](https://render.com) 建立新 **Web Service**
3. 連接你的 GitHub 儲存庫
4. 設定：
   - Runtime: Python
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
5. 環境變數（選填）：
   - `SECRET_KEY`：隨便一長串隨機字串
6. Deploy

部署完成後即可使用。

## 注意
- 目前使用 SQLite，Render 免費方案重啟會重置資料庫（可升級使用 Render PostgreSQL）
- 自動爬蟲功能可之後再整合
