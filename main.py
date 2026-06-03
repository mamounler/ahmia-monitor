from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote
import json
from datetime import datetime
import time

ONION = "http://juhanurmihxlp77nkq76byazcldy2hlmovfu2epvl5ankdibsot4csyd.onion/"

queries = input("Search: ").split(",")
queries = [q.strip() for q in queries if q.strip()]

with open("config/keywords.json", "r", encoding="utf-8") as f:
    keywords = json.load(f)

options = Options()
options.set_preference("network.proxy.type", 1)
options.set_preference("network.proxy.socks", "127.0.0.1")
options.set_preference("network.proxy.socks_port", 9050)
options.set_preference("network.proxy.socks_remote_dns", True)

driver = webdriver.Firefox(options=options)

data = {
    "scraped_at": datetime.now().isoformat(),
    "source": "Ahmia",
    "queries": queries,
    "results": []
}

seen = set()

for query in queries:
    driver.get(ONION)
    time.sleep(8)
    box = driver.find_element(By.NAME, "q")
    box.send_keys(query)
    box.send_keys(Keys.RETURN)
    time.sleep(10)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    results = soup.select("li.result")

    for r in results:
        title_tag = r.select_one("h4 a")
        desc_tag = r.select_one("p")
        if not title_tag:
            continue

        raw_url = title_tag.get("href", "")
        if "redirect_url=" in raw_url:
            real_url = unquote(parse_qs(urlparse(raw_url).query).get("redirect_url", [""])[0])
        else:
            real_url = raw_url

        onion = urlparse(real_url).netloc
        if onion in seen:
            continue
        seen.add(onion)

        data["results"].append({
            "query": query,
            "title": title_tag.get_text(strip=True),
            "onion": onion,
            "url": real_url,
            "description": desc_tag.get_text(strip=True) if desc_tag else ""
        })

driver.quit()

alerts = []
for item in data["results"]:
    text = (item["title"] + " " + item["description"]).lower()
    for category, config in keywords.items():
        for term in config["terms"]:
            if term.lower().strip() in text:
                alerts.append({
                    "detected_at": datetime.now().isoformat(),
                    "category": category,
                    "severity": config["severity"],
                    "keyword": term.strip(),
                    "title": item["title"],
                    "onion": item["onion"],
                    "url": item["url"]
                })
                break

with open("data/results.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

with open("data/alerts.json", "w", encoding="utf-8") as f:
    json.dump(alerts, f, indent=2, ensure_ascii=False)

print(f"{len(data['results'])} results, {len(alerts)} alerts")