import re

def verify():
    with open('cleaned.txt', 'r', encoding='utf-8') as f:
        content = f.read()
    errors = []
    
    if "ID: 1" not in content:
        errors.append("ID 1 not found.")
            
    if re.search(r'[A-Za-z]', content):    
        parts = content.split('--------------------------------------------------')
        if len(parts) > 0:
            sample = parts[0]
            body_only = re.sub(r'ID: \d+', '', sample)
            if re.search(r'[A-Za-z]', body_only):
                errors.append("Found English characters in body text.")
    diacritics = ['َ', 'ِ', 'ُ', 'ً', 'ٍ', 'ٌ', 'ْ', 'ّ']
    for d in diacritics:
        if d in content:
            errors.append(f"Found diacritic: {d}")

    if "http" in content:            
         if re.search(r'http[s]?://', content):
             errors.append("Found URL.")

    if not errors:
        print("Verification Passed!")
    else:
        print("Verification Failed:")
        for e in errors:
            print(f"- {e}")

if __name__ == "__main__":
    verify()
