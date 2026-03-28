import json
import os

INPUT_FILE = "bbc_urdu_data.json"
METADATA_FILE = "Metadata.json"
RAW_TEXT_FILE = "raw.txt"

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    metadata_list = []
    raw_text_content = []

    print(f"Processing {len(data)} articles...")

    for i, article in enumerate(data, start=1):       
        article_id = i                
        meta = {
            "id": article_id,
            "url": article.get("url"),
            "title": article.get("title"),
            "date": article.get("date"),
            "category": article.get("category")
        }
        metadata_list.append(meta)
        body = article.get("body", "").strip()
        entry = f"ID: {article_id}\n{body}\n\n--------------------------------------------------\n"
        raw_text_content.append(entry)

    
    with open(METADATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(metadata_list, f, ensure_ascii=False, indent=4)
    print(f"Saved {len(metadata_list)} items to {METADATA_FILE}")

    
    with open(RAW_TEXT_FILE, 'w', encoding='utf-8') as f:
        f.writelines(raw_text_content)
    print(f"Saved raw text to {RAW_TEXT_FILE}")

if __name__ == "__main__":
    main()
