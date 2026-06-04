
# Task 1 — Amazon.in Scraper

Scrapes Amazon.in for laptop listings and saves the data in a CSV file.

**What it collects:**
- Product title
- Price
- Rating
- Image URL
- Whether the listing is Sponsored (Ad) or Organic

**Setup:**
```
pip install -r requirements.txt
```

**Run:**
```
python Task1.py
```

The script goes through 3 pages of Amazon laptop search results and saves everything to a file named `amazon.in_YYYYMMDD_HHMMSS.csv` in the same folder.

---

## Task 2 — Face Verification API

A local web API that takes two face photos and tells you if they belong to the same person or not.

**What it returns:**
- Result: "same person" or "different person"
- Similarity score (0 to 1)
- Bounding box coordinates for the detected face in each image.

**Setup:**
```
pip install -r requirements.txt
```

**Run:**
```
python Task2.py
```

Then open `http://127.0.0.1:8000/docs` 

Click `POST /verify_face` → Try it out → upload two photos → Execute.

**How it works:**
Each face is converted into a list of  embeddings that describes its geometry. The script compares those numbers between the two photos using cosine similarity. If the score is above the threshold, it returns 'same person' else 'different'.

---