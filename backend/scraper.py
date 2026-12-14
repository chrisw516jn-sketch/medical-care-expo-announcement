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
    "高雄展覽館": {"address": "高雄市前鎮區成功二路39號", "lat": "22.6090", "lng": "120.3000"},
    "台中世貿中心": {"address": "台中市西屯區臺灣大道四段1617號", "lat": "24.1830", "lng": "120.6410"},
    "Las Vegas": {"address": "Las Vegas Convention Center", "lat": "36.1280", "lng": "-115.1530"},
    "Düsseldorf": {"address": "Messe Düsseldorf", "lat": "51.2580", "lng": "6.7490"},
    "Dubai": {"address": "Dubai World Trade Centre", "lat": "25.2280", "lng": "55.2860"},
    "Tokyo": {"address": "Tokyo Big Sight", "lat": "35.6300", "lng": "139.7930"},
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
        # 國內重要展覽
        {
            "title": "ATLife 臺灣輔具暨長期照護大展",
            "start_date": datetime(2027, 5, 13).date(),
            "end_date": datetime(2027, 5, 16).date(),
            "location": "南港展覽館一館",
            "category": "輔具",
            "source": "官方",
            "url": "https://www.chanchao.com.tw/ATLife/",
            "description": "全台最大輔具與長照雙主題展覽。",
            "exhibitors": '["光星", "優能福祉", "上和勤", "台灣平安夜", "元健助聽器"]'
        },
        {
            "title": "台北國際照顧博覽會 (Cares Expo Taipei)",
            "start_date": datetime(2027, 9, 30).date(),
            "end_date": datetime(2027, 10, 2).date(),
            "location": "南港展覽館一館",
            "category": "長照",
            "source": "官方",
            "url": "https://www.caresexpo.com/",
            "description": "聚焦長期照顧與照顧科技。",
            "exhibitors": '["長照機構", "居家服務業者"]'
        },
        {
            "title": "台灣醫療科技展 (Healthcare+ Expo Taiwan)",
            "start_date": datetime(2026, 12, 3).date(),
            "end_date": datetime(2026, 12, 6).date(),
            "location": "南港展覽館一館",
            "category": "智慧醫療",
            "source": "官方",
            "url": "https://www.taiwan-healthcare.org/",
            "description": "聚焦智慧醫療與精準醫療。",
            "exhibitors": '["台大醫院", "長庚醫院", "北醫附醫"]'
        },
        {
            "title": "Medical Taiwan 台灣醫療暨健康照護展",
            "start_date": datetime(2026, 6, 25).date(),
            "end_date": datetime(2026, 6, 27).date(),
            "location": "世貿一館",
            "category": "智慧醫療",
            "source": "官方",
            "url": "https://www.medicaltaiwan.com.tw/",
            "description": "創新長照與智慧醫療展覽。",
            "exhibitors": '["醫材廠商", "智慧照護設備商"]'
        },
        # 國內其他地區
        {
            "title": "高雄國際醫療器材展",
            "start_date": datetime(2027, 4, 15).date(),
            "end_date": datetime(2027, 4, 17).date(),
            "location": "高雄展覽館",
            "category": "智慧醫療",
            "source": "官方",
            "url": "https://www.kecc.com.tw/",
            "description": "南台灣重要醫療器材與健康照護展覽。",
            "exhibitors": '["南部醫材廠商"]'
        },
        {
            "title": "台中長照與樂齡生活展",
            "start_date": datetime(2027, 6, 10).date(),
            "end_date": datetime(2027, 6, 12).date(),
            "location": "台中世貿中心",
            "category": "長照",
            "source": "官方",
            "url": "",
            "description": "中部地區長照與樂齡相關展覽。",
            "exhibitors": '["中部長照機構"]'
        },
        # 國外重要展覽
        {
            "title": "CES Healthcare (USA)",
            "start_date": datetime(2027, 1, 9).date(),
            "end_date": datetime(2027, 1, 12).date(),
            "location": "Las Vegas, USA",
            "category": "智慧醫療",
            "source": "國際",
            "url": "https://www.ces.tech/",
            "description": "全球消費電子展中的健康醫療科技專區。",
            "exhibitors": '["全球健康科技廠商"]'
        },
        {
            "title": "Medica Düsseldorf (Germany)",
            "start_date": datetime(2026, 11, 16).date(),
            "end_date": datetime(2026, 11, 19).date(),
            "location": "Düsseldorf, Germany",
            "category": "智慧醫療",
            "source": "國際",
            "url": "https://www.medica.de/",
            "description": "全球最大醫療器材與健康照護展覽。",
            "exhibitors": '["全球醫材大廠"]'
        },
        {
            "title": "Arab Health (Dubai)",
            "start_date": datetime(2027, 1, 27).date(),
            "end_date": datetime(2027, 1, 30).date(),
            "location": "Dubai, UAE",
            "category": "智慧醫療",
            "source": "國際",
            "url": "https://www.arabhealthonline.com/",
            "description": "中東最大醫療展覽，涵蓋智慧醫療與長照。",
            "exhibitors": '["國際醫材與照護廠商"]'
        },
        {
            "title": "Aging Japan / Care Show Japan",
            "start_date": datetime(2027, 4, 21).date(),
            "end_date": datetime(2027, 4, 23).date(),
            "location": "Tokyo, Japan",
            "category": "長照",
            "source": "國際",
            "url": "https://www.aging-japan.com/",
            "description": "日本重要高齡與長期照護展覽。",
            "exhibitors": '["日本長照與輔具廠商"]'
        },
        {
            "title": "REHACARE Düsseldorf",
            "start_date": datetime(2026, 9, 30).date(),
            "end_date": datetime(2026, 10, 3).date(),
            "location": "Düsseldorf, Germany",
            "category": "輔具",
            "source": "國際",
            "url": "https://www.rehacare.de/",
            "description": "全球重要輔具與復健展覽。",
            "exhibitors": '["國際輔具廠商"]'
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
