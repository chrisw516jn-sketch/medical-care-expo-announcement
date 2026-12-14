import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
from dateutil import parser as date_parser

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

KEYWORDS = [
    "輔具", "長照", "遠距", "遠距醫療", "智慧醫療", "智慧健康", "照顧", "照護",
    "醫療", "生醫", "生技", "復健", "居家", "銀髮", "高齡", "健康", "醫材",
    "assistive", "long-term", "telemedicine", "smart health", "healthcare", "medical",
    "ATLife", "Cares", "Healthcare", "Medical", "樂齡", "失智", "居家照護"
]

# Venue coordinates
VENUES = {
    "南港展覽館": {"address": "台北市南港區經貿二路1號", "lat": "25.0558", "lng": "121.6174"},
    "南港展覽館一館": {"address": "台北市南港區經貿二路1號", "lat": "25.0558", "lng": "121.6174"},
    "世貿": {"address": "台北市信義區信義路五段5號", "lat": "25.0339", "lng": "121.5654"},
    "世貿一館": {"address": "台北市信義區信義路五段5號", "lat": "25.0339", "lng": "121.5654"},
}

def get_venue_info(location):
    for key, info in VENUES.items():
        if key in (location or ""):
            return info
    return {"address": location or "", "lat": "25.0478", "lng": "121.5170"}

def is_relevant(text):
    if not text or len(text) < 4:
        return False
    text_lower = text.lower()
    return any(k.lower() in text_lower for k in KEYWORDS)

def classify(title):
    t = title.lower()
    if any(k in t for k in ["輔具", "assistive", "復健", "atlife"]):
        return "輔具"
    if any(k in t for k in ["長照", "照顧", "照護", "銀髮", "高齡", "cares", "樂齡"]):
        return "長照"
    if any(k in t for k in ["遠距", "telemedicine"]):
        return "遠距醫療"
    return "智慧醫療"

def parse_date_range(date_str):
    try:
        date_str = re.sub(r"[~～]", "-", str(date_str))
        parts = [p.strip() for p in re.split(r"[-~～]", date_str) if p.strip()]
        if not parts:
            return None, None
        start = date_parser.parse(parts[0], fuzzy=True).date()
        end = date_parser.parse(parts[-1], fuzzy=True).date() if len(parts) > 1 else start
        return start, end
    except:
        return None, None

def scrape_source(source):
    results = []
    try:
        r = requests.get(source["url"], headers=HEADERS, timeout=12)
        soup = BeautifulSoup(r.text, "lxml")
        for row in soup.select("tr"):
            texts = [td.get_text(strip=True) for td in row.find_all("td")]
            if len(texts) >= 2 and is_relevant(" ".join(texts)):
                start, end = parse_date_range(texts[0])
                venue = get_venue_info(source["location"])
                results.append({
                    "title": texts[1][:200],
                    "start_date": start or datetime.now().date(),
                    "end_date": end or start or datetime.now().date(),
                    "location": source["location"],
                    "category": classify(texts[1]),
                    "source": source["name"],
                    "url": source["url"],
                    "address": venue["address"],
                    "lat": venue["lat"],
                    "lng": venue["lng"],
                    "description": "自動從官網抓取",
                    "exhibitors": "[]"
                })
        for item in soup.find_all(["div", "article", "li", "a"], limit=80):
            title = item.get_text(strip=True)[:200]
            if is_relevant(title) and len(title) > 6:
                venue = get_venue_info(source["location"])
                results.append({
                    "title": title,
                    "start_date": datetime.now().date(),
                    "end_date": datetime.now().date(),
                    "location": source["location"],
                    "category": classify(title),
                    "source": source["name"],
                    "url": source["url"],
                    "address": venue["address"],
                    "lat": venue["lat"],
                    "lng": venue["lng"],
                    "description": "自動從官網抓取",
                    "exhibitors": "[]"
                })
    except Exception as e:
        print(f"[{source['name']}] error: {e}")
    return results

