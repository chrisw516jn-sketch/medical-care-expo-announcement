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

SOURCES = [
    {"name": "TaiNEX", "url": "https://www.tainex.com.tw/event", "location": "南港展覽館"},
    {"name": "TWTC", "url": "https://www.twtc.org.tw/exhibition", "location": "世貿"},
    {"name": "ATLife", "url": "https://www.chanchao.com.tw/ATLife/", "location": "南港展覽館"},
    {"name": "Cares Expo", "url": "https://www.caresexpo.com/", "location": "南港展覽館"},
    {"name": "Medical Taiwan", "url": "https://www.medicaltaiwan.com.tw/", "location": "世貿"},
    {"name": "Healthcare Expo", "url": "https://www.taiwan-healthcare.org/", "location": "南港展覽館"},
]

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
        # Try table rows
        for row in soup.select("tr"):
            texts = [td.get_text(strip=True) for td in row.find_all("td")]
            if len(texts) >= 2 and is_relevant(" ".join(texts)):
                start, end = parse_date_range(texts[0])
                results.append({
                    "title": texts[1][:200],
                    "start_date": start or datetime.now().date(),
                    "end_date": end or start or datetime.now().date(),
                    "location": source["location"],
                    "category": classify(texts[1]),
                    "source": source["name"],
                    "url": source["url"]
                })
        # Try cards / articles
        for item in soup.find_all(["div", "article", "li", "a"], limit=80):
            title = item.get_text(strip=True)[:200]
            if is_relevant(title) and len(title) > 6:
                results.append({
                    "title": title,
                    "start_date": datetime.now().date(),
                    "end_date": datetime.now().date(),
                    "location": source["location"],
                    "category": classify(title),
                    "source": source["name"],
                    "url": source["url"]
                })
    except Exception as e:
        print(f"[{source['name']}] error: {e}")
    return results

def scrape_all():
    all_results = []
    for src in SOURCES:
        all_results.extend(scrape_source(src))
    # Deduplicate by title
    seen = set()
    unique = []
    for ex in all_results:
        key = ex["title"][:80]
        if key not in seen:
            seen.add(key)
            unique.append(ex)
    return unique
