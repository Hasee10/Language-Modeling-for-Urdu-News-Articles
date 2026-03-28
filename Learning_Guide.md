
# Complete Learning Guide: Urdu N-gram Language Model (Zero to Hero)

This guide explains your assignment from the very beginning. We use **Analogies** to help you understand *concepts*, and then explain the **Code** so you know what's happening.

---

## Part 1: The Core Concept (The "What" and "Why")

### What is this assignment about?
Imagine you want to teach a child to speak Urdu. You don't teach them grammar rules (Subject + Verb + Object) immediately. Instead, you read them lots of stories. Eventually, they learn that after "Main" (I), the word "hoon" (am) usually comes at the end.

This project does exactly that for a computer:
1.  **Read:** We scrape news from BBC Urdu.
2.  **Learn:** The computer counts how often words appear together (e.g., "Pakistan" is often followed by "Zindabad").
3.  **Speak:** It uses those counts to guess new sentences.

### Key Term: "N-gram"
An N-gram is just a fancy way of saying "a group of N words".
*   **Unigram (1-gram):** Checking one word at a time. "Apple".
*   **Bigram (2-gram):** Checking pairs. "Green Apple".
*   **Trigram (3-gram):** Checking trios. "Tasty Green Apple".

**Analogy:**
*   **Unigram** is like throwing magnetic poetry words on a fridge. They make no sense ("Cat Blue The Run").
*   **Bigram** is slightly better. It follows immediate neighbors ("The Cat", "Cat Run").
*   **Trigram** is even better. It captures flow ("The Cat Ran").

---

## Part 2: Step-by-Step Walkthrough

### Step 1: Getting the Data (Web Scraping)
**Script:** `scrape_bbc_urdu.py`
**Goal:** Get text to learn from.

*   **How it works:**
    1.  **The Seed:** We give the script a starting URL (like planting a seed).
    2.  **The Spider:** The script "crawls" that page looking for links to other articles.
    3.  **The Harvest:** When it finds an article, it grabs the Title and the Body text and saves it.
    4.  **Politeness:** We add a small pause (`time.sleep`) so we don't crash the BBC website.

> **Q: Why not just copy-paste text manually?**
> **A:** We need THOUSANDS of words to make a good model. Scraping automates this.

### Step 2: Cleaning the Data (Preprocessing)
**Script:** `step5_cleaning.py`
**Goal:** Make the text easy for the computer to read.

Computers are dumb. To them, "Hello" and "hello" are totally different words. We need to standardize everything.

1.  **Normalization (NFC):**
    *   **Concept:** Urdu letters can be written in different ways (like handwriting styles).
    *   **Action:** We force all letters to look the same so the computer doesn't get confused.

2.  **Removing Diacritics (Zer, Zabar, Pesh):**
    *   **Concept:** "Pakistan" usually doesn't have Zabar/Zer in news articles.
    *   **Action:** We delete them. If we kept them, the computer would think "Pākistan" and "Pakistan" are different countries!

3.  **Tokenization (Splitting):**
    *   **Concept:** We need to chop the long text into individual words (tokens).
    *   **Action:** We basically split by spaces. But we also separate punctuation (`۔`) so "End." becomes "End" + ".".

4.  **The `<NUM>` Tag:**
    *   **Concept:** The news mentions "5 people died", "100 runs scored", "2024 election".
    *   **Action:** We replace ALL numbers with a special tag `<NUM>`.
    *   **Why:** We want the model to learn "A number usually comes here", not memorize every specific number in history.

### Step 3: Making the Model (Training)
**Script:** `part2_models.py`
**Goal:** Count everything.

1.  **Training is just Counting:**
    *   The "Model" is basically a giant Excel sheet.
    *   Row: "Pakistan", Column: "Mein". Value: 50.
    *   This means "Pakistan" was followed by "Mein" 50 times.

2.  **Probability:**
    *   If "Pakistan" appears 100 times, and "Pakistan Mein" appears 50 times, the chance of "Mein" coming after "Pakistan" is 50/100 = **50%**.

