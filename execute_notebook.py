import json
import os
import requests
from bs4 import BeautifulSoup
import time
import re
import unicodedata
import random
from collections import defaultdict, Counter
import math


BASE_URL = "https://www.bbc.com"
SEED_URLS = [
    "https://www.bbc.com/urdu",
    "https://www.bbc.com/urdu/topics/cjgn7n9zzq7t", 
    "https://www.bbc.com/urdu/topics/cw57v2pmll9t", 
    "https://www.bbc.com/urdu/topics/c340q0p2585t", 
    "https://www.bbc.com/urdu/topics/ckdxnx900n5t", 
    "https://www.bbc.com/urdu/topics/c40379e2ymxt"
]
TARGET_COUNT = 300
JSON_FILE = "bbc_urdu_data.json"
METADATA_FILE = "Metadata.json"
RAW_FILE = "raw.txt"
CLEANED_FILE = "cleaned.txt"


def get_soup(url):
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        if response.status_code == 200:
            return BeautifulSoup(response.content, 'html.parser')
    except Exception as e:
        print(f"Error: {e}")
    return None

def scrape_data():
    if os.path.exists(JSON_FILE):
        print("Data already scraped (JSON found). Loading...")
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
            
    collected_urls = set()
    
    for seed in SEED_URLS:
        if len(collected_urls) >= TARGET_COUNT: break
        soup = get_soup(seed)
        if soup:
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/urdu/articles/' in href:
                    full = href if href.startswith('http') else BASE_URL + href
                    collected_urls.add(full)
    
    
    articles = []
    print(f"Scraping {len(collected_urls)} URLs...")
    for i, url in enumerate(list(collected_urls)[:TARGET_COUNT]):
        soup = get_soup(url)
        if not soup: continue
        
        data = {"url": url, "body": "", "title": "", "date": "", "category": ""}
        
        h1 = soup.find('h1')
        if h1: data['title'] = h1.get_text(strip=True)
        
        time_tag = soup.find('time')
        if time_tag: data['date'] = time_tag.get('datetime', '')
        
        main = soup.find('main') or soup.find('article')
        if main:
            for junk in main.find_all(['nav', 'footer', 'script']): junk.decompose()
            data['body'] = "\n".join([p.get_text(strip=True) for p in main.find_all('p')])
        
        if data['body']:
            articles.append(data)
            
    with open(JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(articles, f, ensure_ascii=False)
    return articles

scraped_data = scrape_data()


metadata = {}
for i, art in enumerate(scraped_data, 1):
    metadata[str(i)] = {
        "title": art['title'],
        "date": art['date'],
        "category": art['category'],
        "url": art['url']
    }
    
with open(METADATA_FILE, 'w', encoding='utf-8') as f:
    json.dump(metadata, f, ensure_ascii=False, indent=4)
print("Metadata saved.")


with open(JSON_FILE, 'r', encoding='utf-8') as f:
    data = json.load(f)

with open(RAW_FILE, 'w', encoding='utf-8') as f:
    for i, art in enumerate(data, 1):
        f.write(f"ID: {i}\n{art['body']}\n\n--------------------------------------------------\n")
print("raw.txt saved.")


DIACRITICS = ['َ', 'ِ', 'ُ', 'ً', 'ٍ', 'ٌ', 'ْ', 'ّ']
SUFFIXES = ['وں', 'یں', 'ات', 'نا', 'گی', 'ی', 'ے']
LEMMA_MAP = {
    'لڑکیاں': 'لڑکی', 'لڑکے': 'لڑکا', 'کتابیں': 'کتاب', 'باتیں': 'بات', 
    'خبریں': 'خبر', 'آنکھیں': 'آنکھ', 'عورتیں': 'عورت', 'بچوں': 'بچہ', 
    'بچے': 'بچہ', 'ہوئی': 'ہوا', 'تھیں': 'تھا', 'گئیں': 'گیا', 'سکتی': 'سکتا', 'کرتی': 'کرتا', 'جاتی': 'جاتا', 'آتی': 'آتا'
}

def lemmatize_word_func(word):
    return LEMMA_MAP.get(word, word)

def stem_word_func(word):
    if word == '<NUM>': return word
    for suffix in SUFFIXES:
        if word.endswith(suffix) and len(word) > len(suffix):
            return word[:-len(suffix)]
    return word

def tokenize_func(text):
    text = re.sub(r'[0-9۰-۹]+', ' <NUM> ', text)
    text = re.sub(r'([۔؟!])', r' \1 ', text)
    return text

def clean_pipeline(text):
    if not text: return ""
    text = unicodedata.normalize("NFC", text)
    for d in DIACRITICS: text = text.replace(d, "")
    text = re.sub(r'http[s]?://\S+', '', text)
    text = tokenize_func(text)
    text = re.sub(r'[^\u0600-\u06FF\s!؟۔<NUM>]', ' ', text)
    text = re.sub(r'(۔|؟|!)', r'\1\n', text)
    
    lines = text.split('\n')
    processed = []
    for line in lines:
        tokens = line.split()
        if not tokens: continue
        final_tokens = [stem_word_func(lemmatize_word_func(t)) for t in tokens]
        processed.append(" ".join(final_tokens))
    return "\n".join(processed)

with open(JSON_FILE, 'r', encoding='utf-8') as f:
    data = json.load(f)
    
buffer = []
for i, art in enumerate(data, 1):
    cl = clean_pipeline(art['body'])
    buffer.append(f"{i}\n{cl}\n\n")
    
with open(CLEANED_FILE, 'w', encoding='utf-8') as f:
    f.writelines(buffer)
print("cleaned.txt saved.")


files = ["Metadata.json", "raw.txt", "cleaned.txt"]
for f in files:
    print(f"{f}: {'Exists' if os.path.exists(f) else 'Missing'}")
