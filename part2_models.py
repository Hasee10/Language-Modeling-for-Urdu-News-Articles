import random
from collections import defaultdict, Counter
import math

import re
import unicodedata

CLEANED_FILE = "cleaned.txt"

DIACRITICS = ['َ', 'ِ', 'ُ', 'ً', 'ٍ', 'ٌ', 'ْ', 'ّ']
SUFFIXES = ['وں', 'یں', 'ات', 'نا', 'گی', 'ی', 'ے']
LEMMA_MAP = {
    'لڑکیاں': 'لڑکی', 'لڑکے': 'لڑکا', 'کتابیں': 'کتاب', 'باتیں': 'بات', 
    'خبریں': 'خبر', 'آنکھیں': 'آنکھ', 'عورتیں': 'عورت', 'بچوں': 'بچہ', 
    'بچے': 'بچہ', 'ہوئی': 'ہوا', 'تھیں': 'تھا', 'گئیں': 'گیا', 
    'اچھی': 'اچھا', 'بڑی': 'بڑا', 'سکتی': 'سکتا', 'کرتی': 'کرتا'
}

RECONSTRUCT_MAP = {
    'م': 'میں',
    'ک': 'کے', 
    'ن': 'نے',
    'ہ': 'ہے',
    'تھ': 'تھا',
    'ہو': 'ہوا',
    'کر': 'کرنا',
    'رہ': 'رہا',
    'وال': 'والا',
    'جائ': 'جائے'
}

def clean_seed_text(text):
    if not text: return []
    text = unicodedata.normalize("NFC", text)
    for d in DIACRITICS: text = text.replace(d, "")
    text = re.sub(r'http[s]?://\S+', '', text)
    
    text = re.sub(r'[0-9۰-۹]+', ' <NUM> ', text)
    text = re.sub(r'([۔؟!])', r' \1 ', text)
    text = re.sub(r'[^\u0600-\u06FF\s!؟۔<NUM>]', ' ', text)
    
    tokens = text.split()
    processed = []
    for t in tokens:
        
        t = LEMMA_MAP.get(t, t)
        
        if t != '<NUM>':
            for suffix in SUFFIXES:
                if t.endswith(suffix) and len(t) > len(suffix):
                    t = t[:-len(suffix)]
                    break
        processed.append(t)
    return processed

