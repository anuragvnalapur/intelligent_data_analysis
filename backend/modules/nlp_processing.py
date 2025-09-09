# backend/modules/nlp_processing.py
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from collections import Counter
from ..services.huggingface_service import analyze_sentiment

nltk.download("punkt", quiet=True)
nltk.download("stopwords", quiet=True)

STOP = set(stopwords.words("english"))

def basic_text_stats(list_of_texts):
    joined = " ".join([str(x) for x in list_of_texts if x is not None])
    tokens = [t.lower() for t in word_tokenize(joined) if t.isalpha() and t.lower() not in STOP]
    top = Counter(tokens).most_common(30)
    sentiment = analyze_sentiment(joined[:1000]) if joined else []
    return {"top_tokens": top, "sentiment_summary": sentiment}
