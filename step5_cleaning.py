import json
import unicodedata
import re

INPUT_FILE = "bbc_urdu_data.json"
OUTPUT_FILE = "cleaned.txt"
DIACRITICS = ['َ', 'ِ', 'ُ', 'ً', 'ٍ', 'ٌ', 'ْ', 'ّ']
SUFFIXES = ['وں', 'یں', 'ات', 'نا', 'گی', 'ی', 'ے']
LEMMA_MAP = {
    'لڑکیاں': 'لڑکی',
    'لڑکے': 'لڑکا',
    'کتابیں': 'کتاب',
    'باتیں': 'بات',
    'خبریں': 'خبر',
    'آنکھیں': 'آنکھ',
    'عورتیں': 'عورت',
    'بچوں': 'بچہ',
    'بچے': 'بچہ',
    'ہوئی': 'ہوا', 
    'تھیں': 'تھا',
    'گئیں': 'گیا',
    'سکتی': 'سکتا',
    'کرتی': 'کرتا',
    'جاتی': 'جاتا',
    'آتی': 'آتا'
}

def lemmatize_word(word):  
    return LEMMA_MAP.get(word, word)

def stem_word(word):    
    if word == '<NUM>':
        return word
        
    for suffix in SUFFIXES:
        if word.endswith(suffix):
            if len(word) > len(suffix):
                return word[:-len(suffix)]
    return word

def clean_text(text):
    if not text:
        return ""
    text = unicodedata.normalize("NFC", text)
    for d in DIACRITICS:
        text = text.replace(d, "")
    text = re.sub(r'http[s]?://\S+', '', text)
    text = re.sub(r'www\.\S+', '', text)
    text = re.sub(r'[0-9۰-۹]+', ' <NUM> ', text)
    text = re.sub(r'[^؀-ۿ\s!؟۔<NUM>]', ' ', text)                   
    text = re.sub(r'[^\u0600-\u06FF\s!؟۔<NUM>]', ' ', text)            
    for p in ['۔', '؟', '!']:
        text = text.replace(p, f" {p} ")

    text = re.sub(r'(۔|؟|!)', r'\1\n', text)
    
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        tokens = line.split()
        if not tokens:
            continue
        processed_tokens = [stem_word(lemmatize_word(t)) for t in tokens]
        cleaned_line = " ".join(processed_tokens)
        cleaned_lines.append(cleaned_line)
            
    return "\n".join(cleaned_lines)

def main():
    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"{INPUT_FILE} not found.")
        return

    output_buffer = []

    print(f"Cleaning {len(data)} articles...")

    for i, article in enumerate(data, start=1):
        body = article.get("body", "")
        cleaned_body = clean_text(body)
        entry = f"{i}\n{cleaned_body}\n\n"
        output_buffer.append(entry)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.writelines(output_buffer)
    
    print(f"Cleaning complete. Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
