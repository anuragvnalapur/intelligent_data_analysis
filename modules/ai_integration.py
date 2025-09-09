import requests
from transformers import pipeline
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# TogetherAI config
TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY")
TOGETHER_URL = "https://api.together.xyz/v1/chat/completions"

def together_ai_query(prompt):
    headers = {"Authorization": f"Bearer {TOGETHER_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "mistral-7b-instruct",  # Or llama-2-70b-chat
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7
    }
    response = requests.post(TOGETHER_URL, json=payload, headers=headers)
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return f"Error: {response.text}"

# Hugging Face pipelines
sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def analyze_sentiment(text):
    return sentiment_analyzer(text)

def summarize_text(text):
    return summarizer(text, max_length=50, min_length=25, do_sample=False)