### Step 4: The Problem of "Zero" (Smoothing)
**Concept:**
Imagine you trained your model on *cricket* news. It knows "Bat" and "Ball".
Now you ask it to write about *cooking*. It has never seen "Spoon" before. It says there is **0% chance** of "Spoon" existing.
This breaks the math (you can't divide by zero!).

**Solution: Laplace Smoothing (Add-1)**
*   We pretend we saw *every possible word* at least once.
*   So "Spoon" has a count of 1 (instead of 0).
*   "Ball" has a count of 101 (instead of 100).
*   Now nothing has 0% chance. The model can handle surprises!

### Step 5: Generating Text (The Robot Writes)
**Script:** `part2_models.py` -> `generate_full_article`

We use a **"Backoff Strategy"**. Think of this like a student taking a test:

1.  **Try Trigram (Hardest):** "I verify the..." -> The student looks for a 3-word phrase. "I verify the **data**".
2.  **Backoff to Bigram (Easier):** If the student has never seen "I verify the", they cover "I" and just look at "verify the". Ah! "verify the **results**".
3.  **Backoff to Unigram (Guess):** If even that fails, just pick a common word like "the" or "is".

**Safeguard (Plagiarism Checker):**
We don't want the robot to just copy-paste entire sentences from BBC.
*   We track **8-grams** (sequences of 8 words).
*   If the robot is about to write the 8th word of a sequence it memorized, we force it to pick something else. This makes it "Original".

---

## Part 3: Cheat Sheet for Questions

| Question | Simple Answer |
| :--- | :--- |
| **What is an N-gram?** | A group of N words. Unigram=1, Bigram=2, Trigram=3. |
| **Why did you remove Zer/Zabar?** | To reduce "Sparsity". So "Sher" (Lion) matches "Sher" regardless of marks. |
| **Why replace numbers with `<NUM>`?** | To learn the *pattern* of numbers (e.g. dates/amounts) without memorizing specific values. |
| **What is Perplexity?** | A score of how confused the model is. Lower is better. |
| **What is Backoff?** | If the model doesn't know a Trigram, it falls back to a Bigram, then Unigram. Ideally, we want to stay in Trigram for better quality. |

---

## Part 4: Visualizing the Data Journey (See the Transformation)

Here is how a single sentence changes as it moves through your code.

### 1. Raw Data (From Website)
**Input:** `<h1>پاکستان میں 2024 کے انتخابات!</h1>`
*   *Status:* Messy. Has HTML tags (`<h1>`), English numbers (`2024`), and symbols.

### 2. After Cleaning (step5_cleaning.py)
**Action:** Remove HTML, Normalize, Replace Numbers with `<NUM>`.
**Output:** `پاکستان میں <NUM> کے انتخابات !`
*   *Note:* `2024` became `<NUM>`. `<h1>` is gone. `!` has a space before it.

### 3. After Stemming (The "Root" Word)
**Action:** Remove suffixes like "on" or "iye".
**Output:** `پاکستان میں <NUM> کے انتخاب !`
*   *Note:* "Intikhabat" (Elections) became "Intikhab" (Election).
*   *Why:* The computer now knows "Election" and "Elections" are basically the same topic.

### 4. What the Model "Sees" (N-grams)
The model reads the cleaned sentence: `پاکستان میں <NUM> کے انتخاب !`

*   **Bigrams Example:**
    *   ("پاکستان", "میں")
    *   ("میں", "<NUM>")
    *   ("<NUM>", "کے")

*   **Prediction:**
    *   If you give the model: "پاکستان میں"
    *   It looks at its Bigram list.
    *   It sees that "<NUM>" follows "میں" very often.
    *   It predicts: `<NUM>`.


---

## Part 5: Advanced - The "Trigram Anomaly" (And How We Fixed It)

**The Problem:**
At first, your Trigram model had a *higher* (worse) perplexity than the Bigram model. This shouldn't happen! Trigrams have more context, so they should be smarter.

**The Cause: "Hard Backoff" vs. "Soft Interpolation"**
*   **Original Code:** If a Trigram existed (even once), we *forced* the model to use it.
    *   *Scenario:* "The cat" appears 100 times. "The cat **ate**" appears only 1 time.
    *   The probability of "ate" was calculated as extremely low (~0.006) because of the math of rare events.
    *   The *Bigram* model ("cat" -> "ate") had seen "cat ate" many times in other contexts, so it gave a higher probability (~0.05).
    *   **Result:** By forcing the rare Trigram, we got a worse score.

**The Fix: Linear Interpolation**
Instead of choosing *one* model, we now **mix** them together.

$$ P_{Final} = 20\% P_{Trigram} + 40\% P_{Bigram} + 40\% P_{Unigram} $$

*   Now, even if the Trigram probability is low, the Bigram and Unigram "help" it out.
*   **Result:** Trigram Perplexity dropped from ~105 to ~92 (Lower is Better!). This proves the Trigram model is actually useful.

---

## How to Run It
1.  **Scrape:** Run `scrape_bbc_urdu.py`. (Wait for it to finish).
2.  **Clean:** Run `step5_cleaning.py`. (Creates `cleaned.txt`).
3.  **Run Model:** Run `part2_models.py`. (Prints articles and saves `generated_articles.txt`).
