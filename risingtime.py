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
url = "https://risingnepaldaily.com/"

# Fetch homepage
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

# Collect news links
news_links = []

# This example finds <a> tags inside sections that are likely headlines
for link in soup.find_all("a", href=True):
    href = link["href"]
    # only include links that look like article pages
    if "/news/" in href:
        # make full URL
        if href.startswith("http"):
            news_links.append(href)
        else:
            news_links.append("https://risingnepaldaily.com" + href)

# dedupe
news_links = list(set(news_links))

print("News links found:", len(news_links))

# Visit and scrape first few articles
articles_data = []
for article_url in news_links[:5]:

    art_resp = requests.get(article_url, headers=headers)
    art_soup = BeautifulSoup(art_resp.text, "html.parser")

    # Title
    title_tag = art_soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else None

    # Published date
    date_tag = art_soup.find("time")
    published_date = date_tag.get_text(strip=True) if date_tag else None

    # Author — some Nepali news sites don’t include explicit author tags
    author_tag = art_soup.find("span", class_="author")
    author = author_tag.get_text(strip=True) if author_tag else None

    # Content — common pattern: paragraphs inside article container
    content = ""
    # try some containers
    possible_containers = [
        art_soup.find("div", class_="single-content"),
        art_soup.find("div", class_="news-details"),
        art_soup.find("div", id="content")
    ]
    for container in possible_containers:
        if container:
            paragraphs = container.find_all("p")
            if paragraphs:
                content = "\n".join(p.get_text(strip=True) for p in paragraphs)
                break

    articles_data.append({
        "title": title,
        "author": author,
        "published_date": published_date,
        "content": content,
        "url": article_url,
        "scraped_at": datetime.now().isoformat()
    })

print(articles_data)

# save
file_name = "risingnepal.txt"
with open(file_name, "a") as f:
    json.dump(articles_data, f, indent=4)

print("Saved to", file_name)
