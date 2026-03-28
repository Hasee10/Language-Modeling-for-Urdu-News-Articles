import requests
from bs4 import BeautifulSoup
import time
import json
import random

BASE_URL = "https://www.bbc.com"
SEED_URLS = [
    "https://www.bbc.com/urdu",
    "https://www.bbc.com/urdu/topics/cjgn7n9zzq7t", 
    "https://www.bbc.com/urdu/topics/cw57v2pmll9t", 
    "https://www.bbc.com/urdu/topics/c340q0p2585t", 
    "https://www.bbc.com/urdu/topics/ckdxnx900n5t", 
    "https://www.bbc.com/urdu/topics/c40379e2ymxt", 
    "https://www.bbc.com/urdu/topics/cl8l9mveql2t", 
]

TARGET_COUNT = 300
OUTPUT_FILE = "bbc_urdu_data.json"

def get_soup(url):
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        if response.status_code == 200:
            return BeautifulSoup(response.content, 'html.parser')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
    return None

def collect_article_urls():
    collected_urls = set()
    to_visit = SEED_URLS.copy()
    visited_pages = set()

    print("Starting URL collection...")
        
    for url in to_visit:
        if len(collected_urls) >= TARGET_COUNT:
            break
            
        print(f"Scanning page: {url}")
        soup = get_soup(url)
        if not soup:
            continue
            
        links = soup.find_all('a', href=True)
        for link in links:
            href = link['href']
            
            if '/urdu/articles/' in href:
                full_url = href if href.startswith('http') else BASE_URL + href
                collected_urls.add(full_url)
    
    print(f"Initial pass collected {len(collected_urls)} URLs.")
    
    if len(collected_urls) < TARGET_COUNT:
        print("Not enough URLs, mining related links from articles...")
        
        potential_sources = list(collected_urls)
        
        for url in potential_sources:
            if len(collected_urls) >= TARGET_COUNT:
                break           
            if url in visited_pages:
                continue
            soup = get_soup(url)
            visited_pages.add(url)
            if not soup:
                continue
                
            links = soup.find_all('a', href=True)
            for link in links:
                href = link['href']
                if '/urdu/articles/' in href:
                    full_url = href if href.startswith('http') else BASE_URL + href
                    if full_url not in collected_urls:
                        collected_urls.add(full_url)
                        if len(collected_urls) % 10 == 0:
                            print(f"Count: {len(collected_urls)}")
                        if len(collected_urls) >= TARGET_COUNT:
                            break
    
    print(f"Detailed collection finished. Total unique URLs: {len(collected_urls)}")
    return list(collected_urls)[:TARGET_COUNT] 

def scrape_article(url):
    soup = get_soup(url)
    if not soup:
        return None

    article_data = {
        "url": url,
        "title": "",
        "date": "",
        "category": "",
        "body": ""
    }
    title_tag = soup.find('h1')
    if title_tag:
        article_data['title'] = title_tag.get_text(strip=True)
    time_tag = soup.find('time')
    if time_tag:
        article_data['date'] = time_tag.get('datetime', '') if time_tag.has_attr('datetime') else time_tag.get_text(strip=True)
    main_content = soup.find('main')
    if not main_content:
        main_content = soup.find('article')
    if main_content:
        for junk in main_content.find_all(['nav', 'footer', 'aside', 'script', 'style']):
            junk.decompose()
        paragraphs = main_content.find_all('p')
        body_text = []
        for p in paragraphs:
            text = p.get_text(strip=True)
            
            if len(text) > 10: 
                body_text.append(text)
        
        article_data['body'] = "\n".join(body_text)
    meta_section = soup.find('meta', property='article:section')
    if meta_section:
        article_data['category'] = meta_section.get('content')
    else:
        pass
    return article_data

def main():
    urls = collect_article_urls()
    print(f"Collected {len(urls)} URLs. Starting scraping...")
    
    results = []
    failed = 0
    
    for i, url in enumerate(urls):
        print(f"[{i+1}/{len(urls)}] Scraping: {url}")
        data = scrape_article(url)
        if data and data['body']:
            results.append(data)
        else:
            print("Failed to extract content or empty body.")
            failed += 1
    print(f"Scraping complete. Successfully Scraped: {len(results)}, Failed: {failed}")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    print(f"Saved data to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
