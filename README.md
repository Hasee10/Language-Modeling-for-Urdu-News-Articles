# 🇵🇰 Language Modeling for Urdu News Articles

Welcome to the Urdu N-gram Language Model project! This repository contains a complete pipeline to scrape, clean, and train an AI model to generate Urdu news text from scratch. 

By feeding the computer thousands of articles from BBC Urdu, the model learns the statistical probability of word sequences (N-grams) and uses that knowledge to generate its own novel sentences.

---

## 🌟 Core Concept

Think of this model like a child learning a language by reading storybooks. Instead of learning strict grammar rules (Subject + Verb + Object), it learns through observation. It realizes that after "پاکستان" (Pakistan), the word "میں" (in) frequently follows. 

We capture this using **N-grams** (groups of N words):
* **Unigram (1-gram):** Checking one word at a time. (e.g., "Apple"). Like magnetic poetry, it lacks structure.
* **Bigram (2-gram):** Checking pairs. (e.g., "Green Apple"). Follows immediate neighbors.
* **Trigram (3-gram):** Checking trios. (e.g., "Tasty Green Apple"). Captures flow and context.

---

## 🚀 Features & Pipeline

This project is divided into three major stages: Web Scraping, Data Preprocessing, and Model Training/Generation.

### The Data Journey
```mermaid
graph TD
    A[BBC Urdu Website] -->|scrape_bbc_urdu.py| B(Raw HTML Text)
    B -->|step5_cleaning.py| C{Preprocessing Engine}
    C -->|Remove HTML & Diacritics| D[Normalized Text NFC]
    C -->|Replace Numbers| E[Text with NUM tags]
    C -->|Stemming| F[Root Words cleaned.txt]
    F -->|part2_models.py| G[(N-gram Training)]
    G -->|Laplace Smoothing| H[Probability Matrix]
    H --> I[Generated Urdu Articles]
```

### 1. Data Collection (`scrape_bbc_urdu.py`)
To build a robust language model, we need thousands of words. This script automates the harvest:
* **The Spider:** Crawls a starting BBC Urdu URL looking for article links.
* **The Extraction:** Grabs the Title and Body text.
* **Politeness:** Implements `time.sleep` delays to prevent server overloads.

### 2. Data Preprocessing (`step5_cleaning.py`)
Computers need standardized text. This script handles the messy reality of raw Urdu text:
* **Normalization (NFC):** Forces all Urdu characters into a uniform Unicode format.
* **Diacritic Removal:** Strips *Zer*, *Zabar*, and *Pesh*. To the model, "Pākistan" and "Pakistan" must be treated as the exact same word to avoid data sparsity.
* **Tokenization:** Splits long text into individual words and isolates punctuation (e.g., `End.` becomes `End` + `.`).
* **The `<NUM>` Tag:** Replaces specific numbers (like `2024` or `100`) with `<NUM>`. This teaches the model the *pattern* of where numbers belong without forcing it to memorize specific historical dates.
* **Stemming:** Reduces words to their root (e.g., "انتخابات" becomes "انتخاب").

### 3. Training & Generation (`part2_models.py`)
Training is essentially counting. The model builds a massive frequency table tracking how often words appear together. To handle words the model has never seen before, we apply **Laplace Smoothing (Add-1)**, ensuring no word has a 0% probability.

#### Generation & Anti-Plagiarism Engine
When generating text, we use a sophisticated backoff and interpolation strategy, heavily guarded against simply copy-pasting the BBC.

```mermaid
flowchart TD
    A[Start: Predict Next Word] --> B{Anti-Plagiarism Check}
    B -- Matches 8-gram history --> C[Reject Word, Pick Alternative]
    B -- Safe --> D[Calculate Probabilities]
    D --> E[Trigram Model]
    D --> F[Bigram Model]
    D --> G[Unigram Model]
    E --> H((Linear Interpolation))
    F --> H
    G --> H
    H --> I[Select Highest Probability Word]
```

---

## 🔬 Advanced: Solving the "Trigram Anomaly"

During development, the Trigram model initially exhibited a *worse* (higher) Perplexity score than the Bigram model. This occurred due to "Hard Backoff". Rare trigrams (seen only once) yielded mathematically tiny probabilities, wrecking the score.

**The Solution: Linear Interpolation**
Instead of forcing the model to rely solely on a rare Trigram, we mix the probabilities of all three N-gram models together using the following formula:

$$ P_{Final} = 0.2 \cdot P_{Trigram} + 0.4 \cdot P_{Bigram} + 0.4 \cdot P_{Unigram} $$

By allowing the broader context of Bigrams and Unigrams to "help" the rare Trigrams, the Trigram Perplexity dropped significantly (from ~105 to ~92), proving the model's structural integrity.

---

## 💻 Installation & Usage

**1. Clone the repository**
```bash
git clone git@github.com:Hasee10/Language-Modeling-for-Urdu-News-Articles.git
cd Language-Modeling-for-Urdu-News-Articles
```

**2. Run the Scraper**
Harvest the raw data from BBC Urdu.
```bash
python scrape_bbc_urdu.py
```
*(Note: Allow this to finish completely to build a sufficient dataset).*

**3. Clean the Data**
Process the raw text into model-ready tokens. This outputs `cleaned.txt`.
```bash
python step5_cleaning.py
```

**4. Train and Generate**
Train the N-gram matrices and generate the novel Urdu articles. This outputs `generated_articles.txt`.
```bash
python part2_models.py
```

---

## 📚 Quick Reference / FAQ

| Concept | Simple Explanation |
| :--- | :--- |
| **N-gram** | A group of N words. Unigram=1, Bigram=2, Trigram=3. |
| **Diacritic Removal** | Reduces "Sparsity" so variations of the same word match perfectly. |
| **The `<NUM>` Tag** | Helps the model learn the *context* of numbers (dates/amounts) rather than raw values. |
| **Perplexity** | A score representing how "confused" the model is by the test data. Lower is better. |
| **Backoff / Interpolation** | If a Trigram is rare or unknown, the model blends its logic with Bigram and Unigram data to make a smarter guess. |
```
