import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Target URL
url = 'https://ekantipur.com/'

# Fetch the page
response = requests.get(url)
soup = BeautifulSoup(response.text, features='html.parser')

# Extract all links
news_links = soup.find_all('a', href=True)

news_paths = []
for each_news in news_links:
    href = each_news['href']
    if href.startswith('/news') and href not in news_paths:
        news_paths.append(href)

news_articles_urls = []
for each_path in news_paths:
    full_url = 'https://ekantipur.com' + each_path
    news_articles_urls.append(full_url)

# Visit news articles and extract title, author, date and content
articles_data = []
for article_url in news_articles_urls:
    article_response = requests.get(article_url)
    article_soup = BeautifulSoup(article_response.text, features='html.parser')

    title_tag = article_soup.find('h1')
    title = title_tag.get_text(strip=True) if title_tag else None

    author_tag = article_soup.find('span', class_='author')
    author = author_tag.get_text(strip=True) if author_tag else None

    date_tag = article_soup.find('time')
    published_date = date_tag.get_text(strip=True) if date_tag else None

    content_section = article_soup.find('div', class_='article-body')
    content = ''
    if content_section:
        paragraphs = content_section.find_all('p')
        content = '\n'.join(p.get_text(strip=True) for p in paragraphs)

    articles_data.append({
        'title': title,
        'author': author,
        'published_date': published_date,
        'content': content,
        'url': article_url,
        'scraped_at': datetime.now().isoformat()
    })

print(articles_data)

file_name = "ekantipur.txt"
with open(file_name, 'a') as f:
    json.dump(articles_data, f, indent=4, ensure_ascii=False)
