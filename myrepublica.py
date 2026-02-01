import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Browser header
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

# Target homepage
base_url = "https://myrepublica.nagariknetwork.com"

# Fetch homepage
response = requests.get(base_url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

# Collect potential article URLs
news_links = []

# Look for <a> tags that contain /news/ in href
for link in soup.find_all("a", href=True):
    href = link["href"]
    if "/news/" in href:
        # Build full URL if needed
        if href.startswith("http"):
            news_links.append(href)
        else:
            news_links.append(base_url + href)

# Remove duplicates
news_links = list(set(news_links))

print("News links found:", len(news_links))

# Scrape each article
articles_data = []

for article_url in news_links[:5]:  # test first 5 articles
    art_resp = requests.get(article_url, headers=headers)
    art_soup = BeautifulSoup(art_resp.text, "html.parser")

    # Title (usually in <h1>)
    title_tag = art_soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else None

    # Published date (often a time element)
    date_tag = art_soup.find("time")
    published_date = date_tag.get_text(strip=True) if date_tag else None

    # Author — may be in a span with a class like author
    author_tag = art_soup.find("span", class_="author")
    author = author_tag.get_text(strip=True) if author_tag else None

    # Content — paragraphs inside main article section
    content = ""
    container = art_soup.find("div", class_="story-content") or art_soup.find("article")
    if container:
        paragraphs = container.find_all("p")
        content = "\n".join(p.get_text(strip=True) for p in paragraphs)

    articles_data.append({
        "title": title,
        "author": author,
        "published_date": published_date,
        "content": content,
        "url": article_url,
        "scraped_at": datetime.now().isoformat()
    })

print(articles_data)

# Save to file
file_name = "myrepublica.json"
with open(file_name, "a", encoding="utf-8") as f:
    json.dump(articles_data, f, indent=4, ensure_ascii=False)

print("Saved to", file_name)
