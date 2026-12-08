import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
from dateutil import parser as date_parser

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

KEYWORDS = [
    "輔具", "長照", "遠距", "遠距醫療", "智慧醫療", "智慧健康", "照顧", "醫療",
    "生醫", "生技", "復健", "居家", "銀髮", "高齡", "照護", "健康", "醫材",
    "assistive", "long-term", "telemedicine", "smart health", "healthcare", "medical"
]

def is_relevant(text):
    if not text:
        return False
    text = text.lower()
    return any(k.lower() in text for k in KEYWORDS)

def parse_date_range(date_str):
    try:
        # Handle formats like 2026/12/03-2026/12/06 or 10/01 ~ 10/03
        date_str = date_str.replace("~", "-").replace("～", "-").strip()
        parts = re.split(r"[-~～]", date_str)
        if len(parts) >= 2:
            start = date_parser.parse(parts[0].strip(), fuzzy=True)
            end = date_parser.parse(parts[1].strip(), fuzzy=True)
            if end.year < 2000:
                end = end.replace(year=start.year)
            return start.date(), end.date()
        else:
            d = date_parser.parse(date_str, fuzzy=True).date()
            return d, d
    except Exception:
        return None, None

def scrape_tainex():
    url = "https://www.tainex.com.tw/event"
    exhibitions = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        # Adjust selectors based on actual page structure
        items = soup.select(".event-item, .exhibition-item, .card, .list-item, article") or soup.find_all(["div", "li"], class_=re.compile(r"event|exhibition|item", re.I))
        for item in items[:30]:
            title_el = item.find(["h2", "h3", "h4", "a", ".title"])
            title = title_el.get_text(strip=True) if title_el else ""
            if not is_relevant(title):
                continue
            date_el = item.find(string=re.compile(r"\d{4}|\d{1,2}/\d{1,2}"))
            date_text = date_el.strip() if date_el else ""
            loc_el = item.find(string=re.compile(r"館|展場|南港"))
            location = loc_el.strip() if loc_el else "南港展覽館"
            start, end = parse_date_range(date_text)
            if title and start:
                exhibitions.append({
                    "title": title,
                    "start_date": start,
                    "end_date": end or start,
                    "location": location,
                    "category": classify_category(title),
                    "source": "TaiNEX",
                    "url": url
                })
    except Exception as e:
        print(f"TaiNEX scrape error: {e}")
    return exhibitions

def scrape_twtc():
    url = "https://www.twtc.org.tw/exhibition"
    exhibitions = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        rows = soup.select("tr, .exhibition-row, .item") or soup.find_all("tr")
        for row in rows[:40]:
            texts = [td.get_text(strip=True) for td in row.find_all(["td", "div", "span"])]
            if len(texts) < 2:
                continue
            title = texts[1] if len(texts) > 1 else texts[0]
            if not is_relevant(title):
                continue
            date_text = texts[0] if re.search(r"\d", texts[0]) else ""
            location = texts[-1] if texts else "世貿"
            start, end = parse_date_range(date_text)
            if title and start:
                exhibitions.append({
                    "title": title,
                    "start_date": start,
                    "end_date": end or start,
                    "location": location,
                    "category": classify_category(title),
                    "source": "TWTC",
                    "url": url
                })
    except Exception as e:
        print(f"TWTC scrape error: {e}")
    return exhibitions

def classify_category(title):
    title = title.lower()
    if any(k in title for k in ["輔具", "assistive", "復健"]):
        return "輔具"
    if any(k in title for k in ["長照", "照顧", "照護", "銀髮", "高齡", "long-term"]):
        return "長照"
    if any(k in title for k in ["遠距", "telemedicine", "遠距醫療"]):
        return "遠距醫療"
    if any(k in title for k in ["智慧", "smart", "智慧醫療", "智慧健康"]):
        return "智慧醫療"
    return "智慧醫療"

def scrape_all():
    results = []
    results.extend(scrape_tainex())
    results.extend(scrape_twtc())
    # Deduplicate by title
    seen = set()
    unique = []
    for ex in results:
        if ex["title"] not in seen:
            seen.add(ex["title"])
            unique.append(ex)
    return unique
