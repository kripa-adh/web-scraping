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

# Target URL
url = "https://www.thehimalayantimes.com"

# Fetch the homepage
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

# Extract news links
news_links = soup.find_all("a", href=True)

news_paths = []
for link in news_links:
    href = link["href"]
    if "/nepal/" in href or "/world/" in href or "/business/" in href:
        if href.startswith("http"):
            news_paths.append(href)
        else:
            news_paths.append(url + href)

# Remove duplicates
news_paths = list(set(news_paths))

print("News links found:", len(news_paths))

# Visit articles
articles_data = []

for article_url in news_paths[:5]:  # limit for testing
    article_response = requests.get(article_url, headers=headers)
    article_soup = BeautifulSoup(article_response.text, "html.parser")

    # Title
    title_tag = article_soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else None

    # Author
    author_tag = article_soup.find("span", class_="author")
    author = author_tag.get_text(strip=True) if author_tag else None

    # Date
    date_tag = article_soup.find("time")
    published_date = date_tag.get_text(strip=True) if date_tag else None

    # Content
    content_section = article_soup.find("div", class_="story-content")
    content = ""
    if content_section:
        paragraphs = content_section.find_all("p")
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
file_name = "himalayan_times.txt"
with open(file_name, "a", encoding="utf-8") as f:
    json.dump(articles_data, f, indent=4, ensure_ascii=False)
