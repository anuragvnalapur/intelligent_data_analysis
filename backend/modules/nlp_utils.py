# backend/modules/nlp_utils.py
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from collections import Counter
import re

nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('vader_lexicon', quiet=True)

STOP = set(stopwords.words('english'))
SIA = SentimentIntensityAnalyzer()

def clean_text(t: str) -> str:
    t = str(t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def analyze_text(text: str):
    t = clean_text(text)
    tokens = [w.lower() for w in word_tokenize(t) if w.isalpha() and w.lower() not in STOP]
    sentiment = SIA.polarity_scores(t)
    return {"tokens": tokens, "sentiment": sentiment}

def batch_text_analysis(list_of_texts):
    combined = " ".join([str(x) for x in list_of_texts])
    tokens = [w for w in word_tokenize(combined.lower()) if w.isalpha() and w not in STOP]
    top = Counter(tokens).most_common(30)
    sentiment = SIA.polarity_scores(combined)
    return {"top_tokens": top, "sentiment": sentiment}
