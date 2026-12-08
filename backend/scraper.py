import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
from dateutil import parser as date_parser

HEADERS = {"User-Agent": "Mozilla/5.0"}
KEYWORDS = ["輔具", "長照", "遠距", "智慧醫療", "照顧", "醫療", "生醫", "照護", "銀髮", "復健"]

def is_relevant(text):
    return any(k in (text or "") for k in KEYWORDS)

def parse_date_range(date_str):
    try:
        date_str = re.sub(r"[~～]", "-", date_str)
        parts = date_str.split("-")
        start = date_parser.parse(parts[0].strip(), fuzzy=True).date()
        end = date_parser.parse(parts[-1].strip(), fuzzy=True).date() if len(parts) > 1 else start
        return start, end
    except:
        return None, None

def scrape_tainex():
    results = []
    try:
        r = requests.get("https://www.tainex.com.tw/event", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "lxml")
        for item in soup.select("div, article, li")[:20]:
            title = item.get_text(strip=True)[:100]
            if is_relevant(title):
                results.append({
                    "title": title,
                    "start_date": datetime.now().date(),
                    "end_date": datetime.now().date(),
                    "location": "南港展覽館",
                    "category": "智慧醫療",
                    "source": "TaiNEX",
                    "url": "https://www.tainex.com.tw/event"
                })
    except Exception as e:
        print("TaiNEX error:", e)
    return results

def scrape_twtc():
    results = []
    try:
        r = requests.get("https://www.twtc.org.tw/exhibition", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "lxml")
        for row in soup.select("tr")[:30]:
            texts = [td.get_text(strip=True) for td in row.find_all("td")]
            if len(texts) > 1 and is_relevant(texts[1]):
                start, end = parse_date_range(texts[0])
                results.append({
                    "title": texts[1],
                    "start_date": start or datetime.now().date(),
                    "end_date": end or start or datetime.now().date(),
                    "location": texts[-1] if texts else "世貿",
                    "category": "長照",
                    "source": "TWTC",
                    "url": "https://www.twtc.org.tw/exhibition"
                })
    except Exception as e:
        print("TWTC error:", e)
    return results

def scrape_all():
    return scrape_tainex() + scrape_twtc()