def get_seed_exhibitions():
    seeds = [
        {
            "title": "ATLife 臺灣輔具暨長期照護大展",
            "start_date": datetime(2027, 5, 13).date(),
            "end_date": datetime(2027, 5, 16).date(),
            "location": "南港展覽館一館",
            "category": "輔具",
            "source": "官方",
            "url": "https://www.chanchao.com.tw/ATLife/",
            "description": "全台最大輔具與長照雙主題展覽，匯聚國內外廠商展示最新輔具與智慧照護方案。",
            "exhibitors": '["光星", "優能福祉", "上和勤", "台灣平安夜", "元健助聽器", "台灣福祉", "成昇", "強生醫療"]'
        },
        {
            "title": "台北國際照顧博覽會 (Cares Expo Taipei)",
            "start_date": datetime(2027, 9, 30).date(),
            "end_date": datetime(2027, 10, 2).date(),
            "location": "南港展覽館一館",
            "category": "長照",
            "source": "官方",
            "url": "https://www.caresexpo.com/",
            "description": "聚焦長期照顧、居家照顧與照顧科技的專業展覽。",
            "exhibitors": '["各類長照機構", "居家服務業者", "照顧科技廠商"]'
        },
        {
            "title": "台灣醫療科技展 (Healthcare+ Expo Taiwan)",
            "start_date": datetime(2026, 12, 3).date(),
            "end_date": datetime(2026, 12, 6).date(),
            "location": "南港展覽館一館",
            "category": "智慧醫療",
            "source": "官方",
            "url": "https://www.taiwan-healthcare.org/",
            "description": "聚焦智慧醫療、精準醫療與全齡健康的大型展覽。",
            "exhibitors": '["台大醫院", "長庚醫院", "北醫附醫", "國泰醫院", "各醫學中心"]'
        },
        {
            "title": "Medical Taiwan 台灣醫療暨健康照護展",
            "start_date": datetime(2026, 6, 25).date(),
            "end_date": datetime(2026, 6, 27).date(),
            "location": "世貿一館",
            "category": "智慧醫療",
            "source": "官方",
            "url": "https://www.medicaltaiwan.com.tw/",
            "description": "以創新長照、智慧醫療及醫材為主軸的專業展覽。",
            "exhibitors": '["國內外醫材廠商", "智慧照護設備商"]'
        },
        {
            "title": "高齡健康產業博覽會",
            "start_date": datetime(2027, 8, 6).date(),
            "end_date": datetime(2027, 8, 8).date(),
            "location": "世貿一館",
            "category": "長照",
            "source": "官方",
            "url": "https://www.taiwan-healthcare.org/hats/",
            "description": "以再青春為主題，展示高齡健康生活相關產品與服務。",
            "exhibitors": '["高齡健康產品業者", "運動健身業者"]'
        }
    ]
    for s in seeds:
        venue = get_venue_info(s["location"])
        s["address"] = venue["address"]
        s["lat"] = venue["lat"]
        s["lng"] = venue["lng"]
    return seeds

SOURCES = [
    {"name": "TaiNEX", "url": "https://www.tainex.com.tw/event", "location": "南港展覽館"},
    {"name": "TWTC", "url": "https://www.twtc.org.tw/exhibition", "location": "世貿"},
    {"name": "ATLife", "url": "https://www.chanchao.com.tw/ATLife/", "location": "南港展覽館"},
    {"name": "Cares Expo", "url": "https://www.caresexpo.com/", "location": "南港展覽館"},
    {"name": "Medical Taiwan", "url": "https://www.medicaltaiwan.com.tw/", "location": "世貿"},
    {"name": "Healthcare Expo", "url": "https://www.taiwan-healthcare.org/", "location": "南港展覽館"},
]

def scrape_all():
    all_results = []
    for src in SOURCES:
        all_results.extend(scrape_source(src))
    all_results.extend(get_seed_exhibitions())
    seen = set()
    unique = []
    for ex in all_results:
        key = ex["title"][:80]
        if key not in seen:
            seen.add(key)
            unique.append(ex)
    return unique
