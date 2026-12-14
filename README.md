# 醫療照護展覽公告系統

自動更新的輔具、長照、遠距醫療、智慧醫療展覽公告網站。

資料來源包含南港展覽館（TaiNEX）、台北世貿中心（TWTC），以及國內外相關重要展覽。

## 功能

- 自動從官網抓取相關展覽資訊
- 卡片式呈現，點擊可查看詳細資訊與場館地圖
- 分類篩選（輔具、長照、遠距醫療、智慧醫療）
- 後台管理與手動觸發更新
- 部署於 Render

## 技術

- **後端**：FastAPI
- **資料庫**：SQLite
- **前端**：Bootstrap 5
- **爬蟲**：requests + BeautifulSoup

## 預設帳號

- 帳號：`admin`
- 密碼：`admin123`

## 部署

已部署於 Render：  
https://medical-care-expo-announcement.onrender.com

## 本地開發

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