class UrduLanguageModel:
    def __init__(self):
        self.unigram_counts = Counter()
        self.bigram_counts = defaultdict(Counter)
        self.trigram_counts = defaultdict(Counter)
        self.vocab = set()
        self.total_tokens = 0
        
    def validate_seed(self, seed_text):
        """
        Step 6: Seed Prompt Validation
        - Tokenize/Process
        - Length 5-8 tokens
        - Not punctuation only
        - Must exist in vocabulary
        """
        tokens = clean_seed_text(seed_text)
        
        
        if not (5 <= len(tokens) <= 8):
            print(f"Validation Error: Seed length {len(tokens)}. Must be 5-8 tokens.")
            return None
            
        
        if all(t in ['۔', '!', '؟'] for t in tokens):
            print("Validation Error: Seed is punctuation only.")
            return None
                   
        unknowns = [t for t in tokens if t not in self.vocab]
        if unknowns:
            print(f"Validation Error: Tokens not in vocab: {unknowns}")
            return None
            
        return tokens
        
    def load_data(self, filepath):
        """
        Step 1: Load and Prepare Token Stream
        - Read cleaned.txt
        - Ignore IDs
        - Preserve sentence boundaries (list of lists of tokens)
        """
        sentences = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    
                    if line.isdigit():
                        continue
                    if not line:
                        continue                        
                    tokens = line.split()
                    sentences.append(tokens)
            all_tokens = [t for s in sentences for t in s]
            
            print(f"Loaded {len(sentences)} sentences.")
            print(f"Total tokens: {len(all_tokens)}")
            return sentences, all_tokens
        except FileNotFoundError:
            print(f"File {filepath} not found.")
            return [], []

    def train(self, sentences, tokens):
        """
        Step 2: Unigram
        Step 3: Bigram
        """
        
        self.unigram_counts = Counter(tokens)
        self.total_tokens = len(tokens)
        self.vocab = set(tokens)
        self.vocab_size = len(self.vocab)
        print(f"Unigram Trained. Vocab: {self.vocab_size}")
        self.training_sentences_set = set(tuple(s) for s in sentences)
        self.existing_8grams = set()        
        for sentence in sentences:            
            if len(sentence) >= 8:
                for i in range(len(sentence)-7):
                    gram = tuple(sentence[i:i+8])
                    self.existing_8grams.add(gram)

            for w1, w2 in zip(sentence, sentence[1:]):
                self.bigram_counts[w1][w2] += 1
                
            
            for w1, w2, w3 in zip(sentence, sentence[1:], sentence[2:]):
                self.trigram_counts[(w1, w2)][w3] += 1
                
        print("Bigram & Trigram Trained.")
        print(f"Safeguards Prepared: {len(self.existing_8grams)} unique 8-grams tracked.")

    def get_unigram_probability(self, word, k=0.01):
        """ P(w) = (count(w) + k) / (N + kV) """
        count = self.unigram_counts.get(word, 0)
        numerator = count + k
        denominator = self.total_tokens + (k * self.vocab_size)
        return numerator / denominator

    def get_bigram_probability(self, w2, w1, k=0.01):
        """ P(w2 | w1) = (count(w1, w2) + k) / (count(w1) + kV) """
        bigram_count = self.bigram_counts[w1][w2]
        unigram_count = self.unigram_counts[w1]
        
        numerator = bigram_count + k
        denominator = unigram_count + (k * self.vocab_size)
        return numerator / denominator

    def get_trigram_probability(self, w3, w1, w2, k=0.01):
        """
        Step 4.2: Trigram Probability
        P(w3 | w1,w2) = (count(w1,w2,w3) + k) / (count(w1,w2) + kV)
        """
        trigram_count = self.trigram_counts[(w1, w2)][w3]
        bigram_count = self.bigram_counts[w1][w2]
        
        numerator = trigram_count + k
        denominator = bigram_count + (k * self.vocab_size)
        return numerator / denominator

    def generate_next_token(self, history, mode="trigram"):
        """
        Step 5: Backoff Mechanism
        mode="trigram": Trigram -> Bigram -> Unigram
        mode="bigram": Bigram -> Unigram
        """
        
        if mode == "trigram" and len(history) >= 2:
            context = tuple(history[-2:])
            if context in self.trigram_counts and self.trigram_counts[context]:
                candidates = list(self.trigram_counts[context].keys())
                
                weights = [self.trigram_counts[context][w] + 1 for w in candidates]
                return random.choices(candidates, weights=weights, k=1)[0]
        
        
        if len(history) >= 1:
            context = history[-1]
            if context in self.bigram_counts and self.bigram_counts[context]:
                candidates = list(self.bigram_counts[context].keys())
                weights = [self.bigram_counts[context][w] + 1 for w in candidates]
                return random.choices(candidates, weights=weights, k=1)[0]
                
        
        candidates = list(self.unigram_counts.keys())
        weights = [self.unigram_counts[w] + 1 for w in candidates]
        return random.choices(candidates, weights=weights, k=1)[0]

    def generate_full_article(self, seed_text, min_words=200, target_words=250, max_words=300, mode="trigram"):
        """
        Step 7: Article Generation Engine
        Step 8: Originality Safeguards
        """
        
        current_tokens = self.validate_seed(seed_text)
        if not current_tokens:
            return "Invalid Seed", []
        while len(current_tokens) < max_words:
            next_token = self.generate_next_token(current_tokens, mode=mode)
            if len(current_tokens) >= 7:
                potential_8gram = tuple(current_tokens[-7:] + [next_token])
                if potential_8gram in self.existing_8grams:
                    candidates = list(self.unigram_counts.keys())
                    weights = [self.unigram_counts[w] + 1 for w in candidates]
                    next_token = random.choices(candidates, weights=weights, k=1)[0]
            current_tokens.append(next_token)
            current_len = len(current_tokens)
            sent_count = sum(1 for t in current_tokens if t in ['۔', '!', '؟'])
            if current_len >= target_words and sent_count >= 5:
                if next_token in ['۔', '!', '؟']: 
                    break
        readable_tokens = [RECONSTRUCT_MAP.get(t, t) for t in current_tokens]
        text = " ".join(readable_tokens)
        text = text.replace(" ۔", "۔").replace(" ،", "،").replace(" ؟", "؟").replace(" !", "!")
        text = text.replace("۔ ", "۔\n\n") 

        return text, current_tokens

    def generate_headline(self):
        """
        Step 9: Headlines (6-10 words, high prob)
        """
        length = random.randint(6, 10)
        w1 = random.choice(list(self.bigram_counts.keys()))
        history = [w1]
        for _ in range(length - 1):
            next_token = self.generate_next_token(history, mode="trigram")
            history.append(next_token)
            
        readable = [RECONSTRUCT_MAP.get(t, t) for t in history]
        return " ".join(readable)

    def get_interpolated_probability(self, w3, w1, w2, lambdas=(0.1, 0.3, 0.6)):
        """
        Linear Interpolation:
        P = λ3 * P(w3|w1,w2) + λ2 * P(w3|w2) + λ1 * P(w3)
        lambdas must sum to 1.
        Typical values for small data: High weight on Unigram/Bigram.
        """
        l3, l2, l1 = lambdas
        
        p_tri = self.get_trigram_probability(w3, w1, w2)
        p_bi = self.get_bigram_probability(w3, w2)
        p_uni = self.get_unigram_probability(w3)
        
        return (l3 * p_tri) + (l2 * p_bi) + (l1 * p_uni)

    def calculate_perplexity(self, tokens, mode="trigram"):
        """
        Step 8: Evaluation (Perplexity)
        We use Linear Interpolation for Trigrams to handle sparsity better.
        """
        n = len(tokens)
        if n == 0: return 0
        log_prob_sum = 0
        
        for i in range(2, n):
            w3 = tokens[i]
            w1 = tokens[i-2]
            w2 = tokens[i-1]
            prob = 0
            
            if mode == "trigram":
                # FIX: Use Interpolation instead of Hard Backoff
                # This prevents weak trigrams (count=1) from hurting the score
                prob = self.get_interpolated_probability(w3, w1, w2, lambdas=(0.2, 0.4, 0.4))
                
            elif mode == "bigram":
                if self.bigram_counts[w2][w3] > 0:
                     prob = self.get_bigram_probability(w3, w2)
                else:
                     prob = self.get_unigram_probability(w3)
            
            if prob > 0:
                log_prob_sum += math.log2(prob)
            else:
                log_prob_sum += math.log2(1e-10)
                
        entropy = -log_prob_sum / n
        perplexity = math.pow(2, entropy)
        return perplexity

