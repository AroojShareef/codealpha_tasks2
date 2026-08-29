# Helpdesk Assistant — Multi-Domain FAQ Chatbot

A professional FAQ chatbot covering 6 departments — E-commerce, Banking & Finance, Healthcare, Education, Travel & Hospitality, and IT & Tech Support (48 FAQs total). It matches user questions to the closest FAQ using TF-IDF and cosine similarity, and shows a color-coded department badge with a live match-confidence score on every answer. The sidebar lets users browse departments and click example questions.

## Project structure

```
faq-chatbot/
├── data/
│   └── faqs.json        # your FAQ question/answer pairs
├── chatbot.py            # preprocessing + matching logic (NLTK + scikit-learn)
├── app.py                 # Flask server (routes: "/" and "/get_answer")
├── templates/
│   └── index.html         # chat UI
├── static/
│   ├── style.css
│   └── script.js
├── requirements.txt
└── README.md
```

## Setup

1. Open a terminal inside the `faq-chatbot` folder.

2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Mac/Linux
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. (Recommended) Download NLTK's data files, so it uses real tokenization/stopwords instead of the built-in fallback:
   ```
   python -m nltk.downloader punkt stopwords
   ```
   If you skip this step, `chatbot.py` automatically falls back to a simple built-in tokenizer and stopword list, so the app still works.

## Run it

### Option A — with the web UI
```
python app.py
```
Then open **http://127.0.0.1:5000** in your browser.

### Option B — quick terminal test (no UI)
```
python chatbot.py
```
Type a question, get an answer, type `quit` to exit.

## Customize

- Edit `data/faqs.json` to add your own questions, answers, and `"domain"` — no code changes needed. Add a new domain by simply using a new domain name; it will automatically appear in the sidebar.
- To give a new domain its own badge color, add it to `DOMAIN_COLORS` in `static/script.js`.
- Adjust the match sensitivity by changing `threshold` in `chatbot.py` (`FAQChatbot(threshold=0.3)`). Lower it if the bot is too strict, raise it if it's giving weak matches.

## How the matching works

1. Every FAQ question is cleaned (lowercased, punctuation removed, stopwords removed).
2. All cleaned questions are converted into TF-IDF vectors.
3. When a user asks something, it's cleaned and vectorized the same way.
4. Cosine similarity is computed between the user's question and every FAQ question.
5. The FAQ with the highest similarity score is returned as the answer, as long as it clears the threshold. Otherwise, the bot admits it doesn't know.
