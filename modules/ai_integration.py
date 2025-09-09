<<<<<<< HEAD
import requests
from transformers import pipeline
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# TogetherAI config
TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY")
=======
# modules/ai_integration.py
import requests
from transformers import pipeline

# TogetherAI config
TOGETHER_API_KEY = "your_togetherai_api_key"
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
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
<<<<<<< HEAD
sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
=======
sentiment_analyzer = pipeline("sentiment-analysis")
summarizer = pipeline("summarization")
>>>>>>> 780149116b29897be6a1daee83a65deb93798652

def analyze_sentiment(text):
    return sentiment_analyzer(text)

def summarize_text(text):
    return summarizer(text, max_length=50, min_length=25, do_sample=False)
