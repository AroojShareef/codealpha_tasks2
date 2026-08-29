"""
Core FAQ chatbot logic.

Steps implemented here (matching the task requirements):
1. Load FAQ question/answer pairs.
2. Preprocess text (lowercase, remove punctuation, remove stopwords, tokenize).
3. Convert questions into TF-IDF vectors.
4. Match a user's question to the most similar FAQ using cosine similarity.
"""

import json
import os
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FAQ_PATH = os.path.join(BASE_DIR, "data", "faqs.json")


_FALLBACK_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did",
    "have", "has", "had", "i", "you", "he", "she", "it", "we", "they",
    "this", "that", "to", "of", "in", "on", "for", "and", "or", "what",
    "how", "when", "where", "why", "can", "will", "would", "should",
    "my", "your", "me", "with", "about", "if", "am",
}

try:
    import nltk
    from nltk.corpus import stopwords as _nltk_stopwords
    from nltk.tokenize import word_tokenize as _nltk_word_tokenize

    try:
        STOP_WORDS = set(_nltk_stopwords.words("english"))
    except LookupError:
     
        STOP_WORDS = _FALLBACK_STOPWORDS

    def _tokenize(text: str):
       
        try:
            return _nltk_word_tokenize(text)
        except LookupError:
            return text.split()

except ImportError:
    
    STOP_WORDS = _FALLBACK_STOPWORDS

    def _tokenize(text: str):
        return text.split()


def clean_text(text: str) -> str:
    """Lowercase, strip punctuation, tokenize, and remove stopwords."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    tokens = _tokenize(text)
    tokens = [t for t in tokens if t not in STOP_WORDS]
    return " ".join(tokens)


# ---
# Chatbot
# ---
class FAQChatbot:
    def __init__(self, faq_path: str = DEFAULT_FAQ_PATH, threshold: float = 0.3):
        self.threshold = threshold

        with open(faq_path, "r", encoding="utf-8") as f:
            self.faqs = json.load(f)

        self.raw_questions = [item["question"] for item in self.faqs]
        self.domains = [item.get("domain", "General") for item in self.faqs]
        self.cleaned_questions = [clean_text(q) for q in self.raw_questions]

        self.vectorizer = TfidfVectorizer()
        self.faq_vectors = self.vectorizer.fit_transform(self.cleaned_questions)

    def get_answer(self, user_question: str) -> dict:
        cleaned = clean_text(user_question)

        if not cleaned.strip():
            return {
                "answer": "Please type a full question.",
                "matched_question": None,
                "domain": None,
                "score": 0.0,
            }

        user_vector = self.vectorizer.transform([cleaned])
        scores = cosine_similarity(user_vector, self.faq_vectors)[0]
        best_idx = int(scores.argmax())
        best_score = float(scores[best_idx])

        if best_score >= self.threshold:
            return {
                "answer": self.faqs[best_idx]["answer"],
                "matched_question": self.raw_questions[best_idx],
                "domain": self.domains[best_idx],
                "score": round(best_score, 3),
            }

        return {
            "answer": "Sorry, I don't have an answer for that. Try rephrasing, or pick a department on the left.",
            "matched_question": None,
            "domain": None,
            "score": round(best_score, 3),
        }

    def domains_summary(self, examples_per_domain: int = 3) -> dict:
        """Group FAQ questions by domain, for building UI navigation."""
        grouped: dict = {}
        for item in self.faqs:
            d = item.get("domain", "General")
            grouped.setdefault(d, []).append(item["question"])
        return {d: qs[:examples_per_domain] for d, qs in grouped.items()}


if __name__ == "__main__":
   
    bot = FAQChatbot()
    print("FAQ Chatbot (type 'quit' to exit)")
    while True:
        q = input("You: ")
        if q.strip().lower() == "quit":
            break
        result = bot.get_answer(q)
        print(f"Bot: {result['answer']}  (score: {result['score']})")
