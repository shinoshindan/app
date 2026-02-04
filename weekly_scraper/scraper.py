import requests
from bs4 import BeautifulSoup
from datetime import datetime


def scrape_headings(url, heading_tags=None):
    """指定URLからHTMLの見出しタグ(h1-h6)を収集する"""
    if heading_tags is None:
        heading_tags = ["h1", "h2", "h3", "h4", "h5", "h6"]

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    response.encoding = response.apparent_encoding

    soup = BeautifulSoup(response.text, "html.parser")

    headings = []
    for tag in soup.find_all(heading_tags):
        text = tag.get_text(strip=True)
        if not text:
            continue
        headings.append({
            "tag": tag.name,
            "text": text,
            "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source_url": url,
        })

    return headings
