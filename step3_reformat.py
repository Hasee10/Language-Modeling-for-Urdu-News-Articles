import json

METADATA_FILE = "Metadata.json"

def main():
    try:
        with open(METADATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Metadata.json not found.")
        return
    
    if isinstance(data, dict):
        print("Already a dictionary. Checking keys...")
        new_data = {str(k): v for k, v in data.items()}
    elif isinstance(data, list):
        print("Converting list to dictionary...")
        new_data = {}
        for item in data:
            str_id = str(item['id'])       
            value = item.copy()
            if 'id' in value:
                del value['id']
            new_data[str_id] = value
    else:
        print("Unknown format.")
        return

    with open(METADATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(new_data, f, ensure_ascii=False, indent=4)    
    print(f"Reformatting complete. {len(new_data)} items saved.")

if __name__ == "__main__":
    main()