import sys

if __name__ == "__main__":
    
    try: sys.stdout.reconfigure(encoding='utf-8')
    except: pass

    model = UrduLanguageModel()
    sentences, tokens = model.load_data(CLEANED_FILE)
    
    if sentences:
        model.train(sentences, tokens)
        seeds = [
            "پاکستان میں مہنگائی کی شرح میں اضافہ",
            "کرکٹ ٹیم کی کارکردگی بہتر بنانے کے",
            "حکومت نے نئے منصوبے کا اعلان کیا"
        ]        
        output_text = ""
                
        print("\n=== TRIGRAM ARTICLES (with Backoff) ===\n")
        output_text += "=== TRIGRAM ARTICLES ===\n\n"
        for i, seed in enumerate(seeds, 1):
            header = f"--- Article {i} ---\n"
            print(header.strip())
            
            article_text, article_tokens = model.generate_full_article(seed, mode="trigram")
            pp_score = model.calculate_perplexity(article_tokens, mode="trigram")
            footer = f"\nPerplexity Score: {pp_score:.2f}"
            
            print(article_text[:200] + "...") 
            print(footer)
            print("\n" + "="*30 + "\n")
            
            output_text += header + article_text + footer + "\n\n" + "="*50 + "\n\n"

        
        print("\n=== BIGRAM ARTICLES ===\n")
        output_text += "=== BIGRAM ARTICLES ===\n\n"
        for i, seed in enumerate(seeds, 1):
            header = f"--- Article {i} ---\n"
            print(header.strip())
            
            article_text, article_tokens = model.generate_full_article(seed, mode="bigram")
            pp_score = model.calculate_perplexity(article_tokens, mode="bigram")
            footer = f"\nPerplexity Score: {pp_score:.2f}"
            
            print(article_text[:200] + "...") 
            print(footer)
            print("\n" + "="*30 + "\n")
            
            output_text += header + article_text + footer + "\n\n" + "="*50 + "\n\n"

        
        print("\n=== HEADLINES ===\n")
        output_text += "=== HEADLINES ===\n\n"
        for i in range(5):
            hl = model.generate_headline()
            print(f"{i+1}. {hl}")
            output_text += f"{i+1}. {hl}\n"
            
        with open("generated_articles.txt", "w", encoding="utf-8") as f:
            f.write(output_text)
        print("\nFull output saved to 'generated_articles.txt'.")
