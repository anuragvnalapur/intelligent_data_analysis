# backend/services/huggingface_service.py
from transformers import pipeline
import os

HF_API_KEY = os.getenv("HF_API_KEY", None)

# Lazy load pipelines (will download models on first use)
_sentiment = None
_summarizer = None

def sentiment_pipeline():
    global _sentiment
    if _sentiment is None:
        _sentiment = pipeline("sentiment-analysis")
    return _sentiment

def summarizer_pipeline():
    global _summarizer
    if _summarizer is None:
        _summarizer = pipeline("summarization")
    return _summarizer

def analyze_sentiment(text: str):
    p = sentiment_pipeline()
    return p(text)

def summarize_text(text: str, max_length=80, min_length=20):
    p = summarizer_pipeline()
    return p(text, max_length=max_length, min_length=min_length, do_sample=False)
