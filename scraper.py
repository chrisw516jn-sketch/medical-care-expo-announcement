#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
醫療照護相關展覽自動化爬蟲
資料來源：
- 台北世貿中心檔期表: https://www.twtc.org.tw/exhibition
- 南港展覽館: https://www.tainex.com.tw/event

聚焦關鍵字：輔具、長照、遠距醫療、智慧醫療、醫療、照護、健康、care、medical、healthcare、assistive 等
輸出：更新 data.json（符合前端格式）
"""

import json
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8"
}

KEYWORDS = [
    "輔具", "長照", "遠距", "智慧醫療", "醫療", "照護", "健康", "照顧",
    "care", "medical", "healthcare", "assistive", "rehab", "elderly", "aging"
]

CATEGORY_MAP = {
    "輔具": ["輔具", "assistive", "rehab"],
    "長照": ["長照", "照護", "照顧", "care", "elderly", "aging"],
    "遠距醫療": ["遠距", "tele", "remote"],
    "智慧醫療": ["智慧醫療", "智慧", "ai", "smart", "digital"]
}

def classify_categories(name: str, desc: str = "") -> List[str]:
    text = (name + " " + desc).lower()
    cats = set()
    for cat, kws in CATEGORY_MAP.items():
        if any(kw.lower() in text for kw in kws):
            cats.add(cat)
    if not cats and any(kw.lower() in text for kw in ["醫療", "medical", "healthcare", "健康"]):
        cats.add("智慧醫療")  # fallback
    return list(cats) if cats else ["其他"]

def parse_date_range(date_str: str) -> tuple:
    """嘗試解析 '10/01 ~ 10/03' 或類似格式，回傳 ISO 日期（假設當年或下年）"""
    try:
        # 簡易解析
        match = re.search(r'(\d{1,2})/(\d{1,2}).*?(\d{1,2})/(\d{1,2})', date_str)
        if match:
            sm, sd, em, ed = map(int, match.groups())
            year = datetime.now().year
            # 若月份已過，可能是明年
            if sm < datetime.now().month:
                year += 1
            start = f"{year}-{sm:02d}-{sd:02d}"
            end = f"{year}-{em:02d}-{ed:02d}"
            return start, end
    except:
        pass
    return "", ""

def scrape_twtc() -> List[Dict]:
    url = "https://www.twtc.org.tw/exhibition"
    events = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.encoding = 'utf-8'
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # 找表格列
        for row in soup.select('table tr, tr'):
            cells = row.find_all(['td', 'th'])
            if len(cells) < 4:
                continue
            texts = [c.get_text(strip=True) for c in cells]
            date_str = texts[0]
            name = texts[1].replace('more', '').strip()
            organizer = texts[2] if len(texts) > 2 else ""
            venue = texts[-1]
            
            if not name or len(name) < 4:
                continue
                
            full_text = " ".join(texts).lower()
            if not any(kw.lower() in full_text for kw in KEYWORDS):
                continue  # 只保留相關展覽
                
            start, end = parse_date_range(date_str)
            location = "國內"
            if "南港" in venue:
                venue_full = f"台北南港展覽館 {venue}"
            else:
                venue_full = f"台北世貿中心 {venue}"
                
            events.append({
                "name": name,
                "startDate": start or "待定",
                "endDate": end or "待定",
                "venue": venue_full,
                "location": location,
                "categories": classify_categories(name, organizer),
                "organizer": organizer,
                "description": f"來源自世貿中心檔期表。{organizer}",
                "source": "台北世貿中心 (TWTC)",
                "link": url
            })
        print(f"TWTC 抓取到 {len(events)} 筆相關展覽")
    except Exception as e:
        print(f"TWTC 爬取錯誤: {e}")
    return events

def scrape_tainex() -> List[Dict]:
    url = "https://www.tainex.com.tw/event"
    events = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.encoding = 'utf-8'
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # 嘗試多種可能的選擇器（依實際調整）
        items = soup.select('.event-item, .list-item, article, .card, [class*="event"]')
        if not items:
            # fallback: 從文字中找
            text = soup.get_text()
            # 簡易正則抓日期+名稱
            pattern = r'(\d{4}[/\-]\d{1,2}[/\-]\d{1,2}.*?(?:展|會))'
            matches = re.findall(pattern, text)
            for m in matches[:20]:
                if any(kw.lower() in m.lower() for kw in KEYWORDS):
                    events.append({
                        "name": m.strip()[:80],
                        "startDate": "待定",
                        "endDate": "待定",
                        "venue": "台北南港展覽館",
                        "location": "國內",
                        "categories": classify_categories(m),
                        "organizer": "待查",
                        "description": "來源自南港展覽館活動頁",
                        "source": "南港展覽館 (TaiNEX)",
                        "link": url
                    })
        else:
            for item in items:
                text = item.get_text(strip=True)
                if any(kw.lower() in text.lower() for kw in KEYWORDS) and len(text) > 10:
                    events.append({
                        "name": text[:100],
                        "startDate": "待定",
                        "endDate": "待定",
                        "venue": "台北南港展覽館",
                        "location": "國內",
                        "categories": classify_categories(text),
                        "organizer": "待查",
                        "description": text[:150],
                        "source": "南港展覽館 (TaiNEX)",
                        "link": url
                    })
        print(f"TaiNEX 抓取到 {len(events)} 筆相關展覽")
    except Exception as e:
        print(f"TaiNEX 爬取錯誤: {e}")
    return events

def add_static_international() -> List[Dict]:
    """補充已知國際相關展覽（可手動維護或後續擴充）"""
    return [
        {
            "name": "MEDICA 2026 (德國杜塞道夫國際醫療展)",
            "startDate": "2026-11-16",
            "endDate": "2026-11-19",
            "venue": "德國杜塞道夫展覽中心",
            "location": "國外",
            "categories": ["智慧醫療", "遠距醫療", "輔具"],
            "organizer": "Messe Düsseldorf",
            "description": "全球最大醫療器材與技術展覽之一。",
            "source": "國際固定補充",
            "link": "https://www.medica.de/"
        },
        {
            "name": "Arab Health 2027",
            "startDate": "2027-01-25",
            "endDate": "2027-01-28",
            "venue": "杜拜世界貿易中心",
            "location": "國外",
            "categories": ["智慧醫療", "遠距醫療"],
            "organizer": "Informa Markets",
            "description": "中東最大醫療展覽。",
            "source": "國際固定補充",
            "link": "https://www.arabhealthonline.com/"
        }
    ]

def main():
    all_events = []
    all_events.extend(scrape_twtc())
    all_events.extend(scrape_tainex())
    all_events.extend(add_static_international())
    
    # 去重（依名稱）
    seen = set()
    unique = []
    for e in all_events:
        key = e["name"][:30]
        if key not in seen:
            seen.add(key)
            unique.append(e)
    
    # 加上 id
    for i, e in enumerate(unique, 1):
        e["id"] = i
    
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(unique, f, ensure_ascii=False, indent=2)
    
    print(f"完成！共更新 {len(unique)} 筆展覽至 data.json")

if __name__ == "__main__":
    main()
